Title: Admin Portal &amp; FFHSIG Archival Roadmap
Date: 2026-12-11
Slug: admin
Template: page
Summary: Archival ingestion status, live Quality Audit dashboard, completed Phase 1–4 milestones, and active Master To-Do list for the Friends of Floating Heritage (FFHSIG) Archive.

<div class="snapshots-callout" style="margin-top:0;margin-bottom:28px;">
  <div>
    <h3>Live Quality &amp; Health Audit Dashboard</h3>
    <p>Inspect every verified strength, rescued table caption, vessels still needing photos or specs, and Phase 4 image parity in one traffic-light HTML report.</p>
  </div>
  <a href="{filename}/pages/audit.md" class="btn-primary">Open Quality Audit Dashboard &rarr;</a>
</div>

## Completed Milestones

### [x] Phases 1–4 Complete Recovery &amp; Integration
- **Phases 1–3 (Vessels &amp; Earlier Editions):** 105 canonical vessels/boatyards/photo collections + 679 vessel photographs + 32 early 2004–2007 static HTML pages + 42 WordPress vessel captures (26 raw stubs tucked in Archival Snapshots).
- **Phase 4 (Broader Archive &amp; 1,031 Photos):** All 393 articles (**80** Event Photo Galleries incl. reclassified Royal Canal 2013, **29** Crew Memories, **25** Publications, **6** Technical Resources, **253** Historical News) + **18** standalone PDF/Word documents + **1,031 / 1,031** Wayback photographs (`393/393` QA parity `OK`).
- **Recovered External Site #1 (`~barge76m`):** 117 files (97 photos + Lorna Baker&rsquo;s full June 2001 history) running on our declarative **76M Companion Site Blueprint** (`content/companion_sites/76m/companion.json`).
- **Codebase Refactor, 53 Rescued Table Captions &amp; FFHSIG Modern Theme:** Unified build into `scripts/archive_lib.py` + `scripts/build_all.py` (~62% less build code), shared `list-filter.js` (eliminating 11 inline scripts), stripped 47 decorative `buttons/` UI icons, shrank Search JSON payload, added universal per-vessel `Search Photos` &amp; `All Mentions` pills, and rebranded cleanly to **Friends of Floating Heritage (FFHSIG)** with custom emblem and dynamic hero/UI.

---

## Active Master To-Do List

- [ ] **TODO — External Websites Discovery Scan:** Search the entire archived codebase &amp; HTML for all external heritage boat websites mentioned (e.g. `murrough.org` for **61M**, `www.bargehibernia.com`, other `homepage.eircom.net/~...` pages, club/IWAI archives) and check Wayback Machine availability for each one.
- [ ] **TODO — Materials &amp; Books Reference Scan (*Cool Metal – Clear Water* &amp; *Fine Lines – Clear Water*):** Search the entire codebase for every mention of reference books, handbooks, and archival materials — specifically *Cool Metal – Clear Water* and *Fine Lines – Clear Water* — to map where book indexes &amp; articles can enrich thin/sparse vessel profiles.
- [ ] **TODO — Full Integration of *Hibernia* (Floatel):** Create the new custom vessel page for ***Hibernia*** using the declarative 76M Blueprint (`content/custom_vessels/` + `companion.json`), combining the user&rsquo;s storyboard, magazine article, provided code, and recovered `www.bargehibernia.com` Wayback archive.
- [ ] **TODO — Third-Party Photo Dump Ingestion &amp; Holding Vessel Pages:** Ingest user-supplied photo dump with boat names in filenames, run automatic fuzzy matching against `vessels_registry.json`, SHA-256 deduplicate, and auto-populate Holding Vessel Pages for boats that have photos but no vessel page yet.
- [ ] **TODO — Human &amp; AI-Agent Continuity Documentation:** Author comprehensive, self-contained continuity documentation (`README.md`, `AGENT_GUIDE.md`, and an accessible HTML `/pages/continuity.html` guide) explaining architecture, rebuild steps, data schemas, and OneDrive/Git workflows so any future maintainer or AI agent can scan and operate the repository effortlessly.
