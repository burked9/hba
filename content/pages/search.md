Title: Full-Text &amp; Photograph Archive Search
Date: 2026-12-11
Slug: search
Template: page
Summary: Search instantaneously across 528 archived vessels, memories, news reports, publications, and PDFs — plus 1,849 captioned photographs from Irish inland waterways.

<p class="lead-text">Search across the full historical text of <strong>528 vessels, memories, rally reports, publications, documents &amp; early editions</strong>, or switch to the <strong>Photographs</strong> tab to search <strong>1,849 clean captioned photographs</strong> by vessel, harbour, waterway, photographer, or year.</p>

<div class="search-tabs" role="tablist" aria-label="Search mode">
  <button type="button" class="search-tab is-active" id="tabArticles" data-tab="articles" role="tab" aria-selected="true">Vessels &amp; Articles <span class="tab-count" id="tabArticlesCount">528</span></button>
  <button type="button" class="search-tab" id="tabPhotos" data-tab="photos" role="tab" aria-selected="false">Photographs <span class="tab-count" id="tabPhotosCount">1,849</span></button>
</div>

<div class="search-box-wrap">
  <div class="filter-bar" style="margin-bottom: 0;">
    <input type="search" id="archiveSearchInput" class="search-input" placeholder="Search vessels, harbours, skippers, engines, rallies (e.g. Belleek, Bolinder, 72M, Killaloe, Barrow)..." autocomplete="off" />
    <select id="archiveSearchCategory" class="category-select" aria-label="Filter search by category">
      <option value="">All Categories</option>
      <option value="__vessels__">All Vessels &amp; Boatyards (105)</option>
      <option value="Grand Canal Boats">Grand Canal Boats (41)</option>
      <option value="Bye-Trader Boats">Bye-Trader Boats (9)</option>
      <option value="Royal Canal Floats">Royal Canal Floats (4)</option>
      <option value="Steam Boats">Steam Boats (10)</option>
      <option value="Horse Boats">Horse Boats (10)</option>
      <option value="Wooden Barges and Boats">Wooden Barges &amp; Boats (6)</option>
      <option value="Dutch Motor and Sailing Barges">Dutch Barges (3)</option>
      <option value="Other Vessels">Other Vessels (9)</option>
      <option value="Boatyards, Boatbuilders and Engines">Boatyards &amp; Engines (7)</option>
      <option value="Boat Photos">Boat Photos (5)</option>
      <option value="Event Photo Galleries">Event Photo Galleries (80)</option>
      <option value="Crew Memories & Oral Histories">Crew Memories &amp; Oral Histories (29)</option>
      <option value="Publications & References">Publications &amp; References (25)</option>
      <option value="Technical & Waterways Resources">Technical Resources (6)</option>
      <option value="Historical News & Rally Reports (2001–2017)">Historical News (233)</option>
      <option value="Archival Documents">Archival Documents &amp; PDFs (18)</option>
      <option value="2004–2007 Static Edition">2004–2007 Static Edition (32)</option>
    </select>
    <span id="searchStatusCount" class="filter-count">Loading index...</span>
  </div>
  <div class="quick-chips">
    <span>Try searching:</span>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Belleek')">Belleek</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Bolinder')">Bolinder</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Ringsend')">Ringsend</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Barrow')">Barrow</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Killaloe')">Killaloe</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Guinness')">Guinness</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('72M')">72M</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('76M')">76M</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Lorna Baker')">Lorna Baker</button>
  </div>
</div>

<div id="searchResults" class="search-results-list" aria-live="polite"></div>

<script src="{static}/js/archive-search.js" defer></script>
