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
    svg += '<line x1="' + pl + '" y1="' + (H - pb) + '" x2="' + W + '" y2="' + (H - pb) + '" class="cit-axis"/>';
    years.forEach(function (y, i) {
      var v = d.per_year[y], h = max ? (v / max) * (H - pb - pt) : 0;
      var x = pl + i * bw + bw * 0.18, w = bw * 0.64, yy = H - pb - h;
      svg += '<rect x="' + x + '" y="' + yy + '" width="' + w + '" height="' + h + '" rx="2" class="cit-bar"/>';
      svg += '<text x="' + (x + w / 2) + '" y="' + (yy - 4) + '" text-anchor="middle" font-size="12" class="cit-val">' + v + '</text>';
      svg += '<text x="' + (x + w / 2) + '" y="' + (H - 9) + '" text-anchor="middle" font-size="12" class="cit-yr">' + y + '</text>';
    });
    box.innerHTML = svg + '</svg>';
    box.setAttribute('aria-label', 'Citations per year: ' + years.map(function (y) { return y + ': ' + d.per_year[y]; }).join(', '));
    if (d.updated && upd) upd.textContent = ' (updated ' + d.updated + ')';
  }).catch(function () { fail('Citation data is temporarily unavailable.'); });
})();

/* Publication filters: search, year, type and project */
(function () {
  var q = document.getElementById('f-q');
  if (!q) return;
  var year = document.getElementById('f-year'), type = document.getElementById('f-type'), proj = document.getElementById('f-proj');
  var count = document.getElementById('f-count'), reset = document.getElementById('f-reset');
  var items = Array.prototype.slice.call(document.querySelectorAll('ol.pubs > li'));
  var text = items.map(function (li) { return li.textContent.toLowerCase(); });
  function apply() {
    var terms = q.value.toLowerCase().split(/\s+/).filter(Boolean), shown = 0;
    items.forEach(function (li, i) {
      var ok = (!year.value || li.dataset.year === year.value) && (!type.value || li.dataset.type === type.value) &&
        (!proj.value || li.dataset.project === proj.value) && terms.every(function (t) { return text[i].indexOf(t) !== -1; });
      li.hidden = !ok; if (ok) shown++;
    });
    document.querySelectorAll('ol.pubs').forEach(function (ol) {
      var any = ol.querySelector('li:not([hidden])'), h = ol.previousElementSibling;
      ol.hidden = !any; if (h && h.tagName === 'H2') h.hidden = !any;
    });
    count.textContent = (shown === items.length) ? items.length + ' publications' : 'Showing ' + shown + ' of ' + items.length + ' publications';
  }
  [q, year, type, proj].forEach(function (el) { el.addEventListener('input', apply); el.addEventListener('change', apply); });
  reset.addEventListener('click', function () { q.value = ''; year.value = type.value = proj.value = ''; apply(); q.focus(); });
  apply();
})();

/* Light / dark theme toggle (the choice is remembered in this browser only) */
(function () {
  var root = document.documentElement;
  var btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'theme-toggle';
  var moon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  var sun = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  function isDark() {
    var t = root.getAttribute('data-theme');
    return t ? t === 'dark' : window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  }
  function paint() {
    var d = isDark();
    btn.innerHTML = d ? sun : moon;
    btn.setAttribute('aria-label', d ? 'Switch to light mode' : 'Switch to dark mode');
    btn.title = d ? 'Light mode' : 'Dark mode';
  }
  btn.addEventListener('click', function () {
    var next = isDark() ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) {}
    paint();
  });
  paint();
  document.body.appendChild(btn);
})();

/* Visitor counter (GoatCounter: no cookies, no personal data).
   Leave GC_CODE empty and nothing is loaded or shown. After you sign up at goatcounter.com,
   put your site code here, for example 'onimee58'. */
(function () {
  var GC_CODE = 'onimee58';
  if (!GC_CODE) return;
  var host = 'https://' + GC_CODE + '.goatcounter.com';
  var s = document.createElement('script');
  s.async = true; s.src = 'https://gc.zgo.at/count.js';
  s.setAttribute('data-goatcounter', host + '/count');
  document.head.appendChild(s);

  var foot = document.querySelector('footer');
  if (!foot) return;
  var tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  var parts = tz.split('/'), place = '';
  if (parts.length > 1) {
    place = parts[parts.length - 1];
    if (parts.length > 2 && parts[1] === 'North_Dakota') place = 'North Dakota';
    place = place.replace(/_/g, ' ');
  }
  var d = document.createElement('details');
  d.className = 'visits';
  d.innerHTML = '<summary><span>Visitors: <strong id="v-count">...</strong></span>' + (place ? '<span>Your area: ' + place + '</span>' : '') + '</summary>' +
    '<div class="v-more"><p>Unique visitors so far: <strong id="v-count2">...</strong></p>' +
    (tz ? '<p>Your time zone: ' + tz + ' (read in your browser, not sent anywhere).</p>' : '') +
    '<p><a href="' + host + '" target="_blank" rel="noopener noreferrer">See visitor countries and trends (opens in a new tab)</a></p>' +
    '<p>Counted with GoatCounter. No cookies and no personal data are stored.</p></div>';
  foot.insertBefore(d, foot.firstChild);
  fetch(host + '/counter/TOTAL.json?t=' + Math.floor(Date.now() / 1800000), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (j) {
    document.getElementById('v-count').textContent = j.count;
    document.getElementById('v-count2').textContent = j.count;
  }).catch(function () {
    document.getElementById('v-count').textContent = '-';
    document.getElementById('v-count2').textContent = 'unavailable right now';
  });
})();
