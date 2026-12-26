/* CURVO CURTAIN ENGINE JS — Navegacao cortina (wheel, teclado, topbar pilula e rail-nav) */
(function () {
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var dots = Array.prototype.slice.call(document.querySelectorAll('.rail-dot'));
  var navBtns = Array.prototype.slice.call(document.querySelectorAll('.topbar-nav [data-goto]'));
  var header = document.getElementById('site-header');
  var rail = document.getElementById('rail-nav');
  var counter = document.getElementById('topbar-chapter');
  var total = slides.length;
  if (!total) return;
  var cur = 0;
  var lockUntil = 0;

  function isDesktop() { return window.innerWidth > 860; }
  function pad(n) { return String(n).padStart(2, '0'); }

  function go(idx) {
    idx = Math.max(0, Math.min(total - 1, idx));
    cur = idx;
    slides.forEach(function (s, i) {
      s.classList.remove('is-past', 'is-active', 'is-future');
      if (i < cur) s.classList.add('is-past');
      else if (i === cur) s.classList.add('is-active');
      else s.classList.add('is-future');
    });
    dots.forEach(function (d, i) { d.classList.toggle('is-active', i === cur); });
    navBtns.forEach(function (b) {
      var target = parseInt(b.getAttribute('data-goto'), 10);
      b.classList.toggle('is-active', target === cur);
    });
    if (counter) counter.textContent = pad(cur + 1) + ' / ' + pad(total);
    var dark = slides[cur] && slides[cur].getAttribute('data-theme') === 'dark';
    if (header) header.classList.toggle('is-dark', dark);
    if (rail) rail.classList.toggle('is-dark', dark);
    if (!isDesktop() && slides[cur]) {
      slides[cur].scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else if (slides[cur]) {
      var inner = slides[cur].querySelector('.slide-inner');
      if (inner) inner.scrollTop = 0;
    }
  }

  document.querySelectorAll('[data-goto]').forEach(function (el) {
    el.addEventListener('click', function () {
      go(parseInt(el.getAttribute('data-goto'), 10) || 0);
    });
  });

  window.addEventListener('wheel', function (e) {
    if (!isDesktop()) return;
    var lb = document.getElementById('lightbox');
    if (lb && lb.classList.contains('is-open')) return;
    var dy = e.deltaY;
    if (Math.abs(dy) < 12) return;
    var active = slides[cur];
    var inner = active ? active.querySelector('.slide-inner') : null;
    if (inner && inner.scrollHeight > inner.clientHeight + 2) {
      if (dy > 0 && inner.scrollTop + inner.clientHeight < inner.scrollHeight - 2) return;
      if (dy < 0 && inner.scrollTop > 2) return;
    }
    e.preventDefault();
    var now = Date.now();
    if (now < lockUntil) return;
    lockUntil = now + 480;
    if (dy > 0) go(cur + 1);
    else go(cur - 1);
  }, { passive: false });

  window.addEventListener('keydown', function (e) {
    var lb = document.getElementById('lightbox');
    if (lb && lb.classList.contains('is-open')) {
      if (e.key === 'Escape') lb.classList.remove('is-open');
      return;
    }
    if (!isDesktop()) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowRight' || e.key === 'PageDown') {
      e.preventDefault(); go(cur + 1);
    } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft' || e.key === 'PageUp') {
      e.preventDefault(); go(cur - 1);
    } else if (e.key === 'Home') {
      e.preventDefault(); go(0);
    } else if (e.key === 'End') {
      e.preventDefault(); go(total - 1);
    }
  });

  go(0);
})();
