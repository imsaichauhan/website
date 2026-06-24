#!/usr/bin/env python3
"""
Enhanced RSS generator for the site.

Scans `projects/`, `bookmarks/`, `photos/`, and `now/` for `.qmd` files,
extracts YAML front-matter (title/date/description/image) and content, and writes
`rss.xml` at the project root (RSS 2.0).

Improvements:
- Skips auto‑generated index pages (projects, photos) that contain
  boilerplate or aggregated content.
- Skips internal snippet files (_sections.qmd) used by bookmark subpages.
- Creates short, readable descriptions for photo collections instead of dumping
  HTML grids and JavaScript.
- Falls back to sensible titles and dates.
- Adds categories based on the containing folder.
- Converts markdown bullet lists into proper <ul>/<li> HTML.
- Joins multi‑line paragraphs and list items correctly.
- Converts pipe tables to HTML tables.
- Merges consecutive <ul> groups.
- Preserves HTML table elements without injecting stray <p> tags.
"""
import os
import re
import sys
from datetime import datetime, UTC
from email.utils import format_datetime
from html import escape

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SCAN_DIRS = ['projects', 'bookmarks', 'photos', 'now']
OUT_FILE = os.path.join(ROOT, 'rss.xml')
SITE_URL = 'https://imsaichauhan.pages.dev'

# Pages that should NOT appear as individual RSS items
SKIP_PATHS = [
    '/projects/index.qmd',
    '/photos/index.qmd',
    '/now/archive/index.qmd',
    '/bookmarks/index.qmd',
    '/bookmarks/media/index.qmd',
    '/bookmarks/reading/index.qmd',
    '/bookmarks/system/index.qmd',
    '/bookmarks/curiosities/index.qmd',
]


def read_front_matter(path):
    """Return dict with title, date (ISO), and the body (markdown)."""
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    fm = {}
    body = text
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
    if m:
        fm_block = m.group(1)
        body = m.group(2)
        for line in fm_block.splitlines():
            line = line.strip()
            if not line or ':' not in line:
                continue
            k, v = line.split(':', 1)
            k = k.strip()
            v = v.strip().strip('"\'')
            fm[k.lower()] = v

    return fm, body


def guess_date(fm, path):
    """Try front‑matter date, then file modification time."""
    date_str = fm.get('date') or fm.get('date-posted') or fm.get('posted')
    if date_str:
        for fmt in ('%Y-%m-%d', '%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M:%S', '%B %Y'):
            try:
                return datetime.strptime(date_str, fmt)
            except Exception:
                continue
        try:
            return datetime.fromisoformat(date_str)
        except Exception:
            pass
    return datetime.fromtimestamp(os.path.getmtime(path))


def make_url(path):
    """Convert a file path to a site URL."""
    rel = os.path.relpath(path, ROOT).replace('\\', '/')
    if rel.endswith('index.qmd'):
        url = '/' + os.path.dirname(rel) + '/'
    else:
        url = '/' + rel.replace('.qmd', '.html')
    url = url.replace('//', '/')
    return url


def escape_cdata(s):
    return s.replace(']]>', ']]]]><![CDATA[')


def is_photo_collection(path):
    """Check if this is a photo collection index (e.g., photos/banaras/index.qmd)."""
    rel = os.path.relpath(path, ROOT)
    parts = rel.split(os.sep)
    return len(parts) == 3 and parts[0] == 'photos' and parts[2] == 'index.qmd'


def make_photo_description(fm, body):
    """Create a human‑readable description for a photo collection."""
    title = fm.get('title', 'Photos')
    count = 0
    m = re.search(r'var images = (\[.*?\]);', body, re.DOTALL)
    if m:
        try:
            import json
            images = json.loads(m.group(1))
            count = len(images)
        except Exception:
            pass
    location = fm.get('location', '')
    date = fm.get('date', fm.get('month_year', ''))
    desc = fm.get('description', '')
    if not desc:
        parts = [title]
        if location:
            parts.append(f'from {location}')
        if count:
            parts.append(f'({count} photos)')
        if date:
            parts.append(f'· {date}')
        desc = ' '.join(parts)
    return desc.strip()


