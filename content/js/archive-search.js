/* HBA Archive Full-Text Client-Side Search */
(function () {
  var INDEX = [];
  var inputEl = document.getElementById('archiveSearchInput');
  var catEl = document.getElementById('archiveSearchCategory');
  var countEl = document.getElementById('searchStatusCount');
  var resultsEl = document.getElementById('searchResults');
  if (!inputEl || !catEl || !countEl || !resultsEl) return;

  function escapeHtml(s) {
    return (s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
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
    var escaped = escapeHtml(excerpt);
    terms.forEach(function (t) {
      if (t.length < 2) return;
      var re = new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      escaped = escaped.replace(re, '<mark>$1</mark>');
    });
    return escaped;
  }

  function render() {
    var q = inputEl.value.trim().toLowerCase();
    var cat = catEl.value;
    var terms = q ? q.split(/\s+/).filter(Boolean) : [];

    var matches = [];
    for (var i = 0; i < INDEX.length; i++) {
      var item = INDEX[i];
      var isStatic = item.category === '2004–2007 Static Edition';
      if (cat === '__canonical__' && isStatic) continue;
      if (cat && cat !== '__canonical__' && item.category !== cat) continue;

      if (!terms.length) {
        if (!cat && isStatic) continue;
        matches.push({ item: item, score: isStatic ? 1 : 10 });
        continue;
      }

      var ok = true;
      var score = isStatic ? 0 : 10;
      var titleL = (item.title || '').toLowerCase();
      var regL = (item.reg || '').toLowerCase();
      for (var j = 0; j < terms.length; j++) {
        var t = terms[j];
        if ((item.text || '').indexOf(t) === -1) {
          ok = false;
          break;
        }
        if (regL === t) score += 40;
        else if (titleL.indexOf(t) !== -1) score += 20;
        else score += 5;
      }
      if (ok) matches.push({ item: item, score: score });
    }

    matches.sort(function (a, b) {
      return b.score - a.score;
    });

    if (!terms.length && !cat) {
      countEl.textContent = INDEX.length + ' records indexed (showing top 25 canonical)';
    } else {
      countEl.textContent = matches.length + (matches.length === 1 ? ' match' : ' matches');
    }

    if (!matches.length) {
      resultsEl.innerHTML =
        '<div class="archival-notice">No archived vessel records matched <strong>' +
        escapeHtml(inputEl.value) +
        '</strong>. Try a shorter hull number (e.g. <code>61M</code>), surname, waterway, or engine name.</div>';
      return;
    }

    var cap = terms.length || cat ? 80 : 25;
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
    resultsEl.innerHTML = html.join('');
  }

  window.runQuickSearch = function (term) {
    inputEl.value = term;
    render();
    inputEl.focus();
  };

  inputEl.addEventListener('input', render);
  catEl.addEventListener('change', render);

  fetch('../data/search_index.json')
    .then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    })
    .then(function (data) {
      INDEX = data;
      var params = new URLSearchParams(window.location.search);
      var initQ = params.get('q');
      if (initQ) inputEl.value = initQ;
      render();
    })
    .catch(function () {
      countEl.textContent = 'Index unavailable';
      resultsEl.innerHTML =
        '<div class="archival-notice">Could not load the search index. Please browse the <a href="../archive/vessels/index.html">Vessels Register</a> directly.</div>';
    });
})();
