# Heritage Boat Association (HBA) Digital Archive

An independent historical preservation archive of the **Heritage Boat Association** (`heritageboatassociation.ie`) vessel histories, crew recollections, boatbuilder records, and photographs across all three historical website eras (2004–2007 static HTML, 2008–2019 Joomla CMS, and 2020–2026 WordPress), built with **Pelican** and deployed to **GitHub Pages**.

## Core Archival Principle
> **Preserve everything in raw form first, then organize and present the cleanest canonical view — while keeping every historical edition accessible inside the Archival Snapshots drawer.**

## Project Structure
```text
hba/
├── raw_archive/                  # Immutable source captures (Wayback HTML, CDX indexes)
│   ├── cdx/                      # Wayback Machine CDX domain & asset tables
│   ├── cms_articles/             # 2008–2019 Joomla vessel & archive HTML (raw id_ mode)
│   ├── cms_categories/           # 2008–2019 Joomla category index HTML
│   ├── static_2004_2007/         # 2004–2007 FrontPage static HTML pages
│   ├── wp_2020_2026/             # 2020–2026 WordPress HTML captures
│   └── hdd_dump/                 # Intake drop-zone for future hard-drive dumps (.gitignored)
├── content/
│   ├── archive/
│   │   ├── vessels/              # 105 canonical vessels across 11 categories + sub-editions
│   │   └── snapshots/            # Archival Snapshots sub-drawer index
│   ├── data/
│   │   ├── vessels_registry.json # Single source of truth for structured vessel metadata
│   │   ├── search_index.json     # Full-text client-side search index
│   │   └── media_manifest.json   # URL-to-local filename provenance map
│   ├── images/
│   │   ├── vessels/              # Full-resolution archived photographs (for Lightbox2)
│   │   └── thumbs/               # 480px web-optimized thumbnails (for fast category grids)
│   └── pages/                    # About, Archive Hub, Full-Text Search, Admin Roadmap
├── scripts/
│   ├── build_archive.py          # Master parser: raw HTML -> Pelican Markdown + JSON + Thumbs
│   ├── ingest_dump.py            # SHA-256 deduplicator & hull tagger for hard-drive dumps
│   ├── 05_fetch_phase2_and_3.py  # Wayback scraper (Phases 2 & 3)
│   ├── 07_fetch_phase4_all.py    # Resumable Wayback scraper (Phase 4: News/Memories/PDFs)
│   └── legacy/                   # Archived Phase 1 prototype scripts
├── theme/                        # Custom Pelican theme (Canal Navy + HBA Crest + Lightbox2)
├── pelicanconf.py                # Local development Pelican configuration
└── publishconf.py                # Production GitHub Pages configuration
```

## Common Workflows

### Rebuild all Vessel Pages, Thumbnails & Search Index
```bash
python3 scripts/build_archive.py
```

### Local Preview
```bash
pip install -r requirements.txt
pelican content -o output -s pelicanconf.py
python3 -m http.server -d output 8000
```

### Ingesting a Future Hard-Drive Dump
1. Copy or mount incoming files inside `raw_archive/hdd_dump/<batch_name>/` (ignored by Git so large raw dumps don't bloat the repo).
2. Run the SHA-256 deduplicator & hull-number tagger:
   ```bash
   python3 scripts/ingest_dump.py
   ```
3. Review the generated `raw_archive/sources_manifest.csv` to see unique files, exact duplicates, and auto-detected vessel registration numbers (`31M`–`79M`, `4B`, `34B`, `4E`, etc.).

### Resuming Phase 4 Archiving (News, Memories, Publications, PDFs)
```bash
python3 scripts/07_fetch_phase4_all.py
```
