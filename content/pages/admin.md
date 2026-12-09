Title: Admin Portal & Archival Status
Date: 2026-12-09
Slug: admin
Template: page
Summary: Archival ingestion status, completed UX/data milestones, and remaining Phase 4 scraping tasks for the HBA Archive.

## Completed Phases &amp; Milestones

### [x] Phase 1: Complete 41 Grand Canal Boats
- Downloaded all 41 Grand Canal M-Boat articles + Page 2 of `68M`.
- Downloaded all 143 unique photographs from the Wayback Machine.
- Extracted Technical Details tables and narratives into Pelican Markdown and `content/data/vessels_registry.json`.

### [x] Phase 2: All Other Vessels (52 Vessels across 8 Categories)
- Downloaded Bye-Trader Boats (9), Royal Canal Floats (4), Steam Boats (10), Wooden Barges &amp; Boats (6), Horse Boats (10), Dutch Barges (3), Other Vessels (9), and Modern Barges (1).
- Downloaded all 536 remaining vessel &amp; static era images (**679 full-resolution archival images total**).

### [x] Phase 3: Boatyards, Photos &amp; Alternate Era Editions
- Archived Boatyards, Boatbuilders &amp; Engines (7) and Boat Photos (5).
- Archived all 77 static HTML pages from the 2004–2007 era (`raw_archive/static_2004_2007/`) and converted 32 early vessel pages with cross-links to the canonical vessel profiles.
- Archived all 42 WordPress vessel &amp; regional overview pages from the 2020–2026 era.

### [x] UX, Design, Data &amp; Repository Overhaul (20-Point Upgrade)
- **Canal Navy Header &amp; Authentic HBA Crest** (`#13294b` header bar, embroidered crest logo &amp; favicon, crisp white &amp; cool-slate surfaces, zero broken nav links, responsive mobile hamburger drawer).
- **Dedicated Two-Column Vessel Template (`vessel_detail.html`)** with sticky Technical Specifications infobox, top Edition Switcher pills, Prev/Next vessel links, one-click Copy Citation box, and full-width Lightbox2 gallery mode for Boat Photos.
- **Full-Text Search &amp; Instant Table Filters** powered by `content/data/search_index.json` (137 indexed records) + filterable Master Roll Call on homepage and category pages.
- **Natural Hull-Number Sorting** (`31M, 32E, 34M… 79M`, `4B, 31B, 34B… 107B`), **457 Pillow 480px Web Thumbnails**, **Prose Spec Extraction** (raising engine coverage to 78%, construction to 68%, year built to 84%), and **Archival Snapshots Sub-Drawer** separating 26 raw WordPress stubs into a collapsible drawer.
- **HDD-Dump Readiness:** Consolidated `content/data/`, archived legacy scripts in `scripts/legacy/`, added `scripts/ingest_dump.py` (SHA-256 deduplicator) and `raw_archive/hdd_dump/` staging area.

---

## Remaining Work

### [ ] Phase 4: Remaining Website Sections &amp; Documents (Saved Until Last)
- Run `python3 scripts/07_fetch_phase4_all.py` when ready to download the remaining Memories, Publications, Resources, Photo Galleries, Latest News, and 18 standalone PDF/Word documents from the Internet Archive.
