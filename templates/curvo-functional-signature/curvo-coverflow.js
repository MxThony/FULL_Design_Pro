/* ==========================================================================
   CURVO COVERFLOW 3D : CONTROLADOR OFICIAL REUTILIZAVEL
   Motor: IA_automa-o/templates/curvo-functional-signature/curvo-coverflow.js
   API: window.initCurvoCoverflow(rootSelector) + auto-init em DOMContentLoaded
   Recursos:
   - Setas < / > clicaveis (loop continuo)
   - Clique em cards vizinhos (+-1 / +-2) centraliza o card
   - Dots inferiores + contador 01 / XX sincronizados
   - Drag com mouse e swipe touch (pointerdown/move/up, threshold 40px)
   - Wheel horizontal (trackpad macOS + Shift+Wheel) isolado da cortina
     vertical (e.preventDefault + e.stopPropagation + cooldown 420ms)
   - Lightbox (x, <, >, Esc, ArrowLeft/ArrowRight) auto-injetado se ausente
   - Download universal em JPG/PNG (nunca WebP, zero navigator.share)
   ========================================================================== */
(function (global) {
  'use strict';

  function pad2(n) {
    return (n < 10 ? '0' : '') + n;
  }

  function showToast(msg) {
    var el = document.getElementById('toast') || document.getElementById('curvo-toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show', 'is-show');
    clearTimeout(el.__curvoToastTimer);
    el.__curvoToastTimer = setTimeout(function () {
      el.classList.remove('show', 'is-show');
    }, 1800);
  }

  /* Download universal via Blob + <a download> (nunca WebP, proibido navigator.share) */
  function triggerBlobDownload(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      try { document.body.removeChild(a); } catch (_) {}
      URL.revokeObjectURL(url);
    }, 800);
  }

  function dataUriToUint8(uri) {
    var idx = uri.indexOf(',');
    var meta = uri.slice(0, idx);
    var raw = uri.slice(idx + 1);
    if (/;base64/i.test(meta)) {
      var bin = atob(raw);
      var out = new Uint8Array(bin.length);
      for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
      return out;
    }
    return new TextEncoder().encode(decodeURIComponent(raw));
  }

  function downloadUniversalImage(src, rawFilename) {
    if (!src) return;
    var baseName = (rawFilename || 'curvo-mockup.jpg').trim();
    var wantsPng = /\.png$/i.test(baseName);
    var isWebp = /^data:image\/webp/i.test(src) || /\.webp(\?|#|$)/i.test(src);

    if (isWebp || (wantsPng && !/^data:image\/png/i.test(src))) {
      var outName = baseName.replace(/\.webp$/i, wantsPng ? '.png' : '.jpg');
      if (!/\.(png|jpe?g)$/i.test(outName)) outName += wantsPng ? '.png' : '.jpg';
      var mime = /\.png$/i.test(outName) ? 'image/png' : 'image/jpeg';
      var img = new Image();
      img.crossOrigin = 'anonymous';
      img.onload = function () {
        var canvas = document.createElement('canvas');
        canvas.width = img.naturalWidth || img.width || 1600;
        canvas.height = img.naturalHeight || img.height || 1200;
        var ctx = canvas.getContext('2d');
        if (mime === 'image/jpeg') {
          ctx.fillStyle = '#F6F6F4';
          ctx.fillRect(0, 0, canvas.width, canvas.height);
        }
        ctx.drawImage(img, 0, 0);
        canvas.toBlob(function (blob) {
          if (!blob) return;
          triggerBlobDownload(blob, outName);
          showToast('Baixado: ' + outName);
        }, mime, 0.94);
      };
      img.src = src;
      return;
    }

    var safeName = baseName.replace(/\.webp$/i, '.jpg');
    if (!/\.(png|jpe?g)$/i.test(safeName)) safeName += '.jpg';
    var outMime = /\.png$/i.test(safeName) ? 'image/png' : 'image/jpeg';

    if (/^data:/i.test(src)) {
      var bytes = dataUriToUint8(src);
      triggerBlobDownload(new Blob([bytes], { type: outMime }), safeName);
      showToast('Baixado: ' + safeName);
      return;
    }

    fetch(src)
      .then(function (r) { return r.blob(); })
      .then(function (b) {
        triggerBlobDownload(b, safeName);
        showToast('Baixado: ' + safeName);
      })
      .catch(function () {
        var a = document.createElement('a');
        a.href = src;
        a.download = safeName;
        document.body.appendChild(a);
        a.click();
        setTimeout(function () { try { document.body.removeChild(a); } catch (_) {} }, 400);
      });
  }

  /* Lightbox singleton (auto-injetado se nao existir no HTML) */
  var lbState = {
    initialized: false,
    el: null,
    img: null,
    title: null,
    counter: null,
    items: [],
    idx: 0,
    sync: null
  };

  function ensureLightbox() {
    if (lbState.initialized && lbState.el && document.body.contains(lbState.el)) {
      return lbState;
    }
    var lb = document.getElementById('mock-lightbox');
    if (!lb) {
      lb = document.createElement('div');
      lb.id = 'mock-lightbox';
      lb.className = 'mock-lightbox';
      lb.setAttribute('role', 'dialog');
      lb.setAttribute('aria-modal', 'true');
      lb.setAttribute('aria-label', 'Visualizar imagem ampliada');
      lb.innerHTML =
        '<button type="button" id="mock-lb-close" class="mock-lb-close" aria-label="Fechar">' +
          '&times;' +
        '</button>' +
        '<button type="button" id="mock-lb-prev" class="mock-lb-nav mock-lb-nav--prev" aria-label="Imagem anterior">' +
          '&#8249;' +
        '</button>' +
        '<div class="mock-lb-box">' +
          '<img id="mock-lb-img" src="" alt="" />' +
          '<div class="mock-lb-bar">' +
            '<span id="mock-lb-title"></span>' +
            '<span id="mock-lb-counter"></span>' +
          '</div>' +
        '</div>' +
        '<button type="button" id="mock-lb-next" class="mock-lb-nav mock-lb-nav--next" aria-label="Proxima imagem">' +
          '&#8250;' +
        '</button>';
      document.body.appendChild(lb);
    }

    lbState.el = lb;
    lbState.img = lb.querySelector('#mock-lb-img');
    lbState.title = lb.querySelector('#mock-lb-title');
    lbState.counter = lb.querySelector('#mock-lb-counter');

    if (!lbState.initialized) {
      lbState.initialized = true;
      var closeBtn = lb.querySelector('#mock-lb-close');
      var prevBtn = lb.querySelector('#mock-lb-prev');
      var nextBtn = lb.querySelector('#mock-lb-next');

      if (closeBtn) {
        closeBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          closeLightbox();
        });
      }
      if (prevBtn) {
        prevBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          stepLightbox(-1);
        });
      }
      if (nextBtn) {
        nextBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          stepLightbox(1);
        });
      }
      lb.addEventListener('click', function (e) {
        if (!e.target.closest('.mock-lb-box') && !e.target.closest('.mock-lb-nav') && !e.target.closest('.mock-lb-close')) {
          closeLightbox();
        }
      });

      window.addEventListener('keydown', function (e) {
        if (!lbState.el || !lbState.el.classList.contains('is-open')) return;
        if (e.key === 'Escape') {
          e.preventDefault();
          e.stopPropagation();
          closeLightbox();
        } else if (e.key === 'ArrowRight') {
          e.preventDefault();
          e.stopPropagation();
          stepLightbox(1);
        } else if (e.key === 'ArrowLeft') {
          e.preventDefault();
          e.stopPropagation();
          stepLightbox(-1);
        }
      }, true);
    }
    return lbState;
  }

  function openLightbox(items, idx, syncFn) {
    var st = ensureLightbox();
    if (!st.el || !st.img || !items || !items.length) return;
    st.items = items;
    st.sync = syncFn || null;
    showLightboxIndex(idx);
  }

  function showLightboxIndex(idx) {
    var st = lbState;
    if (!st.el || !st.img || !st.items.length) return;
    st.idx = (idx + st.items.length) % st.items.length;
    var item = st.items[st.idx];
    st.img.src = item.src || '';
    st.img.alt = item.title || '';
    if (st.title) st.title.textContent = item.title || '';
    if (st.counter) st.counter.textContent = pad2(st.idx + 1) + ' / ' + pad2(st.items.length);
    st.el.classList.add('is-open');
    if (typeof st.sync === 'function') st.sync(st.idx);
  }

  function closeLightbox() {
    if (lbState.el) lbState.el.classList.remove('is-open');
  }

  function stepLightbox(delta) {
    showLightboxIndex(lbState.idx + delta);
  }

  var DL_SELECTOR = '[data-dl-mockup], [data-coverflow-dl], .mock-dl, .gv-dl-btn, a[download]';
  var NAV_SELECTOR = '.mock-nav-btn, .mock-nav';

  function initSingleCoverflow(rootEl) {
    if (!rootEl) return null;
    var wrap = rootEl.classList.contains('mock-stage')
      ? (rootEl.closest('.mock-carousel-wrap, [data-curvo-coverflow]') || rootEl)
      : rootEl;

    var stage = wrap.classList.contains('mock-stage') ? wrap : wrap.querySelector('.mock-stage');
    if (!stage) return null;
    if (stage.getAttribute('data-curvo-coverflow-ready') === '1') {
      return stage.__curvoCoverflowApi || null;
    }

    var cards = Array.prototype.slice.call(stage.querySelectorAll('.mock-card'));
    if (!cards.length) return null;

    stage.setAttribute('data-curvo-coverflow-ready', '1');

    var dots = Array.prototype.slice.call(wrap.querySelectorAll('.mock-dot'));
    var counter = wrap.querySelector('.mock-counter');
    var prevBtn = wrap.querySelector('.mock-nav-btn--prev, .mock-nav.prev');
    var nextBtn = wrap.querySelector('.mock-nav-btn--next, .mock-nav.next');
    var len = cards.length;
    var curIdx = 0;

    for (var k = 0; k < cards.length; k++) {
      if (cards[k].getAttribute('data-pos') === '0') {
        curIdx = k;
        break;
      }
    }

    var items = cards.map(function (c, i) {
      var img = c.querySelector('img');
      if (img) {
        img.decoding = 'sync';
        img.setAttribute('decoding', 'sync');
      }
      var titleEl = c.querySelector('.mock-title');
      return {
        src: img ? (img.currentSrc || img.getAttribute('src') || '') : '',
        title: titleEl ? titleEl.textContent.trim() : pad2(i + 1)
      };
    });

    function update() {
      for (var i = 0; i < len; i++) {
        var diff = (i - curIdx + len) % len;
        if (diff > len / 2) diff -= len;
        if (diff < -2 || diff > 2) diff = 3;
        cards[i].setAttribute('data-pos', String(diff));
        cards[i].setAttribute('aria-hidden', diff === 0 ? 'false' : 'true');
      }
      for (var d = 0; d < dots.length; d++) {
        dots[d].classList.toggle('is-active', d === curIdx);
        dots[d].setAttribute('aria-current', d === curIdx ? 'true' : 'false');
      }
      if (counter) {
        counter.textContent = pad2(curIdx + 1) + ' / ' + pad2(len);
      }
    }

    function goTo(index) {
      curIdx = ((index % len) + len) % len;
      update();
    }

    function step(delta) {
      goTo(curIdx + delta);
    }

    update();

    /* Setas < e > */
    if (prevBtn) {
      prevBtn.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        step(-1);
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        step(1);
      });
    }

    /* Dots inferiores */
    dots.forEach(function (dot, i) {
      dot.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        goTo(i);
      });
    });

    /* Botao de download interno (sempre isolado do Lightbox e drag) */
    cards.forEach(function (card) {
      var dlBtns = Array.prototype.slice.call(card.querySelectorAll(DL_SELECTOR));
      dlBtns.forEach(function (btn) {
        btn.addEventListener('click', function (e) {
          e.preventDefault();
          e.stopPropagation();
          var img = card.querySelector('img');
          var src = img ? (img.currentSrc || img.getAttribute('src') || '') : '';
          var fname = btn.getAttribute('data-dl-mockup') ||
                      btn.getAttribute('data-coverflow-dl') ||
                      btn.getAttribute('download') ||
                      'curvo-mockup.jpg';
          downloadUniversalImage(src, fname);
        });
      });
    });

    /* Clique nos cards: vizinho centraliza, imagem do ativo abre Lightbox */
    var suppressClick = false;
    cards.forEach(function (card, i) {
      card.addEventListener('click', function (e) {
        if (e.target && e.target.closest(DL_SELECTOR)) {
          e.stopPropagation();
          return;
        }
        if (suppressClick) {
          e.preventDefault();
          e.stopPropagation();
          return;
        }
        var pos = card.getAttribute('data-pos');
        if (pos !== '0') {
          e.preventDefault();
          e.stopPropagation();
          goTo(i);
          return;
        }
        if (e.target && e.target.closest('.mock-thumb, img')) {
          e.preventDefault();
          e.stopPropagation();
          openLightbox(items, i, function (newIdx) {
            goTo(newIdx);
          });
        }
      });
    });

    /* Drag com mouse e swipe touch via Pointer Events (threshold 40px) */
    var isDown = false;
    var activePointerId = null;
    var startX = 0;
    var startY = 0;
    var movedHoriz = false;

    stage.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      if (e.target && e.target.closest(NAV_SELECTOR + ', ' + DL_SELECTOR)) return;
      isDown = true;
      activePointerId = e.pointerId;
      startX = e.clientX;
      startY = e.clientY;
      movedHoriz = false;
      if (e.pointerType === 'mouse') {
        stage.classList.add('is-dragging');
      }
    });

    window.addEventListener('pointermove', function (e) {
      if (!isDown || e.pointerId !== activePointerId) return;
      var dx = e.clientX - startX;
      var dy = e.clientY - startY;
      if (Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) {
        movedHoriz = true;
      }
    });

    function finishDrag(e) {
      if (!isDown || e.pointerId !== activePointerId) return;
      isDown = false;
      activePointerId = null;
      stage.classList.remove('is-dragging');
      var dx = e.clientX - startX;
      var dy = e.clientY - startY;
      if (movedHoriz && Math.abs(dx) >= 40 && Math.abs(dx) > Math.abs(dy)) {
        suppressClick = true;
        step(dx < 0 ? 1 : -1);
        setTimeout(function () { suppressClick = false; }, 140);
      }
    }

    window.addEventListener('pointerup', finishDrag);
    window.addEventListener('pointercancel', finishDrag);

    /* Rolagem horizontal Trackpad macOS e Mouse (isolada da cortina vertical) */
    var wheelCooldownUntil = 0;
    stage.addEventListener('wheel', function (e) {
      var absX = Math.abs(e.deltaX);
      var absY = Math.abs(e.deltaY);
      var isShiftVert = e.shiftKey && absY > 18;
      var isHoriz = absX > absY;

      if (!isHoriz && !isShiftVert) return;

      var delta = isShiftVert ? e.deltaY : e.deltaX;
      if (Math.abs(delta) > 18) {
        e.preventDefault();
        e.stopPropagation();
        var now = Date.now();
        if (now < wheelCooldownUntil) return;
        wheelCooldownUntil = now + 420;
        step(delta > 0 ? 1 : -1);
      } else if (isHoriz && absX > 4) {
        /* Absorve cauda de inercia horizontal sem disparar cortina ou voltar pagina */
        e.preventDefault();
        e.stopPropagation();
      }
    }, { passive: false });

    var api = {
      next: function () { step(1); },
      prev: function () { step(-1); },
      goTo: goTo,
      getIndex: function () { return curIdx; },
      getCount: function () { return len; }
    };
    stage.__curvoCoverflowApi = api;
    return api;
  }

  function initCurvoCoverflow(rootSelector) {
    var nodes = [];
    if (!rootSelector) {
      nodes = Array.prototype.slice.call(
        document.querySelectorAll('[data-curvo-coverflow], .mock-carousel-wrap, .mock-stage')
      );
    } else if (typeof rootSelector === 'string') {
      nodes = Array.prototype.slice.call(document.querySelectorAll(rootSelector));
    } else if (rootSelector instanceof Element) {
      nodes = [rootSelector];
    } else if (rootSelector && typeof rootSelector.length === 'number') {
      nodes = Array.prototype.slice.call(rootSelector);
    }

    var apis = [];
    nodes.forEach(function (node) {
      var api = initSingleCoverflow(node);
      if (api && apis.indexOf(api) === -1) apis.push(api);
    });
    return apis;
  }

  global.initCurvoCoverflow = initCurvoCoverflow;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      initCurvoCoverflow();
    });
  } else {
    initCurvoCoverflow();
  }
})(window);
