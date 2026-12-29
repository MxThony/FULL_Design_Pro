/* ==========================================================================
   CURVO FUNCTIONAL SIGNATURE : CURTAIN ENGINE JS + F9 3D + DYNAMIC DOTS
   Fonte literal: brandbook-curvo-2027.html + CONSTITUICAO_ENTREGAS_CURVO_LABGENS.md
   Inclui:
   - Simbolo F9 3D Orbital Fibonacci real em <canvas> (window.F9 / window.CurvoF9)
   - Dynamic Pagination Dots (.rail-nav): janela deslizante de 7 a 9 bolinhas
     com translateY suave e reducao progressiva nas pontas (scale 0.65 / 0.42)
     reutilizavel tanto para decks (.slide) quanto para manuais (.pg)
   - Motor cortina sobre cortina (wheel + teclado + topbar + barra de progresso)
   - Split de titulos palavra por palavra (wrapTextNodes, stagger 0.09s)
   ========================================================================== */

/* 1. MOTOR 3D ORBITAL FIBONACCI F9 OFICIAL */
(function () {
  'use strict';
  if (window.F9) { window.CurvoF9 = window.F9; return; }

  var FOREST = [30, 58, 47];     /* #1E3A2F */
  var SAGE = [143, 184, 165];    /* #8FB8A5 */
  var GRAPH = [13, 13, 13];      /* #0D0D0D */
  var MINERAL = [246, 246, 244]; /* #F6F6F4 */
  var TAU = Math.PI * 2, N = 9;
  var EDGES = [];
  for (var a = 0; a < N; a++) for (var b = a + 1; b < N; b++) EDGES.push([a, b]);

  var clamp = function (v, lo, hi) { return Math.max(lo, Math.min(hi, v)); };
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  var easeInOut = function (t) { return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; };
  var rgb = function (c, a) { return 'rgba(' + (c[0] | 0) + ',' + (c[1] | 0) + ',' + (c[2] | 0) + ',' + a + ')'; };
  var mix = function (c1, c2, t) { return [lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t)]; };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function base3D() {
    var p = [];
    var golden = 2.399963229728653;
    for (var i = 0; i < N; i++) {
      var y = 1 - ((i + 0.5) / N) * 2;
      var rad = Math.sqrt(Math.max(0, 1 - y * y));
      var th = i * golden;
      var x = Math.cos(th) * rad;
      var z = Math.sin(th) * rad;
      var len = Math.hypot(x, y, z) || 1;
      var nx = x / len, ny = y / len, nz = z / len;
      var up = Math.abs(ny) < 0.9 ? [0, 1, 0] : [1, 0, 0];
      var t1x = up[1] * nz - up[2] * ny;
      var t1y = up[2] * nx - up[0] * nz;
      var t1z = up[0] * ny - up[1] * nx;
      var t1l = Math.hypot(t1x, t1y, t1z) || 1;
      t1x /= t1l; t1y /= t1l; t1z /= t1l;
      var t2x = ny * t1z - nz * t1y;
      var t2y = nz * t1x - nx * t1z;
      var t2z = nx * t1y - ny * t1x;
      p.push({ n: [nx, ny, nz], t1: [t1x, t1y, t1z], t2: [t2x, t2y, t2z] });
    }
    return p;
  }

  function base2D(zAmp) {
    var p = [];
    for (var i = 0; i < N; i++) {
      var th = -Math.PI / 2 + i * TAU / N;
      p.push([Math.cos(th), Math.sin(th), zAmp * Math.sin(3 * th)]);
    }
    return p;
  }

  function project(p, yaw, pitch, roll, fl) {
    var cr = Math.cos(roll), sr = Math.sin(roll);
    var rx = p[0] * cr - p[1] * sr;
    var ry = p[0] * sr + p[1] * cr;
    var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    var x = rx * cy + p[2] * sy, z = -rx * sy + p[2] * cy;
    var y = ry * cp - z * sp, z2 = ry * sp + z * cp;
    var s = fl / (fl - z2);
    return { x: x * s, y: y * s, z: z2, s: s };
  }

  function F9(canvas, opts) {
    if (!canvas || !canvas.getContext) return;
    this.c = canvas;
    this.ctx = canvas.getContext('2d');
    this.o = Object.assign({
      mode: 'orbit',
      speed: .32,
      rotY: null, rotX: null, rotZ: null,
      nodeR: .056, minNodeR: 1.2, edgeWidth: null, safePad: 0, dprBoost: 1,
      labels: false, theme: 'light',
      edgeAlpha: .28, active: 0, size: .36, fl: 3.8,
      interactive: true, ambient: false, phase: null
    }, opts || {});
    F9._uid = (F9._uid || 0) + 1;
    this.uid = F9._uid;
    var sigs = [
      [ 1,  1,  1, 1.00, 0.00],
      [-1,  1, -1, 0.87, 2.13],
      [ 1, -1, -1, 1.14, 4.47],
      [-1, -1,  1, 0.93, 6.81],
      [ 1,  1, -1, 1.08, 9.19],
      [-1,  1,  1, 0.82, 11.53],
      [ 1, -1,  1, 1.19, 13.89]
    ];
    var sg = sigs[(this.uid - 1) % sigs.length];
    this.motion = { yd: sg[0], pd: sg[1], rd: sg[2], sm: sg[3], ph: sg[4], fs: 0.92 + ((this.uid * 37) % 19) * 0.01 };
    this.t = (this.o.phase != null ? this.o.phase : 0) + this.motion.ph;
    this.pos = []; this.ns = []; this.cm = []; this.fl = []; this.pulses = []; this.spr = [];
    this.ptr = { x: 0, y: 0, nx: 0, ny: 0, active: false, near: false, vx: 0, vy: 0 };
    this.cam = { yaw: 0, pitch: 0, hoverExp: 1 };
    this.pts3 = base3D();
    for (var i = 0; i < N; i++) {
      this.ns.push(1);
      this.cm.push(i === this.o.active ? 1 : 0);
      this.fl.push(0);
      this.pos.push({ x: 0, y: 0, s: 1, z: 0, r: 0, prox: 0 });
      this.spr.push({ ox: 0, oy: 0, vx: 0, vy: 0 });
    }
    this.inView = true;
    this.slide = canvas.closest('.slide');
    var self = this;

    if (this.o.interactive && !this.o.ambient && !reduce) {
      window.addEventListener('pointermove', function (e) {
        if (self.slide && !self.slide.classList.contains('is-active')) return;
        var rect = canvas.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        var sx = canvas.clientWidth / rect.width;
        var sy = canvas.clientHeight / rect.height;
        var x = (e.clientX - rect.left) * sx;
        var y = (e.clientY - rect.top) * sy;
        self.ptr.vx = clamp(x - self.ptr.x, -42, 42);
        self.ptr.vy = clamp(y - self.ptr.y, -42, 42);
        self.ptr.x = x; self.ptr.y = y;
        self.ptr.nx = clamp((x / (canvas.clientWidth || 1) - .5) * 2, -1.35, 1.35);
        self.ptr.ny = clamp((y / (canvas.clientHeight || 1) - .5) * 2, -1.35, 1.35);
        self.ptr.active = true;
        var dCenter = Math.hypot(x - canvas.clientWidth / 2, y - canvas.clientHeight / 2);
        self.ptr.near = dCenter < Math.max(canvas.clientWidth, canvas.clientHeight) * .62;
      }, { passive: true });
      window.addEventListener('pointerleave', function () {
        self.ptr.active = false; self.ptr.near = false; self.ptr.nx = 0; self.ptr.ny = 0;
      }, { passive: true });
    }

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (e) { self.inView = e[0].isIntersecting; }, { rootMargin: '20% 0px 20% 0px', threshold: 0 }).observe(this.slide || canvas);
    }
    F9.all.push(this);
    this.frame(0.016);
    F9.kick();
  }
  F9.all = [];

  F9.prototype.setTheme = function (theme) {
    this.o.theme = theme === 'dark' ? 'dark' : 'light';
    if (reduce) this.frame(0.016);
  };
  F9.prototype.setLabels = function (on) {
    this.o.labels = !!on;
    if (reduce) this.frame(0.016);
  };
  F9.prototype.pulse = function (from) {
    this.o.active = from;
    var order = 0;
    for (var j = 0; j < N; j++) if (j !== from) {
      this.pulses.push({ a: from, b: j, t: -order * .045, dur: .68 });
      order++;
    }
    this.fl[from] = 1;
  };
  F9.prototype.resize = function () {
    var c = this.c, maxDpr = this.o.ambient ? 1.5 : 2.5;
    var k = Math.min(maxDpr, Math.max(1, window.devicePixelRatio || 1) * (this.o.dprBoost || 1));
    var w = c.clientWidth, h = c.clientHeight;
    if (!w || !h) return false;
    var bw = Math.round(w * k), bh = Math.round(h * k);
    if (c.width !== bw || c.height !== bh) { c.width = bw; c.height = bh; }
    this.k = k; this.w = w; this.h = h;
    return true;
  };

  F9.prototype.frame = function (dt, forPrint) {
    if (!this.resize()) return;
    var o = this.o, ctx = this.ctx, k = this.k, w = this.w, h = this.h;
    this.t += dt;
    var T = this.t;
    this.ptr.vx *= Math.pow(.002, dt);
    this.ptr.vy *= Math.pow(.002, dt);

    var tgtCamY = (this.ptr.active && !o.ambient) ? this.ptr.nx * .48 : 0;
    var tgtCamP = (this.ptr.active && !o.ambient) ? -this.ptr.ny * .42 : 0;
    var tgtExp = (this.ptr.near && !o.ambient) ? (o.mode === 'contained' ? 1.07 : 1.13) : 1.0;
    this.cam.yaw = lerp(this.cam.yaw, tgtCamY, clamp(dt * 6.5, 0, 1));
    this.cam.pitch = lerp(this.cam.pitch, tgtCamP, clamp(dt * 6.5, 0, 1));
    this.cam.hoverExp = lerp(this.cam.hoverExp, tgtExp, clamp(dt * 4.8, 0, 1));

    var m = this.motion;
    var spd = (o.speed || 0.32) * m.sm;
    var rotY = o.rotY != null ? o.rotY : (o.ambient ? spd * 0.55 : (o.mode === 'contained' ? spd * 0.72 : spd * 1.05)) * m.yd;
    var rotX = o.rotX != null ? o.rotX : (o.ambient ? spd * 0.34 : (o.mode === 'contained' ? spd * 0.44 : spd * 0.62)) * m.pd;
    var rotZ = o.rotZ != null ? o.rotZ : (o.ambient ? spd * 0.18 : (o.mode === 'contained' ? spd * 0.24 : spd * 0.34)) * m.rd;
    var yaw = T * rotY + 0.16 * Math.sin(T * 0.29 * m.fs + m.ph) + this.cam.yaw;
    var pitch = T * rotX + 0.18 * Math.cos(T * 0.23 * m.fs - m.ph) + this.cam.pitch;
    var roll = T * rotZ + 0.10 * Math.sin(T * 0.19 * m.fs + m.ph * 0.7);
    var breath = 1 + 0.055 * Math.sin(T * 0.72) + 0.025 * Math.sin(T * 1.19 + 1.1);
    var sc = breath * this.cam.hoverExp;
    if (reduce || forPrint) { yaw = 0.52; pitch = 0.34; roll = 0.12; sc = 1; }

    var R = Math.min(w, h) * o.size * sc;
    var cx = w / 2, cy = h / 2;
    var dark = o.theme === 'dark';
    var ink = dark ? MINERAL : GRAPH;
    var accent = dark ? SAGE : FOREST;
    var P = [];
    var isCompact = Math.min(w, h) <= 72;
    var influenceR = isCompact ? Math.max(90, R * 4.2) : Math.max(210, R * 1.25);
    var maxShift = isCompact ? Math.max(2.0, R * 0.20) : (o.mode === 'contained' ? 36 : 50);
    var reachAmp = o.mode === 'contained' ? 0.085 : (o.ambient ? 0.13 : 0.175);
    var swayAmp = o.mode === 'contained' ? 0.065 : (o.ambient ? 0.095 : 0.125);

    for (var i = 0; i < N; i++) {
      var ph = i * 2.3999632297 + m.ph * 0.63;
      var f1 = (0.67 + (i % 5) * 0.19) * m.fs;
      var f2 = (1.13 + (i % 4) * 0.23) * (2 - m.fs);
      var f3 = (0.53 + (i % 3) * 0.29) * m.fs;
      var radial = 1 + ((reduce || forPrint) ? 0 : reachAmp * (Math.sin(T * f1 + ph) * 0.65 + Math.cos(T * f2 - ph * 0.7) * 0.35));
      var s1 = (reduce || forPrint) ? 0 : swayAmp * Math.sin(T * f3 + ph * 1.41);
      var s2 = (reduce || forPrint) ? 0 : swayAmp * Math.cos(T * (f1 * 0.83) - ph * 1.17);
      var b3 = this.pts3[i];
      var pt = [
        b3.n[0] * radial + b3.t1[0] * s1 + b3.t2[0] * s2,
        b3.n[1] * radial + b3.t1[1] * s1 + b3.t2[1] * s2,
        b3.n[2] * radial + b3.t1[2] * s1 + b3.t2[2] * s2
      ];
      var q = project(pt, yaw, pitch, roll, o.fl);
      P.push(q);
      var baseX = cx + q.x * R;
      var baseY = cy + q.y * R;

      var sp = this.spr[i];
      var prox = 0;
      if (this.ptr.active && !o.ambient && !reduce && !forPrint) {
        var dx = baseX + sp.ox - this.ptr.x;
        var dy = baseY + sp.oy - this.ptr.y;
        var dist = Math.hypot(dx, dy) || 1;
        if (dist < influenceR) {
          prox = 1 - dist / influenceR;
          var forceMul = isCompact ? 10 : 36;
          var f = prox * prox * forceMul;
          sp.vx += ((dx / dist) * f + this.ptr.vx * prox * (isCompact ? .08 : .26)) * dt * 26;
          sp.vy += ((dy / dist) * f + this.ptr.vy * prox * (isCompact ? .08 : .26)) * dt * 26;
        }
      }
      sp.vx += (-sp.ox * 22) * dt;
      sp.vy += (-sp.oy * 22) * dt;
      var damp = Math.pow(.045, dt);
      sp.vx *= damp; sp.vy *= damp;
      sp.ox = clamp(sp.ox + sp.vx * dt * 2.5, -maxShift, maxShift);
      sp.oy = clamp(sp.oy + sp.vy * dt * 2.5, -maxShift, maxShift);

      this.cm[i] = lerp(this.cm[i], i === o.active ? 1 : 0, clamp(dt * 7, 0, 1));
      this.ns[i] = lerp(this.ns[i], (i === o.active ? 1.22 : 1) * (1 + prox * .20) * (o.labels ? 1.75 : 1), clamp(dt * 9, 0, 1));
      this.fl[i] = Math.max(0, this.fl[i] - dt * 2.2);

      var pr = this.pos[i];
      pr.r = Math.max(o.minNodeR, o.nodeR * R * q.s * this.ns[i] * (1 + this.fl[i] * .26));
      var pxSafe = baseX + sp.ox, pySafe = baseY + sp.oy;
      if (o.safePad > 0) {
        var padM = o.safePad + pr.r;
        pxSafe = clamp(pxSafe, padM, w - padM);
        pySafe = clamp(pySafe, padM, h - padM);
      }
      pr.x = pxSafe; pr.y = pySafe; pr.s = q.s; pr.z = q.z; pr.prox = prox;
    }

    var minGapMul = isCompact ? 1.25 : 1.65;
    for (var rep = 0; rep < 2; rep++) {
      for (var ia2 = 0; ia2 < N; ia2++) {
        for (var ib2 = ia2 + 1; ib2 < N; ib2++) {
          var pa = this.pos[ia2], pb = this.pos[ib2];
          var ddx = pb.x - pa.x, ddy = pb.y - pa.y;
          var dd = Math.hypot(ddx, ddy) || .001;
          var minD = (pa.r + pb.r) * minGapMul;
          if (dd < minD) {
            var push = (minD - dd) * .5;
            var ux2 = ddx / dd, uy2 = ddy / dd;
            pa.x -= ux2 * push; pa.y -= uy2 * push;
            pb.x += ux2 * push; pb.y += uy2 * push;
          }
        }
      }
    }

    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (forPrint || (window.matchMedia && window.matchMedia('print').matches)) {
      var bgFill = o.printBg || (dark ? '#141414' : '#F6F6F4');
      ctx.fillStyle = bgFill;
      ctx.fillRect(0, 0, w, h);
    }
    ctx.lineCap = 'round';

    for (var e = 0; e < EDGES.length; e++) {
      var ia = EDGES[e][0], ib = EDGES[e][1];
      var A = this.pos[ia], B = this.pos[ib];
      var dep = clamp(((P[ia].z + P[ib].z) / 2 + 1.25) / 2.5, 0, 1);
      var al = o.edgeAlpha * (.40 + .60 * dep);
      ctx.strokeStyle = rgb(ink, clamp(al, 0, .72));
      ctx.lineWidth = o.edgeWidth != null ? (o.edgeWidth * (.75 + dep * .35)) : (.68 + dep * .36);
      ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y); ctx.stroke();
    }

    for (var pi = this.pulses.length - 1; pi >= 0; pi--) {
      var pu = this.pulses[pi]; pu.t += dt;
      if (pu.t < 0) continue;
      var u = pu.t / pu.dur;
      if (u >= 1) { this.fl[pu.b] = 1; this.pulses.splice(pi, 1); continue; }
      var a2 = this.pos[pu.a], b2 = this.pos[pu.b], uu = easeInOut(u);
      var px = lerp(a2.x, b2.x, uu), py = lerp(a2.y, b2.y, uu);
      ctx.strokeStyle = rgb(accent, .65);
      ctx.lineWidth = 1.05;
      ctx.beginPath(); ctx.moveTo(a2.x, a2.y); ctx.lineTo(px, py); ctx.stroke();
      ctx.fillStyle = rgb(accent, .95);
      ctx.beginPath(); ctx.arc(px, py, 2.2, 0, TAU); ctx.fill();
    }

    var order = [0, 1, 2, 3, 4, 5, 6, 7, 8].sort(function (m, n) { return P[m].z - P[n].z; });
    for (var oi = 0; oi < N; oi++) {
      var i2 = order[oi], pp = this.pos[i2];
      var dep2 = clamp((P[i2].z + 1.25) / 2.5, 0, 1);
      var actAmt = Math.max(this.cm[i2], pp.prox * .85);
      var col = mix(ink, accent, clamp(actAmt, 0, 1));
      var alpha = (.48 + .52 * dep2);
      if (actAmt > .35) alpha = 1;
      var cRGB = this.fl[i2] > .1 ? mix(col, accent, this.fl[i2]) : col;
      if (pp.r >= 2.2) {
        var lum = (0.2126 * cRGB[0] + 0.7152 * cRGB[1] + 0.0722 * cRGB[2]) / 255;
        var hiT = lum > 0.7 ? 0.03 : 0.08;
        var shT = lum > 0.7 ? 0.34 : 0.54;
        var hiC = [Math.round(lerp(cRGB[0], 255, hiT)), Math.round(lerp(cRGB[1], 255, hiT)), Math.round(lerp(cRGB[2], 255, hiT))];
        var shC = [Math.round(lerp(cRGB[0], 4, shT)), Math.round(lerp(cRGB[1], 4, shT)), Math.round(lerp(cRGB[2], 4, shT))];
        var sg3 = ctx.createRadialGradient(pp.x - pp.r * 0.28, pp.y - pp.r * 0.28, pp.r * 0.22, pp.x, pp.y, pp.r * 1.08);
        sg3.addColorStop(0.00, rgb(hiC, alpha));
        sg3.addColorStop(0.54, rgb(cRGB, alpha));
        sg3.addColorStop(1.00, rgb(shC, alpha));
        ctx.fillStyle = sg3;
      } else {
        ctx.fillStyle = rgb(cRGB, alpha);
      }
      ctx.beginPath(); ctx.arc(pp.x, pp.y, pp.r, 0, TAU); ctx.fill();
      if (o.labels) {
        ctx.fillStyle = (dark && this.cm[i2] > .5) ? '#0D0D0D' : (dark ? '#141414' : '#F6F6F4');
        ctx.font = '600 ' + Math.max(8, pp.r * 1.05) + 'px Geist, sans-serif';
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText(String(i2 + 1), pp.x, pp.y + pp.r * .04);
      }
    }
  };

  F9.loop = function (now) {
    F9.raf = null;
    if (document.hidden) { F9.prev = now; F9.raf = requestAnimationFrame(F9.loop); return; }
    var dt = Math.min(.05, (now - (F9.prev || now)) / 1000); F9.prev = now;
    for (var i = 0; i < F9.all.length; i++) {
      var s = F9.all[i];
      if (s.slide && !s.slide.classList.contains('is-active') && !s.slide.classList.contains('is-entering') && !s.slide.classList.contains('is-leaving')) continue;
      if (!s.inView) continue;
      s.frame(dt);
    }
    if (!reduce) F9.raf = requestAnimationFrame(F9.loop);
  };
  F9.kick = function () { if (!F9.raf && !reduce) { F9.prev = 0; F9.raf = requestAnimationFrame(F9.loop); } };
  F9.renderAllForPrint = function () {
    for (var i = 0; i < F9.all.length; i++) F9.all[i].frame(0.016, true);
  };

  F9.svg = function (o) {
    o = Object.assign({ size: 120, theme: 'light', zAmp: 0.72, yaw: 0.62, pitch: 0.28, roll: 0.16, fl: 3.3, mono: false, accent: true }, o || {});
    var ink = o.mono || (o.theme === 'dark' ? '#F6F6F4' : '#0D0D0D');
    var acc = o.theme === 'dark' ? '#8FB8A5' : '#1E3A2F';
    var P = base2D(o.zAmp).map(function (p) { return project(p, o.yaw, o.pitch, o.roll, o.fl); });
    var zs = P.map(function (p) { return p.z; });
    var zmin = Math.min.apply(null, zs), zmax = Math.max.apply(null, zs);
    var nodes = P.map(function (p, i) {
      var t = (zmax - zmin) > 1e-6 ? (p.z - zmin) / (zmax - zmin) : 0.5;
      return { i: i, x: p.x, y: p.y, t: t, r: lerp(2.4, 5.4, t) };
    });
    var k = 38;
    for (var it = 0; it < 4; it++) {
      var minX = Math.min.apply(null, nodes.map(function (n) { return n.x * k - n.r; }));
      var maxX = Math.max.apply(null, nodes.map(function (n) { return n.x * k + n.r; }));
      var minY = Math.min.apply(null, nodes.map(function (n) { return n.y * k - n.r; }));
      var maxY = Math.max.apply(null, nodes.map(function (n) { return n.y * k + n.r; }));
      var span = Math.max(maxX - minX, maxY - minY) || 1;
      k = k * 98 / span;
    }
    var minX2 = Math.min.apply(null, nodes.map(function (n) { return n.x * k - n.r; }));
    var maxX2 = Math.max.apply(null, nodes.map(function (n) { return n.x * k + n.r; }));
    var minY2 = Math.min.apply(null, nodes.map(function (n) { return n.y * k - n.r; }));
    var maxY2 = Math.max.apply(null, nodes.map(function (n) { return n.y * k + n.r; }));
    var ox = 60 - (minX2 + maxX2) / 2;
    var oy = 60 - (minY2 + maxY2) / 2;
    nodes.forEach(function (n) { n.X = n.x * k + ox; n.Y = n.y * k + oy; });
    var frontIdx = nodes.slice().sort(function (a, b) { return b.t - a.t; })[0].i;
    var f = function (v) { return (+v).toFixed(2).replace(/\.?0+$/, ''); };
    var out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="100%" height="100%" role="img" aria-label="Símbolo F9 Curvo Branding">'];
    var es = EDGES.map(function (e) {
      var a = nodes[e[0]], b = nodes[e[1]];
      return { a: a, b: b, t: (a.t + b.t) / 2 };
    }).sort(function (p, q) { return p.t - q.t; });
    out.push('<g stroke="' + ink + '" stroke-linecap="round" fill="none">');
    es.forEach(function (e) {
      var t = Math.pow(e.t, 1.15);
      out.push('<line x1="' + f(e.a.X) + '" y1="' + f(e.a.Y) + '" x2="' + f(e.b.X) + '" y2="' + f(e.b.Y) + '" stroke-width="' + f(lerp(0.55, 1.65, t)) + '" stroke-opacity="' + f(lerp(0.14, 0.58, t)) + '"/>');
    });
    out.push('</g>');
    nodes.slice().sort(function (a, b) { return a.t - b.t; }).forEach(function (n) {
      var isAcc = o.accent && !o.mono && n.i === frontIdx;
      var op = isAcc ? 1 : lerp(0.45, 1, n.t);
      var r = isAcc ? n.r * 1.08 : n.r;
      out.push('<circle cx="' + f(n.X) + '" cy="' + f(n.Y) + '" r="' + f(r) + '" fill="' + (isAcc ? acc : ink) + '"' + (op < 0.99 ? ' fill-opacity="' + f(op) + '"' : '') + '/>');
    });
    out.push('</svg>');
    return out.join('');
  };

  window.F9 = F9;
  window.CurvoF9 = F9;
})();

