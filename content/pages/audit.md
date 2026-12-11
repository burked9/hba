Title: Live Archive Quality &amp; Health Audit
Date: 2026-12-11
Slug: audit
Template: page
Summary: Transparent traffic-light quality dashboard showing verified strengths, rescued captions, image parity, and exact vessels/articles needing enrichment.

<p class="lead-text">Auto-generated on every archive build by <code>scripts/build_all.py</code> so you can immediately see <strong>what is spotless</strong> and <strong>where editorial love, book research, or photo dumps will have the biggest impact</strong>.</p>

<div class="audit-kpi-grid">
  <div class="audit-kpi is-good"><strong>105</strong><span>Canonical Vessels &amp; Refs</span></div>
  <div class="audit-kpi is-good"><strong>1,849</strong><span>Clean Captioned Photos</span></div>
  <div class="audit-kpi is-good"><strong>373/373</strong><span>Phase 4 Image Parity OK</span></div>
  <div class="audit-kpi is-good"><strong>53</strong><span>Rescued HTML Table Captions</span></div>
  <div class="audit-kpi is-good"><strong>67/105</strong><span>Cross-Linked Vessels</span></div>
  <div class="audit-kpi is-warn"><strong>5</strong><span>Vessels Without Photo</span></div>
</div>

### <span class="status-badge status-good">GREEN</span> What Is Working Well &amp; Verified

- **Clean Independent Branding:** Rebranded cleanly to **Friends of Floating Heritage (FFHSIG)** with transparent custom emblem &amp; dynamic modern waterways theme; historical sources properly cited without any confusion with the official HBA site.
- **Zero-Loss HTML Table Rescue:** Rescued **53** prose blocks, photographer credits, and image captions that lived inside legacy Joomla `<td>` layout cells (including *Bolinder Engine* M/B/E/G history, *Cool Metal* overview, *Norfolk &amp; Suffolk Broads*, and gallery credits).
- **Clean Photo Search (1,849 photos):** Legacy Joomla `buttons/` UI graphics stripped from Photo Search; compact JSON payload (`766 KB`, down ~45% for fast mobile loading).
- **Royal Canal 2013 Reclassified:** Moved **8** misfiled Royal Canal 2013 photo diaries out of *Resources* into *Event Photo Galleries*.
- **Declarative 76M Blueprint Active:** `76M`&rsquo;s recovered `~barge76m` website (`97` photos, 9 albums) runs from `content/companion_sites/76m/companion.json` — ready to clone in 60 seconds for *Hibernia*, `61M` (`murrough.org`), and future photo dumps.

#### Phase 4 Section Image Parity Summary
<div class="register-table-wrap" style="max-height:none;">
<table class="register-table">
  <thead><tr><th>Section</th><th>Pages</th><th>Embedded Figures</th><th>Missing in Wayback</th><th>QA Status</th></tr></thead>
  <tbody><tr><td><strong><a href="{filename}/archive/memories/index.md">Crew Memories &amp; Oral Histories</a></strong></td><td>29</td><td>90</td><td>0</td><td><span class="status-badge status-good">100% Parity</span></td></tr>
<tr><td><strong><a href="{filename}/archive/photos/index.md">Event Photo Galleries</a></strong></td><td>80</td><td>2,340</td><td>0</td><td><span class="status-badge status-good">100% Parity</span></td></tr>
<tr><td><strong><a href="{filename}/archive/publications/index.md">Publications &amp; References</a></strong></td><td>25</td><td>49</td><td>2</td><td><span class="status-badge status-good">100% Parity</span></td></tr>
<tr><td><strong><a href="{filename}/archive/resources/index.md">Technical &amp; Waterways Resources</a></strong></td><td>6</td><td>17</td><td>0</td><td><span class="status-badge status-good">100% Parity</span></td></tr>
<tr><td><strong><a href="{filename}/archive/news/index.md">Historical News &amp; Rally Reports (2001–2017)</a></strong></td><td>233</td><td>365</td><td>9</td><td><span class="status-badge status-good">100% Parity</span></td></tr></tbody>
</table>
</div>
<p style="margin-top:10px;font-size:0.86rem;">Download full 393-row spreadsheet: <a href="{static}/data/phase4_qa_audit.csv"><code>phase4_qa_audit.csv</code></a></p>

---

### <span class="status-badge status-warn">AMBER</span> What Needs Editorial Attention &amp; Highest-Value Improvements