def convert_pipe_tables(text):
    """Convert Markdown pipe tables to HTML tables, block by block."""
    lines = text.split('\n')
    out_lines = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('|') and line.endswith('|') and line.count('|') >= 2:
            table_rows = []
            while i < len(lines) and lines[i].strip().startswith('|') and lines[i].strip().endswith('|'):
                table_rows.append(lines[i].strip())
                i += 1
            header = table_rows[0]
            body_rows = table_rows[1:]
            if len(body_rows) > 0 and re.match(r'^[\|\s\-:]+$', body_rows[0]):
                body_rows = body_rows[1:]
            html = '<table>\n'
            html += '<tr>\n'
            for cell in header.split('|')[1:-1]:
                html += f'<th>{cell.strip()}</th>\n'
            html += '</tr>\n'
            for row in body_rows:
                html += '<tr>\n'
                for cell in row.split('|')[1:-1]:
                    html += f'<td>{cell.strip()}</td>\n'
                html += '</tr>\n'
            html += '</table>'
            out_lines.append(html)
        else:
            out_lines.append(lines[i])
            i += 1
    return '\n'.join(out_lines)


def _resolve_image_src(raw_path, base_url=''):
    """Resolve a markdown image path to an absolute site URL.

    Handles absolute (/x.png), parent-relative (../x.png), and bare
    relative (x.png) paths. Bare-relative paths are resolved against
    base_url, the URL of the page the image is embedded in (mirrors how
    Quarto resolves images relative to the source .qmd's own directory).
    """
    raw_path = raw_path.strip()
    if raw_path.startswith('http://') or raw_path.startswith('https://'):
        return raw_path
    if raw_path.startswith('/'):
        return SITE_URL + raw_path
    if raw_path.startswith('../'):
        return SITE_URL + '/' + raw_path.replace('../', '')
    # Bare relative path: resolve against the containing page's directory
    item_dir = base_url.rsplit('/', 1)[0] if base_url else ''
    return SITE_URL + item_dir + '/' + raw_path


def markdown_to_html(text, base_url=''):
    """Convert simple Markdown to clean HTML, handling tables, lists, and paragraphs."""
    text = re.sub(r':::\s*\{[^}]+\}[ \t]*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'^[ \t]*:::[ \t]*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'```\{=html\}.*?```', '', text, flags=re.DOTALL)
    # Footnote definitions, e.g. "[^1]: Some note text."
    text = re.sub(r'^\[\^[^\]]+\]:.*$', '', text, flags=re.MULTILINE)
    # Pandoc table/figure caption lines, e.g. ": Caption text {#tbl-x}"
    text = re.sub(r'^:\s+.+?(\{#[^}]+\})?\s*$', '', text, flags=re.MULTILINE)
    def code_replacer(match):
        code = match.group(1) if match.group(1) else match.group(0)
        return f'<pre><code>{escape(code)}</code></pre>'
    text = re.sub(r'```(?:[a-z]+)?\n(.*?)```', code_replacer, text, flags=re.DOTALL)

    text = convert_pipe_tables(text)

    # Headings
    text = re.sub(r'^### (.+)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.+)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
    text = re.sub(r'^# (.+)$', r'<h1>\1</h1>', text, flags=re.MULTILINE)

    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)

    # Pandoc images: ![alt](path){#fig-x ...} — strip attrs, then resolve src
    text = re.sub(r'!\[([^\]]*)\]\(([^\)]+)\)(\{[^}]*\})?',
                  lambda m: f'<img src="{_resolve_image_src(m.group(2), base_url)}" alt="{m.group(1)}" />',
                  text)

    text = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2">\1</a>', text)

    lines = text.split('\n')
    out = []
    buf = []
    in_list = False
    in_li = False
    in_table = False

    def flush_paragraph():
        nonlocal buf
        if buf:
            out.append('<p>' + ' '.join(buf) + '</p>')
            buf = []

    def close_list():
        nonlocal in_list, in_li
        if in_li:
            out.append('</li>')
            in_li = False
        if in_list:
            out.append('</ul>')
            in_list = False

    for line in lines:
        stripped = line.strip()

        if in_table:
            out.append(stripped)
            if stripped.startswith('</table>'):
                in_table = False
            continue

        if stripped.startswith('<table'):
            flush_paragraph()
            close_list()
            out.append(stripped)
            if not stripped.endswith('</table>'):
                in_table = True
            continue

        if not stripped:
            flush_paragraph()
            close_list()
            continue

        if stripped.startswith('<h') or stripped.startswith('<pre>') or stripped.startswith('<img'):
            flush_paragraph()
            close_list()
            out.append(stripped)
            continue

        if re.match(r'^[-*]\s+', stripped):
            flush_paragraph()
            if not in_list:
                out.append('<ul>')
                in_list = True
            if in_li:
                out.append('</li>')
            content = re.sub(r'^[-*]\s+', '', stripped)
            out.append(f'<li>{content}')
            in_li = True
            continue

        if in_li:
            out.append(' ' + stripped)
            continue

        buf.append(stripped)

    flush_paragraph()
    close_list()

    html = '\n'.join(out)
    html = re.sub(r'</ul>\s*\n\s*<ul>', '', html)
    return html.strip()


