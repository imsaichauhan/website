.PHONY: bookmarks projects images all build photos photos-clean copy-originals thumbnails generate rss music subpages

bookmarks:
	_scripts/run.sh bookmarks

projects:
	_scripts/run.sh projects

images:
	_scripts/run.sh images

all: bookmarks projects

# Fetch top albums from Last.fm → writes _data/music.json
music:
	@echo "Fetching music data from Last.fm…"
	python3 _scripts/fetch_music.py

# Generate all bookmark subpage snippets (media, reading, system, curiosities)
# Requires music.json to exist, so run 'music' first
subpages:
	@echo "Generating all bookmark subpages…"
	python3 _scripts/generate_bookmarks_subpages.py

# Full generation pipeline
generate: thumbnails photos bookmarks projects music subpages
	python3 _scripts/calculate-reading-time.py --all
	python3 _scripts/generate-projects.py
	@echo "All content generated from data files"

build: generate
	quarto render
	_scripts/copy_originals_to_site.sh
	sh _scripts/copy_lineage_pdf.sh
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