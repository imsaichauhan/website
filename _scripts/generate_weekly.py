#!/usr/bin/env python3
"""generate_weekly.py

Generates week/_sections.qmd (included by week/index.qmd) from every
_data/weekly/<YYYY-Www>.yml file.

Source of truth: one YAML file per week, named by ISO week
(e.g. 2026-W50.yml). ISO week strings sort lexicographically in the same
order as chronological order, so no date parsing is needed to order
entries — the same trick _scripts/generate_now.py already relies on for
then/<YYYY-MM-DD>/ folder names.

Each file has:
  label: "Dec 8"       # human-readable week label shown on the page.
                        # Write just "Mon D" — this script appends " · YYYY"
                        # automatically, but only on the chronologically
                        # first week rendered for a given year, so the year
                        # isn't repeated on every single block.
  items:                # optional; omit or leave empty for a week with
    - tag: book         # nothing logged — that week is skipped entirely,
      title: "..."      # no empty placeholder block is rendered.
      creator: "..."
      note: "..."       # optional one-line reaction

  Quote items use `text` + `source` instead of `title` + `creator`:
    - tag: quote
      text: "..."
      source: "..."

This script does not touch now/index.qmd, then/, or anything under
bookmarks/ — it only reads _data/weekly/*.yml and writes week/_sections.qmd.
Safe to run on every build, fully idempotent.
"""

import html
import re
import sys
from datetime import date
from pathlib import Path

try:
    import yaml
except Exception:
    print("PyYAML is required: pip install pyyaml", file=sys.stderr)
    raise

ROOT = Path(__file__).resolve().parents[1]
WEEKLY_DIR = ROOT / "_data" / "weekly"
OUTPUT_FILE = ROOT / "week" / "_sections.qmd"

# Number of most-recent logged weeks shown directly on the page; anything
# older is tucked into a collapsed "View older logs" <details> disclosure
# instead of rendered inline.
RECENT_WEEKS_SHOWN = 4

# Fixed category enum, in the order items should be sorted within a week,
# regardless of what order they're listed in the source YAML. Extend this
# tuple (and TAG_LABELS below) in one place to add a new category.
TAG_ORDER = (
    "book",
    "article",
    "poem",
    "story",
    "play",
    "movie",
    "tv",
    "podcast",
    "album",
    "quote",
)

TAG_LABELS = {
    "book": "Book",
    "article": "Article",
    "poem": "Poem",
    "story": "Story",
    "play": "Play",
    "movie": "Movie",
    "tv": "TV",
    "podcast": "Podcast",
    "album": "Album",
    "quote": "Quote",
}

WEEK_FILE_RE = re.compile(r"^\d{4}-W\d{2}\.ya?ml$")


def esc(s):
    """HTML-escape plain text fields; these come from trusted hand-authored
    YAML, not user input, but escaping keeps stray & / < / > from breaking
    the generated markup if they ever show up in a title or note."""
    return html.escape(str(s), quote=False)


def find_weekly_files():
    """All _data/weekly/<YYYY-Www>.yml files, sorted oldest -> newest by
    filename (ISO week strings sort lexicographically = chronologically)."""
    if not WEEKLY_DIR.exists():
        return []
    files = [p for p in WEEKLY_DIR.iterdir() if WEEK_FILE_RE.match(p.name)]
    return sorted(files, key=lambda p: p.name)


def year_from_filename(path):
    """'2026-W50.yml' -> '2026'"""
    return path.name[:4]


def year_week_from_filename(path):
    """'2026-W50.yml' -> (2026, 50)"""
    year = int(path.name[:4])
    week = int(path.name[6:8])
    return year, week


def month_label_from_filename(path):
    """'2026-W50.yml' -> 'Dec'. ISO week -> Monday of that week -> month
    abbreviation, via the standard library (date.fromisocalendar), so no
    hand-rolled week/date math is needed."""
    year, week = year_week_from_filename(path)
    monday = date.fromisocalendar(year, week, 1)
    return monday.strftime("%b")


def render_row(item):
    tag = item.get("tag", "").strip().lower()
    label = TAG_LABELS.get(tag, tag.title() or "?")

    if tag == "quote":
        text = esc(item.get("text", ""))
        source = esc(item.get("source", ""))
        body = (
            f'<p class="week-row-quote-text">&ldquo;{text}&rdquo;</p>\n'
            f'      <p class="week-row-quote-source">&middot; {source}</p>'
        )
    else:
        title = esc(item.get("title", ""))
        creator = esc(item.get("creator", ""))
        url = item.get("url", "")

        title_html = f'<a href="{esc(url)}">{title}</a>' if url else title

        title_line = f'<span class="week-row-title">{title_html}</span>'
        if creator:
            title_line += f' <span class="week-row-creator">&middot; {creator}</span>'

        body = f'<p class="week-row-title-line">{title_line}</p>'

        note = item.get("note", "")
        if note:
            body += f'\n      <p class="week-row-note">{esc(note)}</p>'

    return (
        '    <div class="week-row">\n'
        f'      <div class="week-row-tag">{esc(label)}</div>\n'
        f'      <div class="week-row-body">\n      {body}\n      </div>\n'
        '    </div>'
    )