/* 2. DYNAMIC PAGINATION DOTS ENGINE (JANELA DESLIZANTE DE 7 A 9 BOLINHAS) */
(function () {
  'use strict';

  function setupDynamicRail(railEl, totalOverride, onSelect) {
    if (!railEl) return null;
    var dots = Array.prototype.slice.call(railEl.querySelectorAll('.rail-dot'));
    var total = totalOverride || dots.length;
    if (!total) return null;

    var viewport = railEl.querySelector('.rail-viewport');
    var track = railEl.querySelector('.rail-track');
    if (!viewport || !track) {
      viewport = document.createElement('div');
      viewport.className = 'rail-viewport';
      track = document.createElement('div');
      track.className = 'rail-track';
      dots.forEach(function (d) { track.appendChild(d); });
      railEl.textContent = '';
      viewport.appendChild(track);
      railEl.appendChild(viewport);
    }

    if (typeof onSelect === 'function') {
      dots.forEach(function (d, idx) {
        if (d.__curvoRailBound) return;
        d.__curvoRailBound = true;
        d.addEventListener('click', function (ev) {
          ev.preventDefault();
          var target = d.hasAttribute('data-goto') ? parseInt(d.getAttribute('data-goto'), 10) : idx;
          onSelect(isNaN(target) ? idx : target);
        });
      });
    }

    function getVisCount() {
      var maxWin = window.innerHeight <= 670 ? 7 : 9;
      return Math.min(dots.length, maxWin);
    }

    function getStepPx() {
      if (dots.length >= 2) {
        var r0 = dots[0].getBoundingClientRect();
        var r1 = dots[1].getBoundingClientRect();
        if (r0.height > 0 && r1.top > r0.top) return r1.top - r0.top;
      }
      var cs = window.getComputedStyle(railEl);
      var h = parseFloat(cs.getPropertyValue('--rail-dot-h')) || 18;
      var g = parseFloat(cs.getPropertyValue('--rail-gap')) || 4;
      return h + g;
    }

    var lastActive = 0;

    function update(activeIdx) {
      if (!dots.length) return;
      activeIdx = Math.max(0, Math.min(dots.length - 1, activeIdx | 0));
      lastActive = activeIdx;
      var vis = getVisCount();
      railEl.style.setProperty('--rail-vis', String(vis));

      var half = Math.floor(vis / 2);
      var winStart = dots.length <= vis ? 0 : Math.max(0, Math.min(dots.length - vis, activeIdx - half));
      var winEnd = winStart + vis - 1;
      var hasMoreAbove = winStart > 0;
      var hasMoreBelow = winEnd < dots.length - 1;

      var stepPx = getStepPx();
      track.style.setProperty('--rail-shift', (-winStart * stepPx).toFixed(2) + 'px');

      for (var i = 0; i < dots.length; i++) {
        var d = dots[i];
        var inWin = i >= winStart && i <= winEnd;
        var isAct = i === activeIdx;
        var edgeFar = false;
        var edgeNear = false;
        if (inWin && !isAct) {
          if (hasMoreAbove && i === winStart) edgeFar = true;
          else if (hasMoreAbove && i === winStart + 1) edgeNear = true;
          else if (hasMoreBelow && i === winEnd) edgeFar = true;
          else if (hasMoreBelow && i === winEnd - 1) edgeNear = true;
        }
        d.classList.toggle('is-active', isAct);
        d.classList.toggle('is-out', !inWin);
        d.classList.toggle('is-edge-far', edgeFar);
        d.classList.toggle('is-edge-near', edgeNear);
      }
    }

    window.addEventListener('resize', function () { update(lastActive); });
    update(0);
    return { update: update, dots: dots };
  }

  window.CurvoDynamicRail = { setup: setupDynamicRail };
})();

