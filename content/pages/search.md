Title: Full-Text Archive Search
Date: 2026-12-09
Slug: search
Template: page
Summary: Search instantaneously across all 137 archived HBA vessel histories, crew recollections, builders, engines, waterways, and early 2004–2007 editions.

<p class="lead-text">Search across the full historical text of all <strong>105 canonical vessels, boatyards &amp; photo collections</strong> plus <strong>32 preserved 2004–2007 editions</strong> — including skippers, crew names, builders, engines, ports, locks, and cargo stories.</p>

<div class="search-box-wrap">
  <div class="filter-bar" style="margin-bottom: 0;">
    <input type="search" id="archiveSearchInput" class="search-input" placeholder="Search vessels, skippers, engines, locations (e.g. Bolinder, Ardnacrusha, Ringsend, 61M)..." autocomplete="off" />
    <select id="archiveSearchCategory" class="category-select" aria-label="Filter search by category">
      <option value="">All Categories (137)</option>
      <option value="__canonical__">Canonical Vessels Only (105)</option>
      <option value="Grand Canal Boats">Grand Canal Boats (41)</option>
      <option value="Bye-Trader Boats">Bye-Trader Boats (9)</option>
      <option value="Royal Canal Floats">Royal Canal Floats (4)</option>
      <option value="Steam Boats">Steam Boats (10)</option>
      <option value="Horse Boats">Horse Boats (10)</option>
      <option value="Wooden Barges and Boats">Wooden Barges and Boats (6)</option>
      <option value="Dutch Motor and Sailing Barges">Dutch Motor and Sailing Barges (3)</option>
      <option value="Other Vessels">Other Vessels (9)</option>
      <option value="Modern Barges and Boats">Modern Barges and Boats (1)</option>
      <option value="Boatyards, Boatbuilders and Engines">Boatyards, Boatbuilders &amp; Engines (7)</option>
      <option value="Boat Photos">Boat Photos (5)</option>
      <option value="2004–2007 Static Edition">2004–2007 Static Edition (32)</option>
    </select>
    <span id="searchStatusCount" class="filter-count">Loading index...</span>
  </div>
  <div class="quick-chips">
    <span>Try searching:</span>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Bolinder')">Bolinder</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Ringsend')">Ringsend</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Vickers')">Vickers</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Ardnacrusha')">Ardnacrusha</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Guinness')">Guinness</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Killaloe')">Killaloe</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Waxer Dunne')">Waxer Dunne</button>
    <button type="button" class="chip-btn" onclick="runQuickSearch('Lough Derg')">Lough Derg</button>
  </div>
</div>

<div id="searchResults" class="search-results-list" aria-live="polite"></div>

<script src="{static}/js/archive-search.js" defer></script>