def main():
    items = []
    for d in SCAN_DIRS:
        dirpath = os.path.join(ROOT, d)
        if not os.path.isdir(dirpath):
            continue
        for root_dir, _, files in os.walk(dirpath):
            for fn in files:
                if not fn.endswith('.qmd'):
                    continue
                if fn == '_sections.qmd':
                    continue

                path = os.path.join(root_dir, fn)
                rel_path = '/' + os.path.relpath(path, ROOT).replace('\\', '/')

                # Skip auto‑generated index pages
                if rel_path in SKIP_PATHS:
                    continue
                # Skip all now archive pages
                if rel_path.startswith('/now/archive/'):
                    continue

                fm, body = read_front_matter(path)
                title = fm.get('title') or fm.get('pagetitle') or os.path.splitext(fn)[0]
                dt = guess_date(fm, path)
                url = make_url(path)
                image = fm.get('image', '')
                tag = fm.get('tag', '')

                if is_photo_collection(path):
                    description = make_photo_description(fm, body)
                    content_html = f'<p>{escape(description)}</p>'
                else:
                    description = fm.get('description', '')
                    content_html = markdown_to_html(body, base_url=url)

                if image and image.startswith('../'):
                    image = SITE_URL + '/' + image.replace('../', '')
                elif image and not image.startswith('http'):
                    image = SITE_URL + image

                category = tag if tag else os.path.basename(os.path.dirname(path))
                if category in ('.', ''):
                    category = d

                items.append({
                    'title': title,
                    'date': dt,
                    'url': url,
                    'description': description,
                    'content': content_html,
                    'image': image,
                    'category': category,
                })

    items.sort(key=lambda x: x['date'], reverse=True)
    items = items[:30]

    channel_title = 'Sai Prakash'
    channel_link = SITE_URL
    channel_desc = 'Writing on climate, science, and ideas that shape the future'

    parts = []
    parts.append('<?xml version="1.0" encoding="utf-8"?>')
    parts.append('<?xml-stylesheet type="text/xsl" href="/rss.xsl"?>')
    parts.append('<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom">')
    parts.append('<channel>')
    parts.append(f'<title>{channel_title}</title>')
    parts.append(f'<link>{channel_link}</link>')
    parts.append(f'<description>{channel_desc}</description>')
    parts.append(f'<lastBuildDate>{format_datetime(datetime.now(UTC))}</lastBuildDate>')
    parts.append(f'<atom:link href="{SITE_URL}/rss.xml" rel="self" type="application/rss+xml" />')
    parts.append(f'<language>en</language>')

    for it in items:
        pub = format_datetime(it['date'])
        title = escape(it['title'])
        link = SITE_URL + it['url']
        guid = link
        desc = it['description']
        content = escape_cdata(it['content'])
        image = it['image']
        category = it['category']

        parts.append('<item>')
        parts.append(f'<title>{title}</title>')
        parts.append(f'<link>{link}</link>')
        parts.append(f'<guid isPermaLink="true">{guid}</guid>')
        parts.append(f'<pubDate>{pub}</pubDate>')
        parts.append(f'<category>{escape(category)}</category>')

        if desc:
            parts.append(f'<description><![CDATA[{escape_cdata(desc)}]]></description>')
        else:
            plain = re.sub(r'<[^>]+>', '', content)[:200]
            parts.append(f'<description><![CDATA[{escape_cdata(plain)}...]]></description>')

        full = content
        if image:
            full = f'<p><img src="{escape(image)}" alt="{escape(title)}" style="max-width:100%;height:auto" /></p>' + full
        parts.append('<content:encoded><![CDATA[')
        parts.append(full)
        parts.append(']]></content:encoded>')
        parts.append('</item>')

    parts.append('</channel>')
    parts.append('</rss>')

    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(parts))

    print(f'Wrote {OUT_FILE} with {len(items)} items')


if __name__ == '__main__':
    main()