#### 1. Vessels Still Missing a Real Archival Photograph (5)
*Prime targets for your upcoming third-party photo dump (To-Do #2):*
<div class="register-table-wrap" style="max-height:360px;">
<table class="register-table">
  <thead><tr><th>Vessel</th><th>Category</th><th>Narrative Length</th></tr></thead>
  <tbody><tr><td><a href="{filename}/archive/vessels/grand-canal-boats/69m-mason-s-boat/index.md"><strong>69M</strong> — 69M - Mason&#x27;s Boat - GCC Canal Boat - Dublin 1936</a></td><td><span class="cat-tag">Grand Canal Boats</span></td><td>277 words</td></tr><tr><td><a href="{filename}/archive/vessels/grand-canal-boats/77m/index.md"><strong>77M</strong> — 77M - GCC Canal Boat - Dublin 1937</a></td><td><span class="cat-tag">Grand Canal Boats</span></td><td>359 words</td></tr><tr><td><a href="{filename}/archive/vessels/steam-boats/phoenix/index.md"><strong>Phoenix</strong> — Phoenix - Steam Yacht - Waterford 1872</a></td><td><span class="cat-tag">Steam Boats</span></td><td>820 words</td></tr><tr><td><a href="{filename}/archive/vessels/other-vessels/lough-neagh-sand-barges-various/index.md"><strong>Lough Neagh</strong> — Lough Neagh - Sand Barges - Various</a></td><td><span class="cat-tag">Other Vessels</span></td><td>593 words</td></tr><tr><td><a href="{filename}/archive/vessels/modern-barges-and-boats/coill-an-eo-maintenance-barge-dublin-1969/index.md"><strong>Coill an Eo</strong> — Coill an Eo - Maintenance Barge - Dublin 1969</a></td><td><span class="cat-tag">Modern Barges and Boats</span></td><td>545 words</td></tr></tbody>
</table>
</div>

#### 2. Thin Vessel Profiles (&lt; 80 Words — 1 Vessels)
*Prime targets to flesh out by mining Cool Metal – Clear Water, Fine Lines, and your handbooks:*
<div class="register-table-wrap" style="max-height:360px;">
<table class="register-table">
  <thead><tr><th>Vessel</th><th>Category</th><th>Words</th><th>Photos</th></tr></thead>
  <tbody><tr><td><a href="{filename}/archive/vessels/steam-boats/guinness-liffey-barge-on-the-suir-name-unknown-1920s/index.md"><strong>Guinness Liffey Barge</strong> — Guinness Liffey Barge - on the Suir - Name Unknown - 1920s</a></td><td><span class="cat-tag">Steam Boats</span></td><td>0 words</td><td>1 photos</td></tr></tbody>
</table>
</div>

#### 3. Vessels Missing 3+ Technical Specifications (19 Vessels, showing first 30)
<div class="register-table-wrap" style="max-height:360px;">
<table class="register-table">
  <thead><tr><th>Vessel</th><th>Category</th><th>Missing Fields</th></tr></thead>
  <tbody><tr><td><a href="{filename}/archive/vessels/grand-canal-boats/41m/index.md"><strong>41M</strong> — 41M - GCC Canal Boat - Dublin 1927</a></td><td><span class="cat-tag">Grand Canal Boats</span></td><td>built_by, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/grand-canal-boats/57m-maid-of-allen/index.md"><strong>57M</strong> — 57M - Maid of Allen - GCC Canal Boat - Dublin 1928</a></td><td><span class="cat-tag">Grand Canal Boats</span></td><td>built_by, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/grand-canal-boats/69m-mason-s-boat/index.md"><strong>69M</strong> — 69M - Mason&#x27;s Boat - GCC Canal Boat - Dublin 1936</a></td><td><span class="cat-tag">Grand Canal Boats</span></td><td>length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/bye-trader-boats/103b-snipe/index.md"><strong>103B</strong> — 103B - Snipe - Bye Trader - Dublin 1928</a></td><td><span class="cat-tag">Bye-Trader Boats</span></td><td>built_by, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/bye-trader-boats/fox/index.md"><strong>Fox</strong> — Fox - Bye Trader - Dublin 1937</a></td><td><span class="cat-tag">Bye-Trader Boats</span></td><td>length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/royal-canal-floats/float-no-15-and-16/index.md"><strong>Float No. 15 and 16</strong> — Float No. 15 and 16 - Royal Canal - late 1800s (remains)</a></td><td><span class="cat-tag">Royal Canal Floats</span></td><td>built_by, year_built, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/steam-boats/guinness-liffey-barge-on-the-suir-name-unknown-1920s/index.md"><strong>Guinness Liffey Barge</strong> — Guinness Liffey Barge - on the Suir - Name Unknown - 1920s</a></td><td><span class="cat-tag">Steam Boats</span></td><td>built_by, year_built, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/steam-boats/jarra/index.md"><strong>Jarra</strong> — Jarra - Steamer - Chepstow 1895</a></td><td><span class="cat-tag">Steam Boats</span></td><td>built_by, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/wooden-barges-and-boats/g-boats-carlow-dublin-shannon-harbour-1939-1945/index.md"><strong>G-Boats</strong> — G-Boats - Carlow, Dublin, Shannon Harbour 1939 - 1945</a></td><td><span class="cat-tag">Wooden Barges and Boats</span></td><td>built_by, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/wooden-barges-and-boats/paloma-falmouth-quay-punt-cornwall-c1895/index.md"><strong>Paloma</strong> — Paloma - Falmouth Quay Punt - Cornwall c1895</a></td><td><span class="cat-tag">Wooden Barges and Boats</span></td><td>built_by, year_built, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/horse-boats/112b-terrapin/index.md"><strong>112B</strong> — 112B - Terrapin - Horse Boat 21 - Portadown 1873</a></td><td><span class="cat-tag">Horse Boats</span></td><td>built_by, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/horse-boats/enterprize-lagan-lighter-portadown-c1890/index.md"><strong>Enterprize</strong> — Enterprize - Lagan Lighter - Portadown c1890</a></td><td><span class="cat-tag">Horse Boats</span></td><td>built_by, year_built, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/dutch-barges/bona-spes-sailing-tjalk-1908/index.md"><strong>Bona Spes sailing tjalk 1908</strong> — Bona Spes sailing tjalk 1908</a></td><td><span class="cat-tag">Dutch Motor and Sailing Barges</span></td><td>built_by, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/dutch-barges/nieuwe-zorgen-skutsje-tjalk-netherlands-1904/index.md"><strong>Nieuwe Zorgen</strong> — Nieuwe Zorgen - Skutsje Tjalk - Netherlands - 1904</a></td><td><span class="cat-tag">Dutch Motor and Sailing Barges</span></td><td>built_by, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/other-vessels/burscough-ii-black-prince-leeds-liverpool-barge-northwich-1933/index.md"><strong>Burscough II (Black Prince)</strong> — Burscough II (Black Prince) - Leeds &amp; Liverpool Barge - Northwich - 1933</a></td><td><span class="cat-tag">Other Vessels</span></td><td>built_by, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/other-vessels/esb-1-esb-2-maintenance-barges-germany-1924/index.md"><strong>ESB 1 &amp; ESB 2</strong> — ESB 1 &amp; ESB 2 - Maintenance Barges - Germany 1924</a></td><td><span class="cat-tag">Other Vessels</span></td><td>built_by, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/other-vessels/j-d-mcfaul-parcastle-duker-northwich-1952/index.md"><strong>J D McFaul (Parcastle)</strong> — J D McFaul (Parcastle) - Duker - Northwich - 1952</a></td><td><span class="cat-tag">Other Vessels</span></td><td>built_by, length, beam</td></tr><tr><td><a href="{filename}/archive/vessels/other-vessels/shannon-princess-i-cruise-boat-netherlands-1923/index.md"><strong>Shannon Princess I</strong> — Shannon Princess I - Cruise Boat - Netherlands 1923</a></td><td><span class="cat-tag">Other Vessels</span></td><td>built_by, length, beam, engine</td></tr><tr><td><a href="{filename}/archive/vessels/other-vessels/st-ciaran-st-brendan-passenger-boats-colchester-1936/index.md"><strong>St Ciaran &amp; St Brendan- Passenger Boats</strong> — St Ciaran &amp; St Brendan- Passenger Boats - Colchester 1936 &amp;</a></td><td><span class="cat-tag">Other Vessels</span></td><td>built_by, length, beam</td></tr></tbody>
</table>
</div>

#### 4. Phase 4 Articles with Images Never Captured by Wayback (7 Articles)
*These images were never archived by the Internet Archive; they display a clean italic provenance notice instead of broken icons:*
<div class="register-table-wrap" style="max-height:320px;">
<table class="register-table">
  <thead><tr><th>Section</th><th>Article</th><th>Unarchived Images</th></tr></thead>
  <tbody><tr><td><span class="cat-tag">Publications &amp; References</span></td><td><a href="{filename}/archive/publications/guidelines-images-of-young-people-arts-council-publication-2009/index.md">Guidelines - Images of Young People - Arts Council Publication 2009</a></td><td>2 image(s)</td></tr><tr><td><span class="cat-tag">Historical News &amp; Rally Reports (2001–2017)</span></td><td><a href="{filename}/archive/news/roger-lorenz-rip/index.md">Roger Lorenz RIP</a></td><td>1 image(s)</td></tr><tr><td><span class="cat-tag">Historical News &amp; Rally Reports (2001–2017)</span></td><td><a href="{filename}/archive/news/grand-canal-closure/index.md">Grand Canal closure</a></td><td>1 image(s)</td></tr><tr><td><span class="cat-tag">Historical News &amp; Rally Reports (2001–2017)</span></td><td><a href="{filename}/archive/news/grand-crew-kilbeggan-challenge-timetable-aug-2009/index.md">Grand Crew &amp; Kilbeggan Challenge - Timetable - Aug 2009</a></td><td>4 image(s)</td></tr><tr><td><span class="cat-tag">Historical News &amp; Rally Reports (2001–2017)</span></td><td><a href="{filename}/archive/news/heritage-day-in-gcd/index.md">Heritage Day in GCD</a></td><td>1 image(s)</td></tr><tr><td><span class="cat-tag">Historical News &amp; Rally Reports (2001–2017)</span></td><td><a href="{filename}/archive/news/andy-maloney-r-i-p/index.md">Andy Maloney R.I.P.</a></td><td>1 image(s)</td></tr><tr><td><span class="cat-tag">Historical News &amp; Rally Reports (2001–2017)</span></td><td><a href="{filename}/archive/news/hba-on-the-barrow-2025/index.md">HBA on The Barrow 2025</a></td><td>1 image(s)</td></tr></tbody>
</table>
</div>
