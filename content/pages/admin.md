Title: Admin Portal & Archival Status
Date: 2026-12-10
Slug: admin
Template: page
Summary: Archival ingestion status, completed milestones, active downloads, and master To-Do list for the Friends of Floating Heritage HBA Archive.

## Completed Phases &amp; Milestones

### [x] Phase 1: Complete 41 Grand Canal Boats
- Downloaded all 41 Grand Canal M-Boat articles + Page 2 of `68M` + 143 photographs.
- Extracted Technical Details tables and narratives into Pelican Markdown and `content/data/vessels_registry.json`.

### [x] Phase 2: All Other Vessels (52 Vessels across 8 Categories)
- Downloaded Bye-Trader Boats (9), Royal Canal Floats (4), Steam Boats (10), Wooden Barges &amp; Boats (6), Horse Boats (10), Dutch Barges (3), Other Vessels (9), and Modern Barges (1) + 536 remaining vessel photographs (**679 photos total**).

### [x] Phase 3: Boatyards, Photos &amp; Alternate Era Editions
- Archived Boatyards, Boatbuilders &amp; Engines (7), Boat Photos (5), 32 early 2004–2007 static HTML pages, and 42 WordPress 2020–2026 vessel/grid pages.

### [x] 20-Point UX, Design, Data &amp; Repository Overhaul
- Canal Navy (`#13294b`) header bar &amp; authentic HBA crest logo/favicon; dedicated two-column `vessel_detail.html` with sticky Technical Specifications infobox, Edition Switcher, Prev/Next navigation, Lightbox2 on 130 pages, 457 Pillow 480px thumbnails, Full-Text Search (137 records), Archival Snapshots Sub-Drawer, and SHA-256 HDD-dump ingest pipeline (`scripts/ingest_dump.py`).

### [x] Phase 4 HTML &amp; Standalone Documents Downloaded
- Downloaded all **400** remaining Joomla articles &amp; continuations (Memories, Publications, Resources, Event Photo Galleries, Latest News), **154** remaining WordPress pages, and all **18 / 18** standalone PDF &amp; Word documents (`content/documents/`) with **0 failures**.

---

## Active &amp; Upcoming Master To-Do List

- [ ] **Immediate Priority — `homepage.eircom.net/~barge76m/`:** Download `history.html`, all 9 voyage caption pages, and all **97 full-size photos** via `scripts/08_fetch_barge76m.py`, and integrate directly into the **76M** vessel page.
- [ ] **To-Do #1 — Phase 4 Photographs (1,030 images) &amp; Site Integration:** Download and SHA-256 deduplicate all 1,030 embedded Phase 4 photographs into organized `content/images/archive/<section>/` folders via `scripts/09_fetch_phase4_images.py`, embed deterministically into Phase 4 Pelican pages + Full-Text Search, and verify 100% image-count parity with a QA audit report.
- [ ] **To-Do #2 — Third-Party Photo Dump Ingestion:** Match, SHA-256 deduplicate, and upload user-supplied third-party photo dump alongside scraped archival images via `raw_archive/hdd_dump/` and `scripts/ingest_dump.py`.
- [ ] **To-Do #3 — External Bonus Sites Audit:** Scan all archived HTML/Markdown across the entire repository for external heritage boat websites (e.g. `murrough.org`, other `homepage.eircom.net/~...` pages, club sites), check the Wayback Machine for each one, and archive surviving sites.
