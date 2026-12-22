// Color chips and the on-page filter. The pages read fine without this file.
(function () {
  document.querySelectorAll('.chip[data-c]').forEach(function (el) {
    var c = el.getAttribute('data-c');
    if (/^#[0-9a-f]{6}$/i.test(c)) el.style.background = c;
  });
  var q = document.getElementById('q'), count = document.getElementById('count');
  if (!q) return;
  var items = [].slice.call(document.querySelectorAll('[data-q]'));
  q.addEventListener('input', function () {
    var terms = q.value.toLowerCase().split(/\s+/).filter(Boolean), shown = 0;
    items.forEach(function (el) {
      var t = el.getAttribute('data-q'), ok = terms.every(function (w) { return t.indexOf(w) >= 0; });
      el.hidden = !ok; if (ok) shown++;
    });
    count.textContent = terms.length ? shown + ' of ' + items.length + ' shown' : '';
  });
})();
