/* Reusable Album Filter for Full-Width Preserved External Vessel Galleries */
(function () {
  var bar = document.getElementById('albumFilterBar');
  var grid = document.getElementById('companionPhotoGrid');
  var countEl = document.getElementById('albumFilterCount');
  if (!bar || !grid) return;

  var buttons = bar.querySelectorAll('.album-pill');
  var figs = grid.querySelectorAll('figure.archive-figure');

  function applyFilter(album) {
    var shown = 0;
    figs.forEach(function (fig) {
      var ok = album === 'all' || fig.dataset.album === album;
      fig.style.display = ok ? '' : 'none';
      if (ok) shown++;
    });
    if (countEl) {
      countEl.textContent = 'Showing ' + shown + ' of ' + figs.length + ' photographs';
    }
    buttons.forEach(function (btn) {
      btn.classList.toggle('is-active', btn.dataset.album === album);
    });
  }

  buttons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      applyFilter(btn.dataset.album);
    });
  });

  // Support optional ?album=7-belleek deep links
  var params = new URLSearchParams(window.location.search);
  var initAlbum = params.get('album');
  if (initAlbum) {
    var matchBtn = bar.querySelector('[data-album="' + initAlbum + '"]');
    if (matchBtn) applyFilter(initAlbum);
  }
})();
