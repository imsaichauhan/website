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

# Consistent, Title Case category used for every item from a section,
# regardless of any raw folder slug under it (e.g. a photo collection's
# own directory name). Keeps categories meaningful and uniform instead of
# a mix of section names, topical tags, and incidental folder names.
SECTION_LABELS = {
    'now': 'Now',
    'week': 'Week',
    'projects': 'Projects',
    'bookmarks': 'Bookmarks',
    'photos': 'Photos',
}

# /week has no one-file-per-entry structure the folder scanner above can
# walk (its rendered page is a single generated week/_sections.qmd built
# from every _data/weekly/<YYYY-Www>.yml — see generate_weekly.py). So its
# RSS items are built directly from that same source data, one item per
# logged week, rather than by scanning .qmd files like the other sections.
WEEKLY_DIR = os.path.join(ROOT, '_data', 'weekly')
WEEK_FILE_RE = re.compile(r'^\d{4}-W\d{2}\.ya?ml$')
WEEK_TAG_LABELS = {
    'book': 'Book', 'article': 'Article', 'poem': 'Poem', 'story': 'Story',
    'play': 'Play', 'movie': 'Movie', 'tv': 'TV', 'podcast': 'Podcast',
    'album': 'Album', 'quote': 'Quote',
}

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
    # HTML comments (e.g. <!-- THEN:START --> region markers used by
    # generate_now.py) must never reach subscribers as visible text.
    text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
    # Pandoc bracketed spans: [text]{.class} -> text (drop the class, which
    # has no meaning outside the site's own CSS) and a bare trailing
    # {.class}/{#id} left stuck to the end of a link/text from a prior
    # substitution (e.g. markdown_to_html runs before link conversion here).
    text = re.sub(r'\[([^\]]+)\]\{[^}]*\}', r'\1', text)
    text = re.sub(r'\{[.#][^}]*\}', '', text)
    # Quarto cross-references (@fig-x, @tbl-x, @sec-x, @eq-x) render as
    # "Figure 3" etc. only inside Quarto's own build; in RSS they'd leak
    # through as literal "@fig-x" text, so drop the reference entirely
    # rather than show a meaningless token.
    text = re.sub(r'@(?:fig|tbl|sec|eq)-[\w-]+', '', text)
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


def week_monday_date(year, week):
    """ISO (year, week) -> a datetime for that week's Monday, used as the
    RSS pubDate so weeks sort correctly alongside every other section."""
    try:
        import datetime as _dt
        d = _dt.date.fromisocalendar(year, week, 1)
        return datetime(d.year, d.month, d.day)
    except Exception:
        return datetime.fromtimestamp(os.path.getmtime(__file__))


def build_week_items():
    """One RSS item per logged _data/weekly/<YYYY-Www>.yml file. A week
    with no items (nothing logged that week) is skipped, matching how
    generate_weekly.py itself skips empty weeks on the page."""
    if not os.path.isdir(WEEKLY_DIR):
        return []

    try:
        import yaml
    except Exception:
        print('PyYAML not available — skipping /week in RSS', file=sys.stderr)
        return []

    out = []
    for fn in sorted(os.listdir(WEEKLY_DIR)):
        if not WEEK_FILE_RE.match(fn):
            continue
        path = os.path.join(WEEKLY_DIR, fn)
        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}

        week_items = data.get('items') or []
        if not week_items:
            continue

        year, week = int(fn[:4]), int(fn[6:8])
        label = data.get('label', fn)
        anchor = fn.rsplit('.', 1)[0]  # e.g. "2026-W50"

        rows_html = []
        for it in week_items:
            tag = str(it.get('tag', '')).strip().lower()
            tag_label = WEEK_TAG_LABELS.get(tag, tag.title() or '?')
            if tag == 'quote':
                text = escape(str(it.get('text', '')))
                source = escape(str(it.get('source', '')))
                rows_html.append(f'<li><strong>{tag_label}:</strong> &ldquo;{text}&rdquo; &ndash; {source}</li>')
            else:
                title = escape(str(it.get('title', '')))
                creator = escape(str(it.get('creator', '')))
                note = escape(str(it.get('note', '')))
                line = f'<strong>{tag_label}:</strong> {title}'
                if creator:
                    line += f' &middot; {creator}'
                if note:
                    line += f'<br><em>{note}</em>'
                rows_html.append(f'<li>{line}</li>')

        content_html = '<ul>\n' + '\n'.join(rows_html) + '\n</ul>'
        description = f'{label}: ' + ', '.join(
            escape(str(it.get('title') or it.get('text', ''))) for it in week_items
        )

        out.append({
            'title': f'Week of {label}',
            'date': week_monday_date(year, week),
            'url': f'/week/#{anchor}',
            'description': description,
            'content': content_html,
            'image': '',
            'categories': [SECTION_LABELS['week']],
        })
    return out


def main():
    items = []
    items.extend(build_week_items())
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

                # Always include the containing section (Now, Projects,
                # Bookmarks, Photos) as a category, so every item has a
                # consistent, meaningful one — never a raw folder slug like
                # a photo collection's own directory name (nokia, patna).
                # An explicit front-matter `tag` (e.g. "Climate Change")
                # is topical, additional information, not a replacement.
                section_category = SECTION_LABELS.get(d, d.title())
                categories = [section_category]
                if tag and tag.strip().lower() != section_category.lower():
                    categories.append(tag.strip())

                items.append({
                    'title': title,
                    'date': dt,
                    'url': url,
                    'description': description,
                    'content': content_html,
                    'image': image,
                    'categories': categories,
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
        desc = it['description']
        content = escape_cdata(it['content'])
        image = it['image']
        categories = it['categories']

        # /now's URL never changes even though its content does on every
        # update, so a permalink guid would make a feed reader think a
        # genuinely new update is an item it has already seen. Fold the
        # item's own date into the guid instead, and mark it as not a
        # permalink, so each real update gets a distinct guid while
        # <link> still correctly points at the one live page.
        if it['url'] == '/now/':
            guid = f"{link}#{it['date'].strftime('%Y-%m-%d')}"
            guid_attr = 'false'
        else:
            guid = link
            guid_attr = 'true'

        parts.append('<item>')
        parts.append(f'<title>{title}</title>')
        parts.append(f'<link>{link}</link>')
        parts.append(f'<guid isPermaLink="{guid_attr}">{escape(guid)}</guid>')
        parts.append(f'<pubDate>{pub}</pubDate>')
        for cat in categories:
            parts.append(f'<category>{escape(cat)}</category>')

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