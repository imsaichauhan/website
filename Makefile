PY := .venv/bin/python
RUN := _scripts/run.sh
QUARTO_VERSION := 1.5.56
QUARTO_TAR_URL := https://github.com/quarto-dev/quarto-cli/releases/download/v$(QUARTO_VERSION)/quarto-$(QUARTO_VERSION)-linux-amd64.tar.gz

# If quarto is already in PATH (local machine), use it directly
ifneq ($(shell command -v quarto 2>/dev/null),)
  QUARTO_BIN := quarto
else
  # CI: install to /tmp and use the extracted binary
  QUARTO_INSTALL_DIR := /tmp/quarto-$(QUARTO_VERSION)
  QUARTO_BIN := $(QUARTO_INSTALL_DIR)/bin/quarto
  QUARTO_STAMP := $(QUARTO_INSTALL_DIR).installed
endif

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

# Install Quarto only if it's missing (used only in CI)
$(QUARTO_STAMP):
	@echo "Quarto not found. Installing Quarto $(QUARTO_VERSION)..."
	curl -fsSL $(QUARTO_TAR_URL) -o /tmp/quarto.tar.gz
	tar xzf /tmp/quarto.tar.gz -C /tmp
	rm -f /tmp/quarto.tar.gz
	touch $(QUARTO_STAMP)

build: generate $(QUARTO_STAMP)
	$(QUARTO_BIN) render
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