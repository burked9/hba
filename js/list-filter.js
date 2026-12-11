/* Reusable Zero-Dependency List/Grid/Table Filter for FFHSIG Archive
 * Usage:
 *   <input data-filter-input="gridId" />
 *   <select data-filter-select="gridId" data-filter-attr="category" />
 *   <span data-filter-count="gridId">Showing N of N</span>
 *   <div id="gridId"><a data-filter-item data-search="..." data-category="...">...</a></div>
 */
(function () {
  function initGroup(targetId) {
    var container = document.getElementById(targetId);
    if (!container) return;
    var input = document.querySelector('[data-filter-input="' + targetId + '"]');
    var select = document.querySelector('[data-filter-select="' + targetId + '"]');
    var countEl = document.querySelector('[data-filter-count="' + targetId + '"]');
    var attrName = select ? (select.getAttribute('data-filter-attr') || 'category') : '';
    var items = container.querySelectorAll('[data-filter-item]');

    function apply() {
      var q = input ? input.value.toLowerCase().trim() : '';
      var sel = select ? select.value : '';
      var shown = 0;
      items.forEach(function (el) {
        var hay = el.dataset.search || '';
        var okText = !q || hay.indexOf(q) > -1;
        var okSel = !sel || el.dataset[attrName] === sel;
        var ok = okText && okSel;
        el.style.display = ok ? '' : 'none';
        if (ok) shown++;
      });
      if (countEl) {
        countEl.textContent = 'Showing ' + shown + ' of ' + items.length;
      }
    }

    if (input) input.addEventListener('input', apply);
    if (select) select.addEventListener('change', apply);
  }

  document.addEventListener('DOMContentLoaded', function () {
    var seen = {};
    document.querySelectorAll('[data-filter-input], [data-filter-select]').forEach(function (el) {
      var id = el.getAttribute('data-filter-input') || el.getAttribute('data-filter-select');
      if (id && !seen[id]) {
        seen[id] = true;
        initGroup(id);
      }
    });
  });
})();
