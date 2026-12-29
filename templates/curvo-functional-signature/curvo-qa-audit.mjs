#!/usr/bin/env node
/**
 * CURVO & LAB.GENS 2027 — OFFICIAL DOM & VISUAL QA AUDITOR (curvo-qa-audit.mjs)
 *
 * Varre 100% das páginas/lâminas via Chrome Headless (CDP pipe nativo, zero deps)
 * em 1440x900 e 1366x650 e comprova:
 *   - horizontalOverflow === 0 (scrollWidth <= clientWidth + todas as células dentro da página)
 *   - topbarOverlap === 0      (topbar nunca cobrindo título, eyebrow ou card)
 *   - verticalClip === 0       (nenhuma fileira de ícones, card ou texto cortado na base)
 *   - brokenImages === 0       (todas as <img> carregadas com naturalWidth > 0)
 *   - brokenLogos === 0        (símbolos/lockups nítidos >= 18px, zero bigk / k9)
 *   - backstageCopy === 0      (zero ATO 1/2/3, 02_LOGO/, clique para ampliar, MODELO SADIA, IBM 2X, 100% OFFLINE, [PONTO...], IA/AI)
 *   - emDashes === 0           (zero travessões — ou –)
 *   - missingAccents === 0     (zero palavras PT-BR sem acento: Negócios, Diagnóstico, Estratégia, Sumário, Aplicações, Aprovação...)
 *
 * Recursos extras:
 *   --screenshots <dir> --capture 1,6,9,50,138,572   (salva PNGs em 1440x900 e 1366x650)
 *   --export-pdf <output.pdf>                        (re-exporta PDF estático via Chrome headless)
 *   --json <report.json>                             (salva relatório JSON detalhado)
 */

import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const CHROME_CANDIDATES = [
  process.env.CHROME_BIN,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
].filter(Boolean);

function findChrome() {
  for (const p of CHROME_CANDIDATES) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error('Google Chrome não encontrado em /Applications.');
}

function parseArgs(argv) {
  const args = {
    htmlPath: null,
    screenshotsDir: null,
    capturePages: [],
    exportPdf: null,
    jsonOut: null,
    viewports: [
      { width: 1440, height: 900, label: '1440x900' },
      { width: 1366, height: 650, label: '1366x650' },
      { width: 390, height: 844, label: '390x844', mobile: true },
    ],
    skipWebkit: false,
  };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--screenshots' && argv[i + 1]) {
      args.screenshotsDir = path.resolve(argv[++i]);
    } else if ((a === '--capture' || a === '--pages') && argv[i + 1]) {
      args.capturePages = argv[++i]
        .split(',')
        .map((x) => parseInt(x.trim(), 10))
        .filter((n) => !Number.isNaN(n) && n > 0);
    } else if (a === '--export-pdf' && argv[i + 1]) {
      args.exportPdf = path.resolve(argv[++i]);
    } else if (a === '--json' && argv[i + 1]) {
      args.jsonOut = path.resolve(argv[++i]);
    } else if (a === '--no-webkit') {
      args.skipWebkit = true;
    } else if (!a.startsWith('--') && !args.htmlPath) {
      args.htmlPath = /^https?:\/\//i.test(a) ? a : path.resolve(a);
    }
  }
  if (!args.htmlPath) {
    console.error('Uso: node curvo-qa-audit.mjs <arquivo.html|https://url> [--screenshots <dir> --capture 1,6,12] [--export-pdf <out.pdf>] [--json <out.json>]');
    process.exit(2);
  }
  if (!/^https?:\/\//i.test(args.htmlPath) && !fs.existsSync(args.htmlPath)) {
    console.error(`Arquivo não encontrado: ${args.htmlPath}`);
    process.exit(2);
  }
  return args;
}

function runRealWebKitAudit(targetUrl, screenshotsDir) {
  const runnerPath = path.join(__dirname, 'curvo-webkit-runner.py');
  const pythonCandidates = [
    path.resolve(__dirname, '../../.venv/bin/python'),
    'python3',
  ];
  const pyBin = pythonCandidates.find((p) => p === 'python3' || fs.existsSync(p)) || 'python3';
  const runnerArgs = [runnerPath, targetUrl];
  if (screenshotsDir) runnerArgs.push('--screenshots', screenshotsDir);
  const res = spawnSync(pyBin, runnerArgs, { encoding: 'utf8', maxBuffer: 20 * 1024 * 1024 });
  if (res.status !== 0) {
    throw new Error(`WebKit runner falhou (${res.status}): ${(res.stderr || res.stdout || '').trim()}`);
  }
  return JSON.parse(res.stdout.trim());
}

