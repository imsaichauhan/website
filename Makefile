PY := .venv/bin/python
RUN := _scripts/run.sh
QUARTO_VERSION := 1.5.56
QUARTO_URL := https://github.com/quarto-dev/quarto-cli/releases/download/v$(QUARTO_VERSION)/quarto-$(QUARTO_VERSION)-linux-amd64.deb

.PHONY: bookmarks projects images all build photos photos-clean copy-originals thumbnails generate rss

bookmarks:
	$(RUN) bookmarks

projects:
	$(RUN) projects

images:
	$(RUN) images

all: bookmarks projects

# Generate all content from data files (run before quarto render)
# In CI (Cloudflare Pages) all generated files are already committed – skip this step
ifneq ($(CI),)
generate:
	@echo "Skipping content generation in CI – using committed files"
else
generate: thumbnails photos bookmarks projects
	python _scripts/calculate-reading-time.py --all
	python _scripts/generate-projects.py
	@echo "All content generated from data files"
endif

# Install Quarto if it's not already available
QUARTO := $(shell command -v quarto 2> /dev/null)
install-quarto:
ifndef QUARTO
	@echo "Quarto not found. Installing Quarto $(QUARTO_VERSION)..."
	curl -fsSL $(QUARTO_URL) -o /tmp/quarto.deb
	dpkg -i /tmp/quarto.deb
	rm -f /tmp/quarto.deb
else
	@echo "Quarto already installed at $(QUARTO)"
endif

build: install-quarto generate
	quarto render
	# Copy photo assets to _site (thumbnails and originals)
	mkdir -p _site/_assets/images/photos
	cp -r _assets/images/photos/* _site/_assets/images/photos/ 2>/dev/null || true
	# Ensure originals are restored after a render (copies may be overwritten by render)
	$(MAKE) copy-originals
	# Generate RSS feed after render
	$(MAKE) rss

# Generate RSS feed (run after quarto render)
rss:
	python _scripts/generate_rss.py

photos:
	python _scripts/generate-photos.py

photos-clean:
	find _assets/images/photos -name "thumbnails" -type d -exec rm -rf {} +

thumbnails:
	python _scripts/generate-thumbnails.py

thumbnails-force:
	python _scripts/generate-thumbnails.py --force

copy-originals:
	@echo "Copying photo originals into _site..."
	_scripts/copy_originals_to_site.sh