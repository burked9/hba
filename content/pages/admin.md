Title: Admin Portal &amp; Archival Status
Date: 2026-12-11
Slug: admin
Template: page
Summary: Archival ingestion status, QA parity verification, completed Phase 1–4 milestones, and upcoming Master To-Do list for the Friends of Floating Heritage Archive.

## Completed Phases &amp; Milestones

### [x] Phase 1: Complete 41 Grand Canal Boats
- Downloaded all 41 Grand Canal M-Boat articles + Page 2 of `68M` + 143 photographs.

### [x] Phase 2: All Other Vessels (52 Vessels across 8 Categories)
- Downloaded Bye-Trader Boats (9), Royal Canal Floats (4), Steam Boats (10), Wooden Barges &amp; Boats (6), Horse Boats (10), Dutch Barges (3), Other Vessels (9), and Modern Barges (1) + 536 photographs (**679 vessel photos total**).

### [x] Phase 3: Boatyards, Photos &amp; Alternate Era Editions
- Archived Boatyards, Boatbuilders &amp; Engines (7), Boat Photos (5), 32 early 2004–2007 static HTML pages, and 42 WordPress 2020–2026 vessel/grid captures (with 26 raw stubs tucked in the Archival Snapshots sub-drawer).

### [x] 20-Point UX, Design &amp; Data Overhaul
- Canal Navy (`#13294b`) header bar &amp; authentic HBA crest logo/favicon; dedicated two-column `vessel_detail.html` with sticky Technical Specifications infobox, Edition Switcher, Prev/Next links, Lightbox2 zoom, 480px Pillow thumbnails, and SHA-256 HDD-dump ingest pipeline (`scripts/ingest_dump.py`).

### [x] Recovered External Website #1: `homepage.eircom.net/~barge76m/`
- Downloaded all **117 files** (0 failures): Lorna Baker&rsquo;s complete June 2001 history + **97 full-size photos** across 9 Summer 2003 voyage albums.
- Promoted to our reusable **Rank #1 Full-Width Preserved Skipper Site** template (`/archive/vessels/grand-canal-boats/76m/barge76m-site/`) linked from `76M`&rsquo;s top Vessel Tab Bar with interactive album filter pills.

### [x] To-Do #1 — Full Phase 4 Integration, 1,031 Embedded Photos &amp; Unified Entity Graph
- Downloaded all **1,031 / 1,031** Wayback-available Phase 4 photographs (`0` failures; `1,006` unique new files organized under `content/images/archive/{photos,news,publications,memories,about}/`, `24` SHA-256 deduplicated against existing vessel photos).
- Integrated **393 Phase 4 Joomla articles** + **18 standalone PDF/Word documents**:
  - **Event Photo Galleries:** `72` full-width Lightbox2 galleries
  - **Crew Memories &amp; Oral Histories:** `29` articles
  - **Publications &amp; References:** `25` articles (multi-page continuations stitched)
  - **Technical &amp; Waterways Resources:** `14` articles
  - **Historical News &amp; Rally Reports (2001–2017):** `253` articles (searchable/year-filterable)
  - **Archival Documents Library:** `18` PDFs &amp; Word docs (`1935 GCC Court of Inquiry`, `Floating Heritage on the Barrow`, etc.)
- **QA Parity Audit:** All `393 / 393` articles passed `100%` image-count parity (`rendered_figures + missing_from_wayback == original_html_images`) — downloadable QA checklist at [`phase4_qa_audit.csv`]({static}/data/phase4_qa_audit.csv).
- **Rank #1 + Rank #2 Unified Cross-Archive Graph:** Indexed **1,896 captioned photographs** (`photos_index.json`) and **548 full-text records** (`search_index.json`); added live **Photographs Tab** in Search; auto-injected **"Also Appears Elsewhere"** cross-references onto **66 / 105** vessels; launched **Explore by Waterway, Builder &amp; Era** discovery hub (`/archive/explore/`).

---

## Upcoming Master To-Do List

- [ ] **To-Do #2 — Third-Party Photo Dump Ingestion &amp; Holding Vessel Pages:**
  - Ingest user-supplied photo dump where filenames contain boat names.
  - Run automatic **fuzzy vessel-name matching** against `vessels_registry.json`, SHA-256 deduplicating against existing images.
  - Generate a list of newly discovered vessels that now have photographs but no vessel page yet, and **auto-populate Holding Vessel Pages** (`Status: Holding Record — Photo Preserved, History Needed`).
- [ ] **To-Do #2b — Mine Published Books, Handbooks &amp; Index Pages:**
  - Extract vessel references, histories, and indexes from user-supplied physical/PDF handbooks and waterways books to flesh out holding vessel pages and enrich existing profiles.
- [ ] **To-Do #3 — External Bonus Websites Audit (`bargehibernia.net` + Site-Wide Link Scan):**
  - Re-query Wayback Machine CDX for **`bargehibernia.net`** (*Hibernia* floatel) once Internet Archive exits brief maintenance.
  - Scan all archived HTML/Markdown across the entire repository for other extinct external boat websites (e.g., `murrough.org`, other `homepage.eircom.net/~...` pages) and check Wayback Machine for each one.