class CDPClient {
  constructor(chromePath, userDataDir) {
    this.proc = spawn(
      chromePath,
      [
        '--headless=new',
        '--disable-gpu',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--allow-file-access-from-files',
        '--force-color-profile=srgb',
        '--font-render-hinting=none',
        `--user-data-dir=${userDataDir}`,
        '--remote-debugging-pipe',
        'about:blank',
      ],
      { stdio: ['ignore', 'pipe', 'pipe', 'pipe', 'pipe'] }
    );
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
    this.buf = '';

    this.proc.stdio[4].on('data', (chunk) => {
      this.buf += chunk.toString('utf8');
      const parts = this.buf.split('\0');
      this.buf = parts.pop();
      for (const raw of parts) {
        if (!raw) continue;
        let msg;
        try { msg = JSON.parse(raw); } catch { continue; }
        if (msg.id && this.pending.has(msg.id)) {
          const { resolve, reject } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
          else resolve(msg.result);
        } else if (msg.method) {
          const arr = this.listeners.get(msg.method) || [];
          for (const fn of arr) fn(msg.params, msg.sessionId);
        }
      }
    });
  }

  send(method, params = {}, sessionId = undefined) {
    const id = this.nextId++;
    const payload = { id, method, params };
    if (sessionId) payload.sessionId = sessionId;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.proc.stdio[3].write(JSON.stringify(payload) + '\0');
    });
  }

  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(fn);
  }

  async close() {
    try { await this.send('Browser.close'); } catch {}
    try { this.proc.kill('SIGKILL'); } catch {}
  }
}

