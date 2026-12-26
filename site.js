(function () {
  var btn = document.querySelector('.menu-btn');
  var nav = document.querySelector('nav');
  if (nav) nav.id = 'site-links';
  if (!btn || !nav) return;
  btn.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
})();

// "Expand all abstracts" button on the Publications page
(function () {
  var btn = document.getElementById('expand-all');
  if (!btn) return;
  btn.addEventListener('click', function () {
    var open = btn.getAttribute('aria-pressed') !== 'true';
    document.querySelectorAll('details.abstract').forEach(function (d) { d.open = open; });
    btn.setAttribute('aria-pressed', open ? 'true' : 'false');
    btn.textContent = open ? 'Collapse all abstracts' : 'Expand all abstracts';
  });
})();

/* Google Scholar citation chart: reads data/citations.json (refreshed by a scheduled GitHub Action) */
(function () {
  var box = document.getElementById('cit-chart');
  if (!box) return;
  var stats = document.getElementById('cit-stats');
  var upd = document.getElementById('cit-updated');
  function fail(msg) { box.removeAttribute('role'); box.textContent = msg; }
  fetch('data/citations.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(function (d) {
    var years = Object.keys(d.per_year || {}).sort();
    if (!years.length) { fail('Citation data will appear after the first update.'); return; }
    stats.innerHTML = ['Citations:' + d.total, 'h-index:' + d.h_index, 'i10-index:' + d.i10_index].map(function (s) {
      var p = s.split(':'); return '<div class="cit-stat"><strong>' + p[1] + '</strong><span>' + p[0] + '</span></div>';
    }).join('');
    var vals = years.map(function (y) { return d.per_year[y]; });
    var max = Math.max.apply(null, vals);
    var W = 640, H = 220, pl = 36, pb = 28, pt = 18, n = years.length, bw = (W - pl) / n;
    var svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg" focusable="false" aria-hidden="true">';
    svg += '<line x1="' + pl + '" y1="' + (H - pb) + '" x2="' + W + '" y2="' + (H - pb) + '" stroke="#9aa3c7"/>';
    years.forEach(function (y, i) {
      var v = d.per_year[y], h = max ? (v / max) * (H - pb - pt) : 0;
      var x = pl + i * bw + bw * 0.18, w = bw * 0.64, yy = H - pb - h;
      svg += '<rect x="' + x + '" y="' + yy + '" width="' + w + '" height="' + h + '" rx="2" fill="#354ca1"/>';
      svg += '<text x="' + (x + w / 2) + '" y="' + (yy - 4) + '" text-anchor="middle" font-size="12" fill="#1f2a5c">' + v + '</text>';
      svg += '<text x="' + (x + w / 2) + '" y="' + (H - 9) + '" text-anchor="middle" font-size="12" fill="#4a5075">' + y + '</text>';
    });
    box.innerHTML = svg + '</svg>';
    box.setAttribute('aria-label', 'Citations per year: ' + years.map(function (y) { return y + ': ' + d.per_year[y]; }).join(', '));
    if (d.updated && upd) upd.textContent = ' (updated ' + d.updated + ')';
  }).catch(function () { fail('Citation data is temporarily unavailable.'); });
})();
