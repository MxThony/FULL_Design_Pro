/* CURVO MOCKUPS SHOWCASE JS — Lightbox por clique + ESC + Toast de copia HEX */
(function () {
  var lb = document.getElementById('lightbox');
  var lbImg = document.getElementById('lb-img');
  var lbClose = document.getElementById('lb-close');
  document.querySelectorAll('[data-zoom]').forEach(function (card) {
    card.addEventListener('click', function () {
      var img = card.querySelector('img');
      if (!img || !lb || !lbImg) return;
      lbImg.src = img.src;
      lbImg.alt = img.alt || '';
      lb.classList.add('is-open');
    });
  });
  if (lbClose && lb) lbClose.addEventListener('click', function () { lb.classList.remove('is-open'); });
  if (lb) lb.addEventListener('click', function (e) { if (e.target === lb) lb.classList.remove('is-open'); });

  var toastEl = document.getElementById('toast');
  var tTimer = null;
  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(tTimer);
    tTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 1800);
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