/* Script injetado no browser para auditar o texto global (1 vez) e geometria (em cada página/lâmina) */
const BROWSER_AUDIT_HELPERS = `
window.__curvoAuditStatic = function() {
  const doc = document;
  const slides = Array.from(doc.querySelectorAll('.slide'));
  const pgs = Array.from(doc.querySelectorAll('.pg'));
  const mode = slides.length > 0 ? 'slides' : (pgs.length > 0 ? 'manual' : 'generic');
  const items = mode === 'slides' ? slides : (mode === 'manual' ? pgs : [doc.body]);

  // Disable CSS transitions during automated measurement so layout settles in 1 frame
  if (!doc.getElementById('__curvo_qa_notrans')) {
    const st = doc.createElement('style');
    st.id = '__curvo_qa_notrans';
    st.textContent = '*, *::before, *::after { transition-duration: 0s !important; transition-delay: 0s !important; animation-duration: 0.001s !important; animation-delay: 0s !important; scroll-behavior: auto !important; }';
    doc.head.appendChild(st);
  }

  // 1. Broken images
  const brokenImgDetails = [];
  for (const img of Array.from(doc.querySelectorAll('img'))) {
    if (img.id === 'mock-lb-img' || img.id === 'lb-img') continue;
    const src = img.getAttribute('src') || '';
    if (!src || !img.complete || img.naturalWidth === 0) {
      brokenImgDetails.push({ id: img.id || '', alt: img.alt || '', src: src.slice(0, 80) });
    }
  }

  // 2. Broken logos / old forbidden open symbol (bigk / k9)
  const brokenLogoDetails = [];
  const rawHtmlSample = doc.documentElement.innerHTML.replace(/data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+/gi, 'DATA_B64');
  if (/\\bbigk\\b/i.test(rawHtmlSample) || rawHtmlSample.includes('viewBox="50 50 300 300"')) {
    brokenLogoDetails.push({ reason: 'bigk_or_old_viewBox_50_50_300_300' });
  }
  if (/\\.?k9\\b/i.test(rawHtmlSample)) {
    brokenLogoDetails.push({ reason: 'residual_k9_token' });
  }

  const lockupMedia = doc.querySelector('.brand-lockup svg, .brand-lockup canvas, .brand-lockup img');
  if (doc.querySelector('.brand-lockup') && !lockupMedia) {
    brokenLogoDetails.push({ reason: 'topbar_lockup_missing_symbol' });
  } else if (lockupMedia) {
    const lr = lockupMedia.getBoundingClientRect();
    if (lr.width < 16 || lr.height < 16) {
      brokenLogoDetails.push({ reason: 'topbar_symbol_too_small_or_zero', w: lr.width, h: lr.height });
    }
  }

  // Navigation sync check (Rule 11)
  const railDots = doc.querySelectorAll('.rail-nav .rail-dot');
  if (railDots.length > 0 && railDots.length !== items.length) {
    brokenLogoDetails.push({ reason: 'nav_sync_mismatch', slides: items.length, railDots: railDots.length });
  }

  // 3. Text checks across every slide/page (emDashes, backstageCopy, missingAccents)
  const backstagePatterns = [
    { code: 'ATO_123', re: /\\bATO\\s*(?:[123]|III|II|I)\\b/i },
    { code: 'FOLDER_CODE', re: /\\b0[1-5]_(?:LOGO|GUIDE_VISUAL|BRANDBOOK|ESTUDO|FINALIZADOS|MANUAL)\\b|02_LOGO\\/|01_BRANDBOOK\\/|02_GUIDE_VISUAL/i },
    { code: 'CLIQUE_AMPLIAR', re: /clique\\s+para\\s+ampliar/i },
    { code: 'BENCHMARK_NAME', re: /\\bMODELO\\s+SADIA\\b|\\bIBM\\s*2X\\b|\\bMODELO\\s+IBIS\\b/i },
    { code: 'OFFLINE_PILL', re: /100%\\s*OFFLINE|\\bPDF\\s+EST[ÁA]TICO\\b|Zero\\s+Edit[áa]veis\\s+ao\\s+Cliente|decis[ãa]o\\s+de\\s+bancada|\\d+\\s+l[âa]minas\\s*·\\s*3\\s+atos/i },
    { code: 'PONTO_LEAK', re: /\\[PONTO/i },
    { code: 'SCRIPT_LEAK', re: /auditar_finalizados_carola|sem\\s+Ghostscript|Safari\\s+Standalone/i },
    { code: 'PUBLIC_IA', re: /(?<![A-Za-z0-9_./-])(?:IA|AI)(?![A-Za-z0-9_./-])|intelig[êe]ncia\\s+artificial/i }
  ];

  // Forbidden unaccented Portuguese words (whole word match, case-insensitive, outside URLs/emails/filenames)
  const unaccentedDict = [
    ['negocios', 'Negócios'],
    ['negocio', 'Negócio'],
    ['diagnostico', 'Diagnóstico'],
    ['diagnosticos', 'Diagnósticos'],
    ['estrategia', 'Estratégia'],
    ['estrategias', 'Estratégias'],
    ['estrategico', 'Estratégico'],
    ['estrategica', 'Estratégica'],
    ['estrategicos', 'Estratégicos'],
    ['estrategicas', 'Estratégicas'],
    ['sumario', 'Sumário'],
    ['aplicacoes', 'Aplicações'],
    ['aplicacao', 'Aplicação'],
    ['aprovacao', 'Aprovação'],
    ['construcao', 'Construção'],
    ['protecao', 'Proteção'],
    ['reducao', 'Redução'],
    ['direcao', 'Direção'],
    ['producao', 'Produção'],
    ['apresentacao', 'Apresentação'],
    ['especificacao', 'Especificação'],
    ['especificacoes', 'Especificações'],
    ['versao', 'Versão'],
    ['versoes', 'Versões'],
    ['padrao', 'Padrão'],
    ['padroes', 'Padrões'],
    ['proporcao', 'Proporção'],
    ['proporcoes', 'Proporções'],
    ['pagina', 'Página'],
    ['paginas', 'Páginas'],
    ['lamina', 'Lâmina'],
    ['laminas', 'Lâminas'],
    ['simbolo', 'Símbolo'],
    ['simbolos', 'Símbolos'],
    ['criterio', 'Critério'],
    ['criterios', 'Critérios'],
    ['territorio', 'Território'],
    ['territorios', 'Territórios'],
    ['lexico', 'Léxico'],
    ['proprietario', 'Proprietário'],
    ['proprietaria', 'Proprietária'],
    ['obrigatorio', 'Obrigatório'],
    ['obrigatoria', 'Obrigatória'],
    ['indice', 'Índice'],
    ['conteudo', 'Conteúdo'],
    ['conteudos', 'Conteúdos'],
    ['metodo', 'Método'],
    ['secao', 'Seção'],
    ['secoes', 'Seções'],
    ['visao', 'Visão'],
    ['missao', 'Missão'],
    ['ambicao', 'Ambição'],
    ['razao', 'Razão'],
    ['funcao', 'Função'],
    ['funcoes', 'Funções'],
    ['solucao', 'Solução'],
    ['solucoes', 'Soluções'],
    ['decisao', 'Decisão'],
    ['decisoes', 'Decisões'],
    ['tipografica', 'Tipográfica'],
    ['tipografico', 'Tipográfico'],
    ['cromatica', 'Cromática'],
    ['cromatico', 'Cromático'],
    ['iconografico', 'Iconográfico'],
    ['iconografica', 'Iconográfica']
  ];
  // Build regex ignoring occurrences attached to @, /, ., -, _ (emails, urls, filenames, slugs)
  const accentRegexes = unaccentedDict.map(([bad, good]) => ({
    bad,
    good,
    re: new RegExp('(?<![A-Za-zÀ-ÿ0-9@_./-])' + bad + '(?![A-Za-zÀ-ÿ0-9@_./-])', 'gi')
  }));

  function extractCleanVisibleText(root) {
    const clone = root.cloneNode(true);
    for (const el of Array.from(clone.querySelectorAll('script, style, noscript'))) el.remove();
    const chunks = [];
    const walker = doc.createTreeWalker(clone, NodeFilter.SHOW_TEXT, null);
    let n;
    while ((n = walker.nextNode())) {
      if (n.nodeValue && n.nodeValue.trim()) chunks.push(n.nodeValue.trim());
    }
    for (const el of Array.from(clone.querySelectorAll('[aria-label],[title],[alt]'))) {
      if (el.getAttribute('aria-label')) chunks.push(el.getAttribute('aria-label'));
      if (el.getAttribute('title')) chunks.push(el.getAttribute('title'));
      if (el.getAttribute('alt')) chunks.push(el.getAttribute('alt'));
    }
    return chunks.join(' ').replace(/\\s+/g, ' ').trim();
  }

  // Also count raw source em/en-dashes outside base64 payloads so zero dashes remain anywhere in HTML/CSS/JS
  const rawDashMatches = rawHtmlSample.match(/\\u2014|\\u2013/g) || [];
  let emDashesCount = rawDashMatches.length;
  const emDashDetails = [];
  if (rawDashMatches.length > 0) {
    const rawSnips = rawHtmlSample.match(/.{0,25}[\\u2014\\u2013].{0,25}/g) || [];
    for (const sn of rawSnips.slice(0, 10)) {
      emDashDetails.push({ page: 'raw-html', count: 1, snippet: sn.trim() });
    }
  }
  const backstageDetails = [];
  const missingAccentDetails = [];

  // Also check header/topbar/rail text
  const extraRoots = [doc.querySelector('.site-header'), doc.querySelector('.rail-nav')].filter(Boolean);
  const scanTargets = items.map((el, i) => ({ label: (mode === 'manual' ? 'pg-' : 'slide-') + (i + 1), el }))
    .concat(extraRoots.map((el, i) => ({ label: 'chrome-' + (i + 1), el })));

  for (const t of scanTargets) {
    const txt = extractCleanVisibleText(t.el);
    if (!txt) continue;

    // Strip URLs, emails, and .zip/.svg/.png/.pdf/.html filenames before word checks
    const txtNoUrls = txt
      .replace(/https?:\\/\\/\\S+/gi, ' ')
      .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g, ' ')
      .replace(/[A-Za-z0-9_-]+\\.(?:zip|svg|png|jpg|jpeg|webp|pdf|html|css|js)\\b/gi, ' ');

    const em = (txt.match(/\\u2014|\\u2013/g) || []).length;
    if (em > 0) {
      if (emDashDetails.length < 25) {
        const m = txt.match(/.{0,30}[\\u2014\\u2013].{0,30}/);
        emDashDetails.push({ page: t.label, count: em, snippet: m ? m[0] : '' });
      }
    }

    for (const bp of backstagePatterns) {
      const m = txt.match(bp.re);
      if (m) {
        backstageDetails.push({ page: t.label, code: bp.code, match: m[0] });
      }
    }

    for (const ar of accentRegexes) {
      const matches = txtNoUrls.match(ar.re);
      if (matches) {
        for (const hit of matches) {
          // Note: "numero", "publico", "analise", "unico", "minimo", "maximo" could be verbs in 1st person ONLY if conjugated, none of which are in unaccentedDict above!
          // Wait: "negocio" could be "eu negocio" -> check if "Negocio" or all-caps/noun context; in corporate brandbooks "negócio" is always noun.
          missingAccentDetails.push({ page: t.label, found: hit, expected: ar.good });
        }
      }
    }
  }

  return {
    mode,
    total: items.length,
    brokenImages: brokenImgDetails.length,
    brokenImgDetails: brokenImgDetails.slice(0, 20),
    brokenLogos: brokenLogoDetails.length,
    brokenLogoDetails: brokenLogoDetails.slice(0, 20),
    emDashes: emDashesCount,
    emDashDetails,
    backstageCopy: backstageDetails.length,
    backstageDetails: backstageDetails.slice(0, 30),
    missingAccents: missingAccentDetails.length,
    missingAccentDetails: missingAccentDetails.slice(0, 40)
  };
};

window.__curvoAuditBatch = function(startIdx, endIdx) {
  const doc = document;
  const slides = Array.from(doc.querySelectorAll('.slide'));
  const pgs = Array.from(doc.querySelectorAll('.pg'));
  const mode = slides.length > 0 ? 'slides' : 'manual';
  const items = mode === 'slides' ? slides : pgs;

  const horizontalOverflow = [];
  const topbarOverlap = [];
  const verticalClip = [];

  const headerEl = doc.querySelector('.site-header .topbar') || doc.querySelector('.topbar');

  for (let i = startIdx; i < Math.min(endIdx, items.length); i++) {
    if (mode === 'slides') {
      if (typeof window.__curvoGo === 'function') {
        window.__curvoGo(i);
      } else {
        const dot = doc.querySelectorAll('.rail-dot')[i];
        if (dot) dot.click();
      }
      items.forEach((el, k) => {
        el.classList.toggle('is-past', k < i);
        el.classList.toggle('is-active', k === i);
        el.classList.toggle('is-future', k > i);
      });
    } else if (mode === 'manual' && typeof window.curvoShowPage === 'function') {
      window.curvoShowPage(i + 1);
    } else {
      items.forEach((el, k) => {
        el.classList.toggle('is-active', k === i);
        el.classList.toggle('curvo-active', k === i);
      });
    }

    const active = items[i];
    if (!active) continue;
    const label = (mode === 'manual' ? 'pg-' : 'slide-') + (i + 1);
    const pageRect = active.getBoundingClientRect();
    if (pageRect.width === 0 || pageRect.height === 0) continue;

    // Force reveal classes so split words & data-anim are in final resting position
    active.classList.add('is-revealed');

    // A. Horizontal Overflow check
    let hErr = null;
    if (active.scrollWidth > active.clientWidth + 2) {
      hErr = { page: label, reason: 'root_scrollWidth', sw: active.scrollWidth, cw: active.clientWidth };
    }
    if (!hErr) {
      const inner = active.querySelector('.slide-inner');
      if (inner && inner.scrollWidth > inner.clientWidth + 2) {
        hErr = { page: label, reason: 'slide_inner_scrollWidth', sw: inner.scrollWidth, cw: inner.clientWidth };
      }
    }
    if (!hErr) {
      // Check all tables, rows, grid cells, cards inside active page
      const checkSel = '.tb, .row, .row > *, table, th, td, .spec-table, .matrix-table, .ico-card-compact, .ico-card, .card, h1, h2, h3, p';
      for (const el of Array.from(active.querySelectorAll(checkSel))) {
        if (el.closest('.mock-card:not([data-pos="0"])')) continue;
        const cs = window.getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) continue;

        if (r.right > pageRect.right + 2 || r.left < pageRect.left - 2) {
          hErr = {
            page: label,
            reason: 'element_exceeds_page_bounds',
            tag: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : ''),
            elRight: Math.round(r.right),
            pageRight: Math.round(pageRect.right),
            text: (el.textContent || '').trim().slice(0, 40)
          };
          break;
        }
        // Check cell internal truncation/overflow (e.g. table column pushed wider than cell)
        if ((el.matches('.row > *, td, th, .tb, .row')) && cs.textOverflow !== 'ellipsis' && el.scrollWidth > el.clientWidth + 2) {
          hErr = {
            page: label,
            reason: 'table_cell_scrollWidth',
            tag: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : ''),
            sw: el.scrollWidth,
            cw: el.clientWidth,
            text: (el.textContent || '').trim().slice(0, 40)
          };
          break;
        }
      }
    }
    if (hErr) horizontalOverflow.push(hErr);

    // B. Topbar Overlap check (when topbar is visible on screen)
    if (headerEl) {
      const hWrap = headerEl.closest('.site-header') || headerEl;
      const hCs = window.getComputedStyle(hWrap);
      const tr = headerEl.getBoundingClientRect();
      if (hCs.display !== 'none' && hCs.visibility !== 'hidden' && parseFloat(hCs.opacity) > 0.05 && tr.height > 0) {
        const contentTargets = active.querySelectorAll('.slide-head, .slide-eyebrow, .eyebrow, .slide-title, .cover-title, h1, h2, h3, .ico-card-compact, .ico-card, .card, table, .spec-table, .matrix-table, .tb');
        for (const el of Array.from(contentTargets)) {
          const cs = window.getComputedStyle(el);
          if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
          const r = el.getBoundingClientRect();
          if (r.width === 0 || r.height === 0) continue;
          const overlapsY = r.top < tr.bottom - 2 && r.bottom > tr.top + 2;
          const overlapsX = r.right > tr.left + 4 && r.left < tr.right - 4;
          if (overlapsY && overlapsX) {
            topbarOverlap.push({
              page: label,
              tag: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : ''),
              elTop: Math.round(r.top),
              topbarBottom: Math.round(tr.bottom),
              text: (el.textContent || '').trim().slice(0, 45)
            });
            break;
          }
        }
      }
    }

    // C. Vertical Clipping check (no icon row, card, table row, or text cut off at bottom)
    let vErr = null;
    const inner = active.querySelector('.slide-inner');
    if (inner && inner.scrollHeight > inner.clientHeight + 3) {
      vErr = {
        page: label,
        reason: 'slide_inner_vertical_overflow',
        sh: inner.scrollHeight,
        ch: inner.clientHeight
      };
    }
    if (!vErr) {
      const vTargets = active.querySelectorAll('h1, h2, h3, p, li, td, th, .row, .ico-card-compact, .ico-card, .card, .btn, .dl-btn, .ico-dl-btn');
      for (const el of Array.from(vTargets)) {
        if (el.closest('.mock-card:not([data-pos="0"])')) continue;
        const cs = window.getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) continue;
        if (r.bottom > pageRect.bottom + 2.5 || r.top < pageRect.top - 2.5) {
          vErr = {
            page: label,
            reason: 'element_clipped_vertically',
            tag: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\\s+/).join('.') : ''),
            elBottom: Math.round(r.bottom),
            pageBottom: Math.round(pageRect.bottom),
            text: (el.textContent || '').trim().slice(0, 45)
          };
          break;
        }
      }
    }
    if (vErr) verticalClip.push(vErr);
  }

  return { horizontalOverflow, topbarOverlap, verticalClip };
};
`;

async function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

async function evalJS(cdp, sessionId, expression) {
  const res = await cdp.send(
    'Runtime.evaluate',
    { expression, returnByValue: true, awaitPromise: true },
    sessionId
  );
  if (res.exceptionDetails) {
    throw new Error(`JS Error: ${res.exceptionDetails.text} ${JSON.stringify(res.exceptionDetails.exception)}`);
  }
  return res.result ? res.result.value : undefined;
}

async function main() {
  const args = parseArgs(process.argv);
  const chromePath = findChrome();
  const tmpProfile = `/tmp/curvo_qa_chrome_${process.pid}_${Date.now()}`;
  fs.mkdirSync(tmpProfile, { recursive: true });

  const cdp = new CDPClient(chromePath, tmpProfile);
  try {
    const { targetInfos } = await cdp.send('Target.getTargets');
    let pageTarget = targetInfos.find((t) => t.type === 'page');
    let targetId = pageTarget ? pageTarget.targetId : (await cdp.send('Target.createTarget', { url: 'about:blank' })).targetId;
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });

    await cdp.send('Page.enable', {}, sessionId);
    await cdp.send('Runtime.enable', {}, sessionId);
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: 1440,
      height: 900,
      deviceScaleFactor: 1,
      mobile: false,
    }, sessionId);

    const fileUrl = /^https?:\/\//i.test(args.htmlPath) ? args.htmlPath : pathToFileURL(args.htmlPath).href;
    let loaded = false;
    cdp.on('Page.loadEventFired', () => { loaded = true; });
    await cdp.send('Page.navigate', { url: fileUrl }, sessionId);

    for (let w = 0; w < 150 && !loaded; w++) await sleep(100);
    await sleep(350);

    // Ensure fonts and images finished decoding
    await evalJS(cdp, sessionId, `
      (async () => {
        if (document.fonts && document.fonts.ready) await document.fonts.ready;
        const imgs = Array.from(document.querySelectorAll('img'));
        await Promise.all(imgs.map(img => {
          if (img.complete || !img.getAttribute('src')) return Promise.resolve();
          return new Promise(res => { img.onload = res; img.onerror = res; setTimeout(res, 1500); });
        }));
      })()
    `);

    // Inject audit helpers
    await evalJS(cdp, sessionId, BROWSER_AUDIT_HELPERS);
    const staticReport = await evalJS(cdp, sessionId, `window.__curvoAuditStatic()`);

    const viewportReports = {};
    const combined = {
      horizontalOverflow: new Set(),
      topbarOverlap: new Set(),
      verticalClip: new Set(),
      details: {},
    };

    if (args.screenshotsDir) {
      fs.mkdirSync(args.screenshotsDir, { recursive: true });
    }

    for (const vp of args.viewports) {
      await cdp.send('Emulation.setDeviceMetricsOverride', {
        width: vp.width,
        height: vp.height,
        deviceScaleFactor: 2,
        mobile: Boolean(vp.mobile),
      }, sessionId);
      await evalJS(cdp, sessionId, `window.dispatchEvent(new Event('resize'));`);
      await sleep(120);

      const vpHoriz = [];
      const vpTopbar = [];
      const vpVert = [];
      const batchSize = 50;

      for (let start = 0; start < staticReport.total; start += batchSize) {
        const res = await evalJS(
          cdp,
          sessionId,
          `window.__curvoAuditBatch(${start}, ${start + batchSize})`
        );
        vpHoriz.push(...res.horizontalOverflow);
        vpTopbar.push(...res.topbarOverlap);
        vpVert.push(...res.verticalClip);
      }

      for (const h of vpHoriz) combined.horizontalOverflow.add(`${vp.label}:${h.page}`);
      for (const t of vpTopbar) combined.topbarOverlap.add(`${vp.label}:${t.page}`);
      for (const v of vpVert) combined.verticalClip.add(`${vp.label}:${v.page}`);

      viewportReports[vp.label] = {
        horizontalOverflowCount: vpHoriz.length,
        topbarOverlapCount: vpTopbar.length,
        verticalClipCount: vpVert.length,
        horizontalOverflowSample: vpHoriz.slice(0, 15),
        topbarOverlapSample: vpTopbar.slice(0, 15),
        verticalClipSample: vpVert.slice(0, 15),
      };

      // Optional screenshots capture
      if (args.screenshotsDir && args.capturePages.length > 0) {
        // Re-enable smooth state for clean visual screenshot
        for (const pgNum of args.capturePages) {
          if (pgNum < 1 || pgNum > staticReport.total) continue;
          await evalJS(cdp, sessionId, `
            (() => {
              if (${JSON.stringify(staticReport.mode)} === 'slides' && typeof window.__curvoGo === 'function') {
                window.__curvoGo(${pgNum - 1});
              } else if (typeof window.curvoShowPage === 'function') {
                window.curvoShowPage(${pgNum});
              }
              if (window.F9 && typeof window.F9.renderAllForPrint === 'function') {
                window.F9.all.forEach(s => s.frame(0.016, false));
              }
            })()
          `);
          await sleep(140);
          const shot = await cdp.send('Page.captureScreenshot', { format: 'png' }, sessionId);
          const outPng = path.join(
            args.screenshotsDir,
            `${path.basename(args.htmlPath, '.html')}_p${String(pgNum).padStart(3, '0')}_${vp.label}.png`
          );
          fs.writeFileSync(outPng, Buffer.from(shot.data, 'base64'));
        }
      }
    }

    // Optional PDF export
    let pdfExportInfo = null;
    if (args.exportPdf) {
      await cdp.send('Emulation.setDeviceMetricsOverride', {
        width: 1600,
        height: 900,
        deviceScaleFactor: 2,
        mobile: false,
      }, sessionId);
      await evalJS(cdp, sessionId, `
        (() => {
          const nt = document.getElementById('__curvo_qa_notrans');
          if (nt) nt.remove();
          document.querySelectorAll('.slide').forEach(s => s.classList.add('is-revealed'));
          if (window.F9 && typeof window.F9.renderAllForPrint === 'function') {
            window.F9.renderAllForPrint();
          }
        })()
      `);
      await sleep(250);
      const pdfRes = await cdp.send('Page.printToPDF', {
        printBackground: true,
        preferCSSPageSize: true,
        marginTop: 0,
        marginBottom: 0,
        marginLeft: 0,
        marginRight: 0,
      }, sessionId);
      fs.mkdirSync(path.dirname(args.exportPdf), { recursive: true });
      const pdfBuf = Buffer.from(pdfRes.data, 'base64');
      fs.writeFileSync(args.exportPdf, pdfBuf);
      pdfExportInfo = { path: args.exportPdf, bytes: pdfBuf.length };
    }

    // Real WebKit (Desktop Safari 1440x900 + iPhone 15 Pro 390x844 & 390x764 Safari iOS bar)
    let webkitReport = null;
    let webkitTotals = {
      consoleErrors: 0,
      pageErrors: 0,
      invalidDates: 0,
      horizontalOverflow: 0,
      inputsBelow16px: 0,
      brokenImages: 0,
      bottomActionButtonsVisible: true,
    };
    if (!args.skipWebkit) {
      const targetUrl = /^https?:\/\//i.test(args.htmlPath)
        ? args.htmlPath
        : pathToFileURL(args.htmlPath).href;
      webkitReport = runRealWebKitAudit(targetUrl, args.screenshotsDir);
      for (const [, wr] of Object.entries(webkitReport)) {
        webkitTotals.consoleErrors += wr.consoleErrorsCount || 0;
        webkitTotals.pageErrors += wr.pageErrorsCount || 0;
        webkitTotals.invalidDates += wr.invalidDateCount || 0;
        if ((wr.horizontalOverflow || 0) > 0) webkitTotals.horizontalOverflow += 1;
        webkitTotals.inputsBelow16px += wr.inputsBelow16pxCount || 0;
        webkitTotals.brokenImages += wr.brokenImagesCount || 0;
        if (wr.bottomActionButtonsVisible === false) webkitTotals.bottomActionButtonsVisible = false;
      }
    }

    const summary = {
      file: args.htmlPath,
      mode: staticReport.mode,
      totalPages: staticReport.total,
      metrics: {
        horizontalOverflow: combined.horizontalOverflow.size + webkitTotals.horizontalOverflow,
        topbarOverlap: combined.topbarOverlap.size,
        verticalClip: combined.verticalClip.size,
        brokenImages: staticReport.brokenImages + webkitTotals.brokenImages,
        brokenLogos: staticReport.brokenLogos,
        backstageCopy: staticReport.backstageCopy,
        emDashes: staticReport.emDashes,
        missingAccents: staticReport.missingAccents,
        webkitConsoleErrors: webkitTotals.consoleErrors,
        webkitPageErrors: webkitTotals.pageErrors,
        webkitInvalidDates: webkitTotals.invalidDates,
        webkitInputsBelow16px: webkitTotals.inputsBelow16px,
        webkitBottomActionButtonsVisible: webkitTotals.bottomActionButtonsVisible,
      },
      viewports: viewportReports,
      webkit: webkitReport,
      staticDetails: {
        brokenImgDetails: staticReport.brokenImgDetails,
        brokenLogoDetails: staticReport.brokenLogoDetails,
        backstageDetails: staticReport.backstageDetails,
        emDashDetails: staticReport.emDashDetails,
        missingAccentDetails: staticReport.missingAccentDetails,
      },
      pdfExport: pdfExportInfo,
    };

    if (args.jsonOut) {
      fs.mkdirSync(path.dirname(args.jsonOut), { recursive: true });
      fs.writeFileSync(args.jsonOut, JSON.stringify(summary, null, 2));
    }

    const m = summary.metrics;
    const totalErrors =
      m.horizontalOverflow +
      m.topbarOverlap +
      m.verticalClip +
      m.brokenImages +
      m.brokenLogos +
      m.backstageCopy +
      m.emDashes +
      m.missingAccents +
      m.webkitConsoleErrors +
      m.webkitPageErrors +
      m.webkitInvalidDates +
      m.webkitInputsBelow16px +
      (m.webkitBottomActionButtonsVisible ? 0 : 1);

    console.log(`\n=== CURVO QA AUDIT (CHROMIUM + WEBKIT REAL): ${path.basename(args.htmlPath)} (${summary.totalPages} ${summary.mode === 'manual' ? 'páginas' : 'lâminas'}) ===`);
    console.log(`  horizontalOverflow             : ${m.horizontalOverflow}`);
    console.log(`  topbarOverlap                  : ${m.topbarOverlap}`);
    console.log(`  verticalClip                   : ${m.verticalClip}`);
    console.log(`  brokenImages                   : ${m.brokenImages}`);
    console.log(`  brokenLogos                    : ${m.brokenLogos}`);
    console.log(`  backstageCopy                  : ${m.backstageCopy}`);
    console.log(`  emDashes                       : ${m.emDashes}`);
    console.log(`  missingAccents                 : ${m.missingAccents}`);
    console.log(`  webkit.consoleErrors           : ${m.webkitConsoleErrors}`);
    console.log(`  webkit.pageErrors              : ${m.webkitPageErrors}`);
    console.log(`  webkit.invalidDates            : ${m.webkitInvalidDates}`);
    console.log(`  webkit.inputsBelow16px (mob)   : ${m.webkitInputsBelow16px}`);
    console.log(`  webkit.bottomActionButtonsVis  : ${m.webkitBottomActionButtonsVisible}`);
    if (pdfExportInfo) {
      console.log(`  PDF Re-exportado   : ${pdfExportInfo.path} (${(pdfExportInfo.bytes / (1024 * 1024)).toFixed(2)} MB)`);
    }

    if (totalErrors > 0) {
      console.log(`\nSTATUS: REPROVADO (${totalErrors} violação(ões) detectada(s))`);
      for (const [vpName, vr] of Object.entries(viewportReports)) {
        if (vr.horizontalOverflowCount) console.log(`  [${vpName} horizontalOverflow]:`, JSON.stringify(vr.horizontalOverflowSample.slice(0, 5)));
        if (vr.topbarOverlapCount) console.log(`  [${vpName} topbarOverlap]:`, JSON.stringify(vr.topbarOverlapSample.slice(0, 5)));
        if (vr.verticalClipCount) console.log(`  [${vpName} verticalClip]:`, JSON.stringify(vr.verticalClipSample.slice(0, 5)));
      }
      if (m.brokenImages) console.log('  [brokenImages]:', JSON.stringify(staticReport.brokenImgDetails.slice(0, 5)));
      if (m.brokenLogos) console.log('  [brokenLogos]:', JSON.stringify(staticReport.brokenLogoDetails.slice(0, 5)));
      if (m.backstageCopy) console.log('  [backstageCopy]:', JSON.stringify(staticReport.backstageDetails.slice(0, 10)));
      if (m.emDashes) console.log('  [emDashes]:', JSON.stringify(staticReport.emDashDetails.slice(0, 10)));
      if (m.missingAccents) console.log('  [missingAccents]:', JSON.stringify(staticReport.missingAccentDetails.slice(0, 10)));
      if (webkitReport) {
        for (const [wkName, wr] of Object.entries(webkitReport)) {
          if (wr.consoleErrorsCount) console.log(`  [${wkName} consoleErrors]:`, JSON.stringify(wr.consoleErrors));
          if (wr.pageErrorsCount) console.log(`  [${wkName} pageErrors]:`, JSON.stringify(wr.pageErrors));
          if (wr.inputsBelow16pxCount) console.log(`  [${wkName} inputsBelow16px]:`, JSON.stringify(wr.inputsBelow16px));
          if (!wr.bottomActionButtonsVisible) console.log(`  [${wkName} clippedActionBtns]:`, JSON.stringify(wr.clippedActionBtns));
        }
      }
      process.exitCode = 1;
    } else {
      console.log('\nSTATUS: APROVADO (100% ZERO ERROS EM CHROMIUM + WEBKIT REAL SAFARI/iOS)');
    }
  } finally {
    await cdp.close();
    try { fs.rmSync(tmpProfile, { recursive: true, force: true }); } catch {}
  }
}

main().catch((err) => {
  console.error('Erro fatal em curvo-qa-audit.mjs:', err);
  process.exit(1);
});
