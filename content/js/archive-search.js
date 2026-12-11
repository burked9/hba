/* HBA Archive Full-Text & 1,896+ Photograph Client-Side Search */
(function () {
  var ARTICLES = [];
  var PHOTOS = null;
  var PHOTOS_LOADING = false;
  var ACTIVE_TAB = 'articles';

  var inputEl = document.getElementById('archiveSearchInput');
  var catEl = document.getElementById('archiveSearchCategory');
  var countEl = document.getElementById('searchStatusCount');
  var resultsEl = document.getElementById('searchResults');
  var tabArtBtn = document.getElementById('tabArticles');
  var tabPhotoBtn = document.getElementById('tabPhotos');
  var tabArtCount = document.getElementById('tabArticlesCount');
  var tabPhotoCount = document.getElementById('tabPhotosCount');
  if (!inputEl || !catEl || !countEl || !resultsEl) return;

  var VESSEL_CATS = {
    'Grand Canal Boats': 1,
    'Bye-Trader Boats': 1,
    'Royal Canal Floats': 1,
    'Steam Boats': 1,
    'Horse Boats': 1,
    'Wooden Barges and Boats': 1,
    'Dutch Motor and Sailing Barges': 1,
    'Other Vessels': 1,
    'Modern Barges and Boats': 1,
    'Boatyards, Boatbuilders and Engines': 1,
    'Boat Photos': 1
  };

  function escapeHtml(s) {
    return (s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function highlight(text, terms) {
    var escaped = escapeHtml(text);
    terms.forEach(function (t) {
      if (t.length < 2) return;
      var re = new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      escaped = escaped.replace(re, '<mark>$1</mark>');
    });
    return escaped;
  }

  function buildSnippet(item, terms) {
    var base = item.snippet || '';
    if (!terms.length) return escapeHtml(base);
    var hay = item.text || '';
    var idx = -1;
    for (var i = 0; i < terms.length; i++) {
      var pos = hay.indexOf(terms[i]);
      if (pos !== -1) {
        idx = pos;
        break;
      }
    }
    var excerpt = base;
    if (idx !== -1) {
      var start = Math.max(0, idx - 75);
      var end = Math.min(hay.length, idx + 195);
      excerpt = (start > 0 ? '…' : '') + hay.slice(start, end).trim() + (end < hay.length ? '…' : '');
    }
    return highlight(excerpt, terms);
  }

  function renderArticles(terms) {
    var cat = catEl.value;
    var matches = [];
    for (var i = 0; i < ARTICLES.length; i++) {
      var item = ARTICLES[i];
      var isStatic = item.category === '2004–2007 Static Edition';
      if (cat === '__vessels__' && !VESSEL_CATS[item.category]) continue;
      if (cat && cat !== '__vessels__' && item.category !== cat) continue;

      if (!terms.length) {
        if (!cat && isStatic) continue;
        matches.push({ item: item, score: VESSEL_CATS[item.category] ? 20 : 10 });
        continue;
      }

      var ok = true;
      var score = VESSEL_CATS[item.category] ? 15 : (isStatic ? 2 : 10);
      var titleL = (item.title || '').toLowerCase();
      var regL = (item.reg || '').toLowerCase();
      for (var j = 0; j < terms.length; j++) {
        var t = terms[j];
        if ((item.text || '').indexOf(t) === -1) {
          ok = false;
          break;
        }
        if (regL === t) score += 50;
        else if (titleL.indexOf(t) !== -1) score += 25;
        else score += 5;
      }
      if (ok) matches.push({ item: item, score: score });
    }

    matches.sort(function (a, b) {
      return b.score - a.score;
    });

    if (tabArtCount) tabArtCount.textContent = terms.length || cat ? String(matches.length) : String(ARTICLES.length);

    if (!terms.length && !cat) {
      countEl.textContent = ARTICLES.length + ' records indexed (showing top 30)';
    } else {
      countEl.textContent = matches.length + (matches.length === 1 ? ' match' : ' matches');
    }

    if (!matches.length) {
      resultsEl.className = 'search-results-list';
      resultsEl.innerHTML =
        '<div class="archival-notice">No archived vessels or articles matched <strong>' +
        escapeHtml(inputEl.value) +
        '</strong>. Try switching to the <strong>Photographs</strong> tab or using a shorter term.</div>';
      return;
    }

    var cap = terms.length || cat ? 90 : 30;
    var html = [];
    for (var k = 0; k < Math.min(matches.length, cap); k++) {
      var it = matches[k].item;
      var href = '..' + it.url;
      var thumb = '..' + (it.thumb || '/images/thumbs/b-barge-line-up-2003.jpg');
      var metaBits = [];
      if (it.year) metaBits.push(it.year);
      if (it.builder) metaBits.push(it.builder);
      if (it.engine) metaBits.push(it.engine);

      html.push(
        '<a class="search-result-card" href="' + escapeHtml(href) + '">' +
          '<img src="' + escapeHtml(thumb) + '" alt="' + escapeHtml(it.title) + '" loading="lazy" />' +
          '<div>' +
            '<div class="search-result-meta">' +
              '<span class="cat-tag">' + escapeHtml(it.category) + '</span>' +
              (metaBits.length ? '<span style="font-size:0.8rem;color:#64748b;">' + escapeHtml(metaBits.join(' · ')) + '</span>' : '') +
            '</div>' +
            '<h3 class="search-result-title">' + escapeHtml(it.title) + '</h3>' +
            '<p class="search-result-snippet">' + buildSnippet(it, terms) + '</p>' +
          '</div>' +
        '</a>'
      );
    }
    resultsEl.className = 'search-results-list';
    resultsEl.innerHTML = html.join('');
  }

  function renderPhotos(terms) {
    if (!PHOTOS) {
      countEl.textContent = 'Loading 1,896 photographs...';
      ensurePhotosLoaded();
      return;
    }
    var matches = [];
    for (var i = 0; i < PHOTOS.length; i++) {
      var p = PHOTOS[i];
      var ok = true;
      for (var j = 0; j < terms.length; j++) {
        if ((p.search || '').indexOf(terms[j]) === -1) {
          ok = false;
          break;
        }
      }
      if (ok) matches.push(p);
    }

    if (tabPhotoCount) tabPhotoCount.textContent = terms.length ? String(matches.length) : String(PHOTOS.length);
    countEl.textContent = terms.length
      ? matches.length + (matches.length === 1 ? ' matching photograph' : ' matching photographs')
      : PHOTOS.length + ' captioned photographs (showing first 48)';

    if (!matches.length) {
      resultsEl.className = 'search-results-list';
      resultsEl.innerHTML =
        '<div class="archival-notice">No captioned photographs matched <strong>' +
        escapeHtml(inputEl.value) +
        '</strong>. Try a harbour name (e.g. <code>Belleek</code>, <code>Sallins</code>, <code>Killaloe</code>) or hull number (e.g. <code>76M</code>, <code>72M</code>, <code>4B</code>).</div>';
      return;
    }

    var cap = terms.length ? 96 : 48;
    var figs = [];
    for (var k = 0; k < Math.min(matches.length, cap); k++) {
      var ph = matches[k];
      var fullHref = '..' + ph.full;
      var thumbHref = '..' + ph.thumb;
      var srcHref = '..' + ph.source_url;
      var titleAttr = escapeHtml((ph.caption || '') + ' — ' + (ph.source_title || ''));
      figs.push(
        '<figure class="archive-figure">' +
          '<a href="' + escapeHtml(fullHref) + '" data-lightbox="search-photos" data-title="' + titleAttr + '">' +
            '<img src="' + escapeHtml(thumbHref) + '" alt="' + escapeHtml(ph.caption) + '" loading="lazy" />' +
          '</a>' +
          '<figcaption>' +
            '<div>' + highlight(ph.caption, terms) + '</div>' +
            '<div style="margin-top:4px;font-size:0.76rem;">' +
              '<a href="' + escapeHtml(srcHref) + '">' + escapeHtml(ph.source_title) + ' &rarr;</a>' +
            '</div>' +
          '</figcaption>' +
        '</figure>'
      );
    }
    resultsEl.className = 'photo-gallery-grid is-wide-grid';
    resultsEl.innerHTML = figs.join('');
  }

  function ensurePhotosLoaded() {
    if (PHOTOS || PHOTOS_LOADING) return;
    PHOTOS_LOADING = true;
    fetch('../data/photos_index.json')
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (data) {
        PHOTOS = data;
        PHOTOS_LOADING = false;
        if (tabPhotoCount) tabPhotoCount.textContent = String(PHOTOS.length);
        render();
      })
      .catch(function () {
        PHOTOS_LOADING = false;
        countEl.textContent = 'Photo index unavailable';
      });
  }

  function setTab(tab) {
    ACTIVE_TAB = tab === 'photos' ? 'photos' : 'articles';
    if (tabArtBtn) {
      tabArtBtn.classList.toggle('is-active', ACTIVE_TAB === 'articles');
      tabArtBtn.setAttribute('aria-selected', ACTIVE_TAB === 'articles' ? 'true' : 'false');
    }
    if (tabPhotoBtn) {
      tabPhotoBtn.classList.toggle('is-active', ACTIVE_TAB === 'photos');
      tabPhotoBtn.setAttribute('aria-selected', ACTIVE_TAB === 'photos' ? 'true' : 'false');
    }
    catEl.style.display = ACTIVE_TAB === 'articles' ? '' : 'none';
    if (ACTIVE_TAB === 'photos' && !PHOTOS) ensurePhotosLoaded();
    render();
  }

  function render() {
    var q = inputEl.value.trim().toLowerCase();
    var terms = q ? q.split(/\s+/).filter(Boolean) : [];
    if (ACTIVE_TAB === 'photos') {
      renderPhotos(terms);
    } else {
      renderArticles(terms);
      if (PHOTOS && tabPhotoCount) {
        if (!terms.length) {
          tabPhotoCount.textContent = String(PHOTOS.length);
        } else {
          var pc = 0;
          for (var i = 0; i < PHOTOS.length; i++) {
            var ok = true;
            for (var j = 0; j < terms.length; j++) {
              if ((PHOTOS[i].search || '').indexOf(terms[j]) === -1) { ok = false; break; }
            }
            if (ok) pc++;
          }
          tabPhotoCount.textContent = String(pc);
        }
      }
    }
  }

  window.runQuickSearch = function (term) {
    inputEl.value = term;
    render();
    inputEl.focus();
  };

  if (tabArtBtn) tabArtBtn.addEventListener('click', function () { setTab('articles'); });
  if (tabPhotoBtn) tabPhotoBtn.addEventListener('click', function () { setTab('photos'); });
  inputEl.addEventListener('input', render);
  catEl.addEventListener('change', render);

  fetch('../data/search_index.json')
    .then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    })
    .then(function (data) {
      ARTICLES = data;
      var params = new URLSearchParams(window.location.search);
      var initQ = params.get('q');
      var initTab = params.get('tab');
      if (initQ) inputEl.value = initQ;
      setTab(initTab === 'photos' ? 'photos' : 'articles');
      // Quietly warm photo counts in background
      ensurePhotosLoaded();
    })
    .catch(function () {
      countEl.textContent = 'Index unavailable';
      resultsEl.innerHTML =
        '<div class="archival-notice">Could not load the search index. Please browse the <a href="../archive/vessels/index.html">Vessels Register</a> directly.</div>';
    });
})();