/* 3. MOTOR DE NAVEGACAO CORTINA-SOBRE-CORTINA + SPLIT DE TITULOS */
(function () {
  'use strict';
  var doc = document;
  var slides = Array.prototype.slice.call(doc.querySelectorAll('.slide'));
  var total = slides.length;
  if (!total) return;

  var header = doc.getElementById('site-header') || doc.querySelector('.site-header');
  var rail = doc.getElementById('rail-nav') || doc.querySelector('.rail-nav');
  var counter = doc.getElementById('topbar-chapter') || doc.querySelector('.topbar-chapter');
  var navBtns = Array.prototype.slice.call(doc.querySelectorAll('.topbar-nav [data-goto]'));

  /* Garante barra de progresso verde na topbar */
  var topbar = header ? header.querySelector('.topbar') : doc.querySelector('.topbar');
  var progFill = topbar ? topbar.querySelector('.topbar-progress-fill') : null;
  if (topbar && !progFill && counter) {
    var progWrap = doc.createElement('div');
    progWrap.className = 'topbar-progress';
    progWrap.setAttribute('aria-hidden', 'true');
    progFill = doc.createElement('span');
    progFill.className = 'topbar-progress-fill';
    progWrap.appendChild(progFill);
    counter.parentNode.insertBefore(progWrap, counter);
  }

  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce) doc.documentElement.classList.add('has-motion');

  function wrapTextNodes(node, frag, counterObj) {
    Array.prototype.slice.call(node.childNodes).forEach(function (child) {
      if (child.nodeType === 3) {
        (child.nodeValue || '').split(/([ \t\r\n]+)/).forEach(function (part) {
          if (!part) return;
          if (/^[ \t\r\n]+$/.test(part)) { frag.appendChild(doc.createTextNode(' ')); return; }
          var mask = doc.createElement('span');
          mask.className = 'word';
          var inner = doc.createElement('span');
          inner.className = 'word-inner';
          inner.textContent = part;
          inner.style.setProperty('--word-delay', (counterObj.n * 0.09).toFixed(2) + 's');
          counterObj.n += 1;
          mask.appendChild(inner);
          frag.appendChild(mask);
        });
      } else if (child.nodeType === 1) {
        if (child.tagName.toLowerCase() === 'br') frag.appendChild(child.cloneNode(false));
        else {
          var clone = child.cloneNode(false);
          wrapTextNodes(child, clone, counterObj);
          frag.appendChild(clone);
        }
      }
    });
  }

  if (!reduce) {
    Array.prototype.slice.call(doc.querySelectorAll('.slide-title, .cover-title, .slide-head h1, .slide-head h2')).forEach(function (el) {
      if (el.querySelector('.word-inner')) return;
      var cObj = { n: 0 };
      var frag = doc.createDocumentFragment();
      wrapTextNodes(el, frag, cObj);
      el.textContent = '';
      el.appendChild(frag);
    });
  }

  var cur = 0;
  var lockUntil = 0;
  var transitionCleanupTimer = null;
  var railCtrl = window.CurvoDynamicRail ? window.CurvoDynamicRail.setup(rail, total, function (idx) { go(idx); }) : null;

  function isDesktop() { return window.innerWidth > 860; }
  function pad(n) { return (n < 10 ? '0' : '') + n; }

  function resolveActiveNavBtn(curIdx) {
    var bestBtn = null;
    var bestTarget = -1;
    navBtns.forEach(function (b) {
      var t = parseInt(b.getAttribute('data-goto'), 10);
      if (!isNaN(t) && t <= curIdx && t >= bestTarget) {
        bestTarget = t;
        bestBtn = b;
      }
    });
    navBtns.forEach(function (b) { b.classList.toggle('is-active', b === bestBtn); });
  }

  function go(idx) {
    idx = Math.max(0, Math.min(total - 1, idx));
    var prevIdx = cur;
    var changed = idx !== prevIdx;
    cur = idx;
    clearTimeout(transitionCleanupTimer);
    slides.forEach(function (s, i) {
      s.classList.remove('is-past', 'is-active', 'is-future', 'is-leaving', 'is-entering');
      if (i < cur) s.classList.add('is-past');
      else if (i === cur) {
        s.classList.add('is-active');
        if (reduce) s.classList.add('is-revealed');
        else requestAnimationFrame(function () { s.classList.add('is-revealed'); });
      }
      else s.classList.add('is-future');
    });

    if (changed && isDesktop()) {
      if (slides[prevIdx]) slides[prevIdx].classList.add('is-leaving');
      if (slides[cur]) slides[cur].classList.add('is-entering');
      transitionCleanupTimer = setTimeout(function () {
        slides.forEach(function (s) {
          s.classList.remove('is-leaving', 'is-entering');
        });
      }, 750);
    }

    if (railCtrl) railCtrl.update(cur);
    resolveActiveNavBtn(cur);

    if (counter) counter.textContent = pad(cur + 1) + ' / ' + pad(total);
    if (progFill) progFill.style.width = (((cur + 1) / total) * 100).toFixed(1) + '%';

    var activeSlide = slides[cur];
    var dark = activeSlide && (activeSlide.getAttribute('data-theme') === 'dark' || activeSlide.classList.contains('slide--dark') || activeSlide.classList.contains('slide--forest'));
    doc.documentElement.classList.toggle('is-dark-stage', !!dark);
    doc.body.classList.toggle('is-dark-stage', !!dark);
    if (header) header.classList.toggle('is-dark', !!dark);
    if (rail) rail.classList.toggle('is-dark', !!dark);
    if (typeof window.__curvoSyncCursorTheme === 'function') {
      window.__curvoSyncCursorTheme(!!dark);
    }

    if (!isDesktop() && activeSlide) {
      activeSlide.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else if (activeSlide) {
      var inner = activeSlide.querySelector('.slide-inner');
      if (inner) inner.scrollTop = 0;
    }
  }

  window.__curvoGo = go;

  doc.querySelectorAll('[data-goto]').forEach(function (el) {
    if (el.__curvoRailBound || el.__curvoGotoBound) return;
    el.__curvoGotoBound = true;
    el.addEventListener('click', function (ev) {
      var raw = el.getAttribute('data-goto');
      if (raw == null) return;
      ev.preventDefault();
      go(parseInt(raw, 10) || 0);
    });
  });

  window.addEventListener('wheel', function (e) {
    if (!isDesktop()) return;
    var lb = doc.getElementById('mock-lightbox') || doc.getElementById('lightbox');
    var lbOpen = lb && lb.classList.contains('is-open');

    if (Math.abs(e.deltaX) > Math.abs(e.deltaY) * 1.15 && Math.abs(e.deltaX) > 4) {
      if (typeof window.__curvoMockWheel === 'function') {
        e.preventDefault();
        window.__curvoMockWheel(e.deltaX, Date.now());
      }
      return;
    }

    if (lbOpen) return;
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
    var lb = doc.getElementById('mock-lightbox') || doc.getElementById('lightbox');
    if (lb && lb.classList.contains('is-open')) return;
    if (!isDesktop()) return;
    if (e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === 'ArrowRight') {
      e.preventDefault(); go(cur + 1);
    } else if (e.key === 'ArrowUp' || e.key === 'PageUp' || e.key === 'ArrowLeft') {
      e.preventDefault(); go(cur - 1);
    } else if (e.key === 'Home') {
      e.preventDefault(); go(0);
    } else if (e.key === 'End') {
      e.preventDefault(); go(total - 1);
    }
  });

  var initIdx = 0;
  var hm = location.hash && location.hash.match(/^#(?:s|slide)-(\d+)$/i);
  if (hm) initIdx = Math.max(0, parseInt(hm[1], 10) - 1);
  go(initIdx);

  /* ========================================================================
     REGRA 5: CONVERSOR UNIVERSAL DE DOWNLOAD (ARMAZENA WEBP, BAIXA PNG/JPG)
     Intercepta qualquer <a download> ou [data-download] em WebP e converte
     automaticamente via <canvas> para PNG (padrao) ou JPG (data-format="jpg").
     ======================================================================== */
  function curvoDownloadUniversal(src, filename, format) {
    var fmt = (format || (/\.(jpe?g)$/i.test(filename || '') ? 'jpg' : 'png')).toLowerCase();
    var mime = fmt === 'jpg' || fmt === 'jpeg' ? 'image/jpeg' : 'image/png';
    var ext = mime === 'image/jpeg' ? '.jpg' : '.png';
    var outName = (filename || 'curvo-asset').replace(/\.webp$/i, ext);
    if (!/\.(png|jpe?g|svg|zip|pdf)$/i.test(outName)) outName += ext;

    var img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = function () {
      var canvas = doc.createElement('canvas');
      canvas.width = img.naturalWidth || img.width || 1080;
      canvas.height = img.naturalHeight || img.height || 1080;
      var ctx = canvas.getContext('2d');
      if (mime === 'image/jpeg') {
        ctx.fillStyle = '#F6F6F4';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
      }
      ctx.drawImage(img, 0, 0);
      canvas.toBlob(function (blob) {
        if (!blob) return;
        var url = URL.createObjectURL(blob);
        var a = doc.createElement('a');
        a.href = url;
        a.download = outName;
        doc.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 2500);
      }, mime, 0.95);
    };
    img.src = src;
  }
  window.curvoDownloadUniversal = curvoDownloadUniversal;

  doc.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[download], [data-download-webp]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || a.getAttribute('data-download-webp') || '';
    var dl = a.getAttribute('download') || a.getAttribute('data-filename') || '';
    var isWebp = /\.webp(\?.*)?$/i.test(href) || /^data:image\/webp/i.test(href) || /\.webp$/i.test(dl);
    if (!isWebp) return;
    e.preventDefault();
    var fmt = a.getAttribute('data-format') || a.getAttribute('data-download-format') || (/\.(jpe?g)$/i.test(dl) ? 'jpg' : 'png');
    curvoDownloadUniversal(href, dl || 'curvo-asset.' + fmt, fmt);
  }, true);

  /* ========================================================================
     4. CURSOR ADAPTATIVO DA MARCA (.curvo-cursor + .curvo-cursor--light)
     Sem mix-blend-mode: usa classe explicita .curvo-cursor--light sincronizada
     com a lamina ativa (.slide--dark, .slide--forest, .is-dark) e hover escuro.
     ======================================================================== */
  (function initCurvoCursor() {
    if (window.__curvoCursorInit) return;
    if (!window.matchMedia || !window.matchMedia('(pointer: fine)').matches) return;
    if (reduce) return;
    window.__curvoCursorInit = true;

    var dot = doc.querySelector('.curvo-cursor');
    if (!dot) {
      dot = doc.createElement('div');
      dot.className = 'curvo-cursor';
      dot.setAttribute('aria-hidden', 'true');
      doc.body.appendChild(dot);
    }

    var cx = -100, cy = -100, tx = -100, ty = -100;
    var scale = 1, shakeBoost = 0, isHover = false, isDown = false, visible = false;
    var lastX = 0, lastY = 0, lastT = 0, lastDx = 0, flips = 0, lastCheck = 0;

    function parseBg(str) {
      if (!str || str === 'transparent') return null;
      var m = str.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
      if (!m) return null;
      var a = m[4] !== undefined ? parseFloat(m[4]) : 1;
      if (a < 0.22) return null;
      return [parseInt(m[1], 10), parseInt(m[2], 10), parseInt(m[3], 10)];
    }

    function isActiveSlideDark() {
      var act = doc.querySelector('.slide.is-active');
      if (act) {
        if (act.classList.contains('slide--dark') || act.classList.contains('slide--forest') || act.classList.contains('is-dark') || act.getAttribute('data-theme') === 'dark') {
          return true;
        }
        return false;
      }
      return doc.documentElement.classList.contains('is-dark-stage') || doc.body.classList.contains('is-dark-stage');
    }

    function isPointOverDark(x, y) {
      if (x < 0 || y < 0) return isActiveSlideDark();
      var el = doc.elementFromPoint(x, y);
      var curEl = el;
      while (curEl && curEl !== doc.documentElement) {
        if (curEl.classList && (curEl.classList.contains('slide--dark') || curEl.classList.contains('slide--forest') || curEl.classList.contains('is-dark') || curEl.classList.contains('is-dark-preview') || curEl.classList.contains('strat-dna-bar') || curEl.classList.contains('matriz-mat-card--dark'))) {
          return true;
        }
        var bg = parseBg(window.getComputedStyle(curEl).backgroundColor);
        if (bg) {
          var lum = (0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]) / 255;
          return lum < 0.45;
        }
        curEl = curEl.parentElement;
      }
      return isActiveSlideDark();
    }

    function syncCursorTheme(forceDark) {
      var useLight = typeof forceDark === 'boolean' ? forceDark : isPointOverDark(tx, ty);
      dot.classList.toggle('curvo-cursor--light', !!useLight);
    }
    window.__curvoSyncCursorTheme = syncCursorTheme;
    syncCursorTheme(isActiveSlideDark());

    window.addEventListener('pointermove', function (e) {
      if (e.pointerType && e.pointerType !== 'mouse' && e.pointerType !== 'pen') return;
      var now = performance.now();
      if (!visible) {
        visible = true;
        cx = e.clientX; cy = e.clientY;
        doc.documentElement.classList.add('has-curvo-cursor');
        dot.classList.add('is-visible');
      }
      tx = e.clientX; ty = e.clientY;

      var dt = Math.max(8, now - lastT);
      var dx = tx - lastX, dy = ty - lastY;
      var speed = Math.hypot(dx, dy) / dt;
      if ((dx > 4 && lastDx < -4) || (dx < -4 && lastDx > 4)) flips = Math.min(8, flips + 2);
      if (speed > 1.35) {
        shakeBoost = Math.min(2.35, shakeBoost + (speed - 1.1) * 0.24 + flips * 0.12);
      }
      lastX = tx; lastY = ty; lastT = now; lastDx = dx;

      var tgt = e.target;
      isHover = !!(tgt && tgt.closest && tgt.closest('a, button, input, select, textarea, [role="button"], .swatch, .toc-item'));

      if (now - lastCheck > 45) {
        lastCheck = now;
        syncCursorTheme();
      }
    }, { passive: true });

    window.addEventListener('pointerdown', function () { isDown = true; }, { passive: true });
    window.addEventListener('pointerup', function () { isDown = false; }, { passive: true });
    doc.addEventListener('mouseleave', function () {
      visible = false;
      dot.classList.remove('is-visible');
      doc.documentElement.classList.remove('has-curvo-cursor');
    });

    function tick() {
      cx += (tx - cx) * 0.34;
      cy += (ty - cy) * 0.34;
      shakeBoost *= 0.90;
      flips *= 0.92;
      if (shakeBoost < 0.01) shakeBoost = 0;
      var targetScale = (isHover ? 1.62 : 1.0) + shakeBoost;
      if (isDown) targetScale *= 0.84;
      scale += (targetScale - scale) * 0.22;
      var tf = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0) scale(' + scale.toFixed(3) + ')';
      dot.style.webkitTransform = tf;
      dot.style.transform = tf;
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  })();
})();
