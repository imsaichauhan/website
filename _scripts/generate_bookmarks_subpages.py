#!/usr/bin/env python3
"""Generate all bookmark subpage snippets from _data/<id>.yml and music data.

Produces:
  bookmarks/media/_sections.qmd
  bookmarks/reading/_sections.qmd
  bookmarks/system/_sections.qmd
  bookmarks/curiosities/_sections.qmd

The media page may include a "music" section that reads _data/music.json
(produced by _scripts/fetch_music.py).
"""

import json
import yaml
import datetime
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "_data"
OUTPUT_BASE = ROOT / "bookmarks"
MUSIC_JSON = DATA_DIR / "music.json"

# ---- Templates ----

ALBUM_CARD = """\
    <div class="music-card">
      <img class="music-cover" src="/_assets/images/music-covers/{file}" alt="Album cover: {title} by {artist}" loading="lazy">
      <p class="music-caption-title">{title}</p>
      <p class="music-caption-artist">{artist}</p>
    </div>"""

MUSIC_SECTION = """\
<div class="bm-section" id="{section_id}">
  <div class="bm-header">
    <div class="bm-header-left">
      <h3 class="bm-label">{label}</h3>
      <p class="bm-context">{context}</p>
    </div>
  </div>
  <div class="music-row">
{albums}
  </div>
</div>"""

LIST_SECTION = """\
<div class="bm-section" id="{section_id}">
  <div class="bm-header">
    <div class="bm-header-left">
      <h3 class="bm-label">{label}</h3>
      <p class="bm-context">{context}</p>
    </div>
  </div>
  <div class="media-list">
{items}
  </div>
</div>"""

MEDIA_ITEM = """\
    <div class="media-item">
      {title_tag}
      {meta_tag}
      {desc_tag}
    </div>"""

FOOTER = """\
<div class="bm-footer">
  <a class="bm-footer-link" href="../">Back to Bookmarks</a>
  <span class="bm-footer-date">Built {build_date}</span>
</div>"""


def slugify(text):
    """Create a URL-friendly id from a label."""
    return re.sub(r'\s+', '-', text.strip().lower())


def build_music_section(sec):
    """Live music grid (requires _data/music.json)."""
    if not MUSIC_JSON.exists():
        print("⚠️  music.json not found – skipping music section")
        return ""

    with open(MUSIC_JSON) as f:
        music_data = json.load(f)

    albums = music_data.get("albums", [])
    if not albums:
        print("⚠️  no albums in music.json – skipping music section")
        return ""

    cards = []
    for album in albums:
        cards.append(ALBUM_CARD.format(
            file=album["file"],
            title=album.get("title", ""),
            artist=album.get("artist", ""),
        ))

    return MUSIC_SECTION.format(
        section_id=slugify(sec["label"]),
        label=sec["label"],
        context=sec["context"],
        albums="\n".join(cards),
    )


def build_list_section(sec):
    """Generic list section (podcasts, films, tools, curiosities, etc.)."""
    items = sec.get("items", [])
    if not items:
        return ""

    rendered = []
    for item in items:
        title = item.get("title", "")
        url = item.get("url", "")
        meta = item.get("meta", "")
        description = item.get("description", "")

        if url:
            title_tag = f'<a href="{url}" class="media-title">{title}</a>'
        else:
            title_tag = f'<span class="media-title">{title}</span>'

        meta_tag = f'<span class="media-meta">{meta}</span>' if meta else '<span class="media-meta"></span>'
        desc_tag = f'<p class="media-description">{description}</p>' if description else ''

        rendered.append(MEDIA_ITEM.format(
            title_tag=title_tag,
            meta_tag=meta_tag,
            desc_tag=desc_tag,
        ))

    return LIST_SECTION.format(
        section_id=slugify(sec["label"]),
        label=sec["label"],
        context=sec.get("context", ""),
        items="\n".join(rendered),
    )


def generate_page(page_id):
    """Generate the _sections.qmd for a single bookmark subpage."""
    yaml_file = DATA_DIR / f"{page_id}.yml"
    if not yaml_file.exists():
        print(f"⏭️  Skipping {page_id} – no data file")
        return

    with open(yaml_file) as f:
        data = yaml.safe_load(f)

    sections = data.get("sections", [])
    html_blocks = []
    for sec in sections:
        sec_type = sec.get("type", "media-list")
        if sec_type == "music":
            block = build_music_section(sec)
        else:
            block = build_list_section(sec)
        if block:
            html_blocks.append(block)

    if not html_blocks:
        print(f"⚠️  No content generated for {page_id}")
        return

    # Append footer with back link and build date
    today = datetime.date.today().strftime("%-d %b %Y")
    html_blocks.append(FOOTER.format(build_date=today))

    output_path = OUTPUT_BASE / page_id / "_sections.qmd"
    output_path.write_text(
        "```{=html}\n" + "\n".join(html_blocks) + "\n```\n",
        encoding="utf-8"
    )
    print(f"✅ Generated {output_path}")


def main():
    for pid in ["media", "reading", "system", "curiosities"]:
        generate_page(pid)

    # ----- add these two lines -----
    today = datetime.date.today().strftime("%-d %b %Y")
    (DATA_DIR / "last_build.txt").write_text(today, encoding="utf-8")
    (DATA_DIR / "build_date.md").write_text(today, encoding="utf-8")
    print(f"✅ Updated build date files: {today}")


if __name__ == "__main__":
    main()