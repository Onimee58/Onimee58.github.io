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
