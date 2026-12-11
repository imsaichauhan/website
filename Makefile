.PHONY: bookmarks projects images all build photos photos-clean copy-originals thumbnails generate rss music subpages

bookmarks:
	_scripts/run.sh bookmarks

projects:
	_scripts/run.sh projects

images:
	_scripts/run.sh images

all: bookmarks projects

# Fetch top albums from Last.fm → writes _data/music.json
# DISABLED (11 Dec 2026): Last.fm now requires a Pro subscription for API
# access (policy change effective 1 Dec 2026). _data/music.json and the
# music grid on the Media bookmarks page stay as a frozen snapshot (last
# fetched 26 Nov 2026). Uncomment below and re-add `music` to the
# `generate` target's dependency list if API access is restored.
# music:
# 	@echo "Fetching music data from Last.fm…"
# 	python3 _scripts/fetch_music.py

# Generate all bookmark subpage snippets (media, reading, system, curiosities)
# Reads _data/music.json if present; falls back to skipping the music
# section gracefully if it's missing.
subpages:
	@echo "Generating all bookmark subpages…"
	python3 _scripts/generate_bookmarks_subpages.py

# Stamp colophon/index.qmd with the current build date.
# Reads _data/last_build.txt (written by generate_bookmarks_subpages.py) and
# substitutes it into the <span id="last-built-date"> anchor, idempotently —
# safe to run on every build regardless of what date was there before.
colophon-date:
	@echo "Stamping colophon with build date…"
	@BUILD_DATE=$$(cat _data/last_build.txt) && \
	sed -i -E 's@(<span id="last-built-date">)[^<]*(</span>)@\1'"$$BUILD_DATE"'\2@' colophon/index.qmd

# Full generation pipeline
# `music` is left out of the dependency list below while it's disabled
# (see note above the commented-out `music` target).
generate: thumbnails photos bookmarks projects subpages colophon-date
	python3 _scripts/calculate-reading-time.py --all
	python3 _scripts/generate-projects.py
	python3 _scripts/generate_now.py
	python3 _scripts/generate_weekly.py
	@echo "All content generated from data files"

build: generate
	quarto render
	_scripts/copy_originals_to_site.sh
	@echo "Site built (RSS generated automatically by Quarto post-render)."

rss:
	python3 _scripts/generate_rss.py

photos:
	python3 _scripts/generate-photos.py

photos-clean:
	find _assets/images/photos -name "thumbnails" -type d -exec rm -rf {} +

thumbnails:
	python3 _scripts/generate-thumbnails.py

thumbnails-force:
	python3 _scripts/generate-thumbnails.py --force

copy-originals:
	@echo "Copying photo originals into _site…"
	_scripts/copy_originals_to_site.sh