def render_week_block(path, data, show_year):
    """Returns the HTML block for this week, or None if it has no items
    (a week with nothing logged is skipped entirely, never rendered as an
    empty placeholder)."""
    label = data.get("label", path.stem)
    items = data.get("items") or []
    if not items:
        return None

    # Stable sort by fixed tag order; unknown tags sort last, in the order
    # they appeared, rather than erroring.
    def sort_key(item):
        tag = item.get("tag", "").strip().lower()
        try:
            return TAG_ORDER.index(tag)
        except ValueError:
            return len(TAG_ORDER)

    ordered_items = sorted(items, key=sort_key)
    rows = "\n".join(render_row(item) for item in ordered_items)

    year = year_from_filename(path)
    header_label = (
        f'{esc(label)} <span class="week-year">&middot; {year}</span>'
        if show_year else esc(label)
    )
    anchor_id = path.stem  # e.g. "2026-W50" — used by the month-jump strip

    return (
        f'<div class="week-block" id="{anchor_id}">\n'
        f'  <h2 class="week-block-header">{header_label}</h2>\n'
        f'{rows}\n'
        '</div>'
    )


def render_jump_strip(rendered_paths):
    """rendered_paths: paths of weeks that actually produced a block,
    oldest -> newest. Builds a "<year> — Jan Feb Mar ..." strip per year,
    newest year first, one link per *month that has at least one logged
    week* (not one link per week — several weeks can share a month). Each
    month link jumps to that month's earliest logged week-block, since
    there's no separate per-month page, only anchors on week blocks."""
    if not rendered_paths:
        return ""

    # year -> month label -> anchor id of that month's first (oldest)
    # logged week, so clicking a month lands at its earliest entry.
    by_year_month = {}
    for path in rendered_paths:  # oldest -> newest
        year = year_from_filename(path)
        month = month_label_from_filename(path)
        by_year_month.setdefault(year, {}).setdefault(month, path.stem)

    # Calendar month order (not alphabetical), so "Jan Feb Mar" reads
    # correctly rather than sorted-string order.
    month_order = [date(2000, m, 1).strftime("%b") for m in range(1, 13)]

    year_blocks = []
    for year in sorted(by_year_month.keys(), reverse=True):
        months_present = by_year_month[year]
        links = " ".join(
            f'<a href="#{months_present[m]}">{m}</a>'
            for m in month_order
            if m in months_present
        )
        year_blocks.append(f'<span class="week-jump-year">{year}</span> {links}')

    return '<div class="week-jump">\n' + "\n".join(year_blocks) + '\n</div>'


def main():
    files = find_weekly_files()  # oldest -> newest

    if not files:
        print(
            "⚠️  No _data/weekly/*.yml files found — week/_sections.qmd not written.",
            file=sys.stderr,
        )
        return

    data_by_path = {}
    for path in files:
        data_by_path[path] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    # Only weeks that actually have items count toward "last week of the
    # year" (so the year label lands on a *rendered* block, not on a
    # skipped empty week that happens to be chronologically last).
    # The page reads newest -> oldest, so the year label is stamped on the
    # newest rendered week of each year: that's the first one a reader
    # reaches scrolling down into that year, and it stays implied for every
    # earlier week below it until the next year boundary.
    rendered_paths = [p for p in files if (data_by_path[p].get("items") or [])]

    last_rendered_in_year = {}
    for path in rendered_paths:  # oldest -> newest
        y = year_from_filename(path)
        last_rendered_in_year[y] = path  # keep overwriting -> ends up newest

    paths_newest_first = list(reversed(rendered_paths))
    recent_paths = paths_newest_first[:RECENT_WEEKS_SHOWN]
    older_paths = paths_newest_first[RECENT_WEEKS_SHOWN:]  # still newest -> oldest

    def build_block(path):
        show_year = last_rendered_in_year.get(year_from_filename(path)) == path
        return render_week_block(path, data_by_path[path], show_year=show_year)

    recent_blocks = [b for b in (build_block(p) for p in recent_paths) if b]
    older_blocks = [b for b in (build_block(p) for p in older_paths) if b]

    output = "\n\n".join(recent_blocks)

    if older_blocks:
        # Month-jump strip only covers the older, collapsed entries — the
        # recent ones are already visible above, so jumping within them
        # adds nothing. render_jump_strip expects oldest -> newest.
        jump_strip = render_jump_strip(list(reversed(older_paths)))
        older_html = jump_strip + "\n\n" + "\n\n".join(older_blocks)
        output += (
            "\n\n<details class=\"week-older\">\n"
            "  <summary>View older logs</summary>\n"
            f"  <div class=\"week-older-content\">\n{older_html}\n  </div>\n"
            "</details>"
        )

    output += "\n"

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        "```{=html}\n" + output + "```\n",
        encoding="utf-8",
    )
    total = len(recent_blocks) + len(older_blocks)
    print(
        f"✅ Generated {OUTPUT_FILE} "
        f"({len(recent_blocks)} recent, {len(older_blocks)} older, {total} total)"
    )


if __name__ == "__main__":
    main()