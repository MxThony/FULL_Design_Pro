/* ==========================================================================
   CURVO MOCKUPS SHOWCASE JS
   Carrossel em camadas (clique em +-1/+-2, setas, dots, swipe horizontal
   trackpad/Magic Mouse, touch e arraste) + Lightbox oficial (x / < / > / Esc)
   + Toast de copia HEX ([data-copy])
   ========================================================================== */
(function () {
  'use strict';

  var lb = document.getElementById('mock-lightbox');
  var lbImg = document.getElementById('mock-lb-img');
  var lbTitle = document.getElementById('mock-lb-title');
  var lbCounter = document.getElementById('mock-lb-counter');
  var lbClose = document.getElementById('mock-lb-close');
  var lbPrev = document.getElementById('mock-lb-prev');
  var lbNext = document.getElementById('mock-lb-next');

  var activeLbItems = [];
  var activeLbIdx = 0;
  var activeLbSync = null;

  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  function showLb(idx) {
    if (!lb || !lbImg || !activeLbItems.length) return;
    activeLbIdx = (idx + activeLbItems.length) % activeLbItems.length;
    var item = activeLbItems[activeLbIdx];
    lbImg.src = item.src;
    lbImg.alt = item.title || '';
    if (lbTitle) lbTitle.textContent = item.title || '';
    if (lbCounter) lbCounter.textContent = pad2(activeLbIdx + 1) + ' / ' + pad2(activeLbItems.length);
    lb.classList.add('is-open');
    if (typeof activeLbSync === 'function') activeLbSync(activeLbIdx);
  }

  function closeLb() { if (lb) lb.classList.remove('is-open'); }
  function stepLb(delta) { showLb(activeLbIdx + delta); }

  if (lbClose) lbClose.addEventListener('click', function (e) { e.stopPropagation(); closeLb(); });
  if (lbPrev) lbPrev.addEventListener('click', function (e) { e.stopPropagation(); stepLb(-1); });
  if (lbNext) lbNext.addEventListener('click', function (e) { e.stopPropagation(); stepLb(1); });
  if (lb) lb.addEventListener('click', function (e) {
    if (!e.target.closest('.mock-lb-box') && !e.target.closest('.mock-lb-nav') && !e.target.closest('.mock-lb-close')) {
      closeLb();
    }
  });

  window.addEventListener('keydown', function (e) {
    if (!lb || !lb.classList.contains('is-open')) return;
    if (e.key === 'Escape') { e.preventDefault(); closeLb(); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); stepLb(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); stepLb(-1); }
  });

  var instances = [];

  Array.prototype.slice.call(document.querySelectorAll('.mock-carousel-wrap')).forEach(function (wrap) {
    var stage = wrap.querySelector('.mock-stage');
    var cards = Array.prototype.slice.call(wrap.querySelectorAll('.mock-carousel .mock-card'));
    var dots = Array.prototype.slice.call(wrap.querySelectorAll('.mock-dot'));
    var counter = wrap.querySelector('.mock-counter');
    var prevBtn = wrap.querySelector('.mock-nav-btn--prev');
    var nextBtn = wrap.querySelector('.mock-nav-btn--next');
    var slide = wrap.closest('.slide');
    var len = cards.length;
    if (!len) return;

    var curIdx = 0;
    var items = cards.map(function (c, i) {
      var img = c.querySelector('img');
      var t = c.querySelector('.mock-title');
      return {
        src: img ? img.getAttribute('src') : '',
        title: t ? t.textContent.trim() : pad2(i + 1)
      };
    });

    function update() {
      cards.forEach(function (card, i) {
        var diff = (i - curIdx + len) % len;
        if (diff > len / 2) diff -= len;
        if (diff < -2) diff = 3;
        if (diff > 2) diff = 3;
        card.setAttribute('data-pos', String(diff));
        card.setAttribute('aria-hidden', diff === 0 ? 'false' : 'true');
      });
      dots.forEach(function (d, i) { d.classList.toggle('is-active', i === curIdx); });
      if (counter) counter.textContent = pad2(curIdx + 1) + ' / ' + pad2(len);
    }

    function step(delta) {
      curIdx = (curIdx + delta + len) % len;
      update();
    }

    update();
    if (prevBtn) prevBtn.addEventListener('click', function () { step(-1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { step(1); });
    dots.forEach(function (d, i) {
      d.addEventListener('click', function () { curIdx = i; update(); });
    });

    var suppressClick = false;
    cards.forEach(function (card, i) {
      card.addEventListener('click', function (e) {
        if (suppressClick) { e.preventDefault(); e.stopPropagation(); return; }
        var pos = card.getAttribute('data-pos');
        if (pos !== '0') {
          e.preventDefault();
          e.stopPropagation();
          curIdx = i;
          update();
          return;
        }
        if (e.target.closest('.mock-thumb')) {
          activeLbItems = items;
          activeLbSync = function (newIdx) { curIdx = newIdx; update(); };
          showLb(i);
        }
      });
    });

    if (stage) {
      var txStart = 0, tyStart = 0;
      stage.addEventListener('touchstart', function (e) {
        if (!e.touches.length) return;
        txStart = e.touches[0].clientX;
        tyStart = e.touches[0].clientY;
      }, { passive: true });
      stage.addEventListener('touchend', function (e) {
        if (!e.changedTouches.length) return;
        var dx = e.changedTouches[0].clientX - txStart;
        var dy = e.changedTouches[0].clientY - tyStart;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) step(dx < 0 ? 1 : -1);
      }, { passive: true });

      var down = false, px = 0, py = 0, moved = false;
      stage.addEventListener('pointerdown', function (e) {
        if (e.pointerType !== 'mouse' || e.button !== 0) return;
        if (e.target.closest('.mock-nav-btn')) return;
        down = true; moved = false; px = e.clientX; py = e.clientY;
        stage.classList.add('is-dragging');
      });
      window.addEventListener('pointermove', function (e) {
        if (!down) return;
        if (Math.abs(e.clientX - px) > 10 && Math.abs(e.clientX - px) > Math.abs(e.clientY - py)) moved = true;
      });
      window.addEventListener('pointerup', function (e) {
        if (!down) return;
        down = false;
        stage.classList.remove('is-dragging');
        var dx = e.clientX - px;
        if (moved && Math.abs(dx) > 42) {
          suppressClick = true;
          step(dx < 0 ? 1 : -1);
          setTimeout(function () { suppressClick = false; }, 120);
        }
      });
    }

    instances.push({ slide: slide, step: step });
  });

  /* Swipe horizontal trackpad / Magic Mouse */
  var wheelLockUntil = 0, wheelAccum = 0, wheelLastDir = 0, wheelIdle = 0;
  window.__curvoMockWheel = function (dx, now) {
    var lbOpen = lb && lb.classList.contains('is-open');
    var targetInst = null;
    for (var i = 0; i < instances.length; i++) {
      if (!instances[i].slide || instances[i].slide.classList.contains('is-active')) {
        targetInst = instances[i]; break;
      }
    }
    if (!lbOpen && !targetInst) return;
    clearTimeout(wheelIdle);
    wheelIdle = setTimeout(function () { wheelAccum = 0; }, 120);
    if (now < wheelLockUntil) return;
    var dir = dx > 0 ? 1 : -1;
    if (dir !== wheelLastDir) wheelAccum = 0;
    wheelLastDir = dir;
    wheelAccum += dx;
    if (Math.abs(wheelAccum) < 22) return;
    var stepDir = wheelAccum > 0 ? 1 : -1;
    wheelAccum = 0;
    wheelLockUntil = now + 440;
    if (lbOpen) stepLb(stepDir);
    else if (targetInst) targetInst.step(stepDir);
  };

  /* Toast de copia HEX */
  var toastEl = document.getElementById('toast') || document.getElementById('curvo-toast');
  var tTimer = null;
  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show', 'is-show');
    clearTimeout(tTimer);
    tTimer = setTimeout(function () { toastEl.classList.remove('show', 'is-show'); }, 1800);
  }
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function (ev) {
      ev.stopPropagation();
      var val = btn.getAttribute('data-copy');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(val).then(function () { showToast('Copiado: ' + val); }).catch(function () { showToast('HEX: ' + val); });
      } else {
        showToast('HEX: ' + val);
      }
    });
  });
})();
