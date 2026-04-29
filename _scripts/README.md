# Scripts Directory

This directory contains automation scripts for the PROGRESS website.

## Content Generation Scripts

### generate-bookmarks.py
**Purpose:** Generate the bookmarks landing page from YAML data.

**Input:** `_data/bookmarks.yml`  
**Output:** `bookmarks/index.qmd`

**Usage:**
    _scripts/run.sh bookmarks

### generate_bookmarks_subpages.py
**Purpose:** Generate all bookmark category subpages (media, reading, system, curiosities).

**Input:** `_data/<category>.yml`, `_data/music.json`  
**Output:** `bookmarks/<category>/_sections.qmd`

**Produces:**
- `bookmarks/media/_sections.qmd` (includes music section from Last.fm)
- `bookmarks/reading/_sections.qmd`
- `bookmarks/system/_sections.qmd`
- `bookmarks/curiosities/_sections.qmd`

### generate-projects.py
**Purpose:** Generate the projects landing page and featured project metadata.

**Input:** Project directories under `projects/`  
**Output:** `projects/index.qmd`

**Usage:**
    _scripts/run.sh projects

### generate-photos.py
**Purpose:** Generate photo collection pages from directory structure.

**Input:** `_assets/images/photos/` directory structure  
**Output:** Photo collection `.qmd` files

**Usage:**
    make photos

### generate-thumbnails.py
**Purpose:** Generate optimized thumbnails from original photo files.

**Input:** Original photos in `_assets/images/photos/`  
**Output:** Thumbnails in `_assets/images/photos/*/thumbnails/`

**Usage:**
    make thumbnails        # Generate only missing thumbnails
    make thumbnails-force  # Regenerate all thumbnails

### fetch_music.py
**Purpose:** Fetch top albums and recent scrobbles from Last.fm API.

**Input:** `.lastfm.env` (API key)  
**Output:** `_data/music.json`

**Usage:**
    make music

### calculate-reading-time.py
**Purpose:** Calculate and inject reading time estimates into all project pages.

**Input:** Project `.qmd` files  
**Output:** Updated files with reading time frontmatter

**Usage:**
    python3 _scripts/calculate-reading-time.py --all

### generate_rss.py
**Purpose:** Generate RSS feed from project and content pages.

**Output:** `rss.xml`

**Usage:**
    make rss

(Note: RSS is also generated automatically after every `make build` via Quarto’s post-render hook.)

## Utility Scripts

### download-bookmark-images.sh
**Purpose:** Download and cache bookmark category images from remote sources (manual setup).

**Input:** Remote URLs defined in script  
**Output:** `_assets/images/bookmarks/`

### copy_originals_to_site.sh
**Purpose:** Copy high-quality original photos to the compiled site.

**Output:** `_site/_assets/images/photos/`

**Usage:** Called automatically during `make build`

### create-404-redirect.sh
**Purpose:** Generate `404.html` redirect page.

**Output:** `_site/404.html`

**Usage:** Called automatically during `make build`

### run.sh (single entrypoint)
**Purpose:** Unified wrapper for content generation tasks.

**Usage:**
    _scripts/run.sh bookmarks    # regenerate bookmarks/index.qmd
    _scripts/run.sh projects     # regenerate projects/index.qmd
    _scripts/run.sh images       # download bookmark images
    _scripts/run.sh all          # bookmarks + projects
    _scripts/run.sh help         # show this help

## Build Workflow

### Full Build Pipeline
    make build

This runs:

- `make thumbnails` – Generate missing photo thumbnails
- `make photos` – Generate photo collection pages
- `make bookmarks` – Regenerate bookmark index
- `make projects` – Regenerate project index
- `make music` – Fetch latest music data
- `make subpages` – Generate all bookmark subpage snippets (media, reading, system, curiosities)
- `python3 _scripts/calculate-reading-time.py --all` – Update reading times
- `python3 _scripts/generate-projects.py` – Regenerate project metadata
- `quarto render` – Build site (RSS and 404 page are created automatically during this step)
- `_scripts/copy_originals_to_site.sh` – Copy high-res photos

## Quick Workflows

### Update bookmarks:
    nano _data/bookmarks.yml
    make bookmarks && quarto render

### Regenerate all content:
    make generate && quarto render

## Requirements

- Python 3.13+ with virtual environment
- Dependencies: PyYAML, Playwright, Last.fm API key (for music sync)
- Quarto (for site rendering)

### Install Python dependencies:
    pip install -r _scripts/requirements.txt