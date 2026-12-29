#!/usr/bin/env python3
"""Auditor automatizado de microtipografia e quebras de linha (PT-BR) via Playwright.

Inspeciona as linhas visuais reais renderizadas no DOM (usando Range.getClientRects
palavra por palavra) em apresentações (.slide), brandbooks, guides ou sites HTML.

Sinaliza:
  - hanging_connector : linha intermediária terminando em artigo/preposição/conjunção PT-BR
  - orphan            : última linha de bloco multilinha com apenas 1 palavra
  - short_widow       : última linha < 22% da largura da linha anterior (em títulos/leads/legendas)
  - unit_break        : quebra separando símbolo/número da unidade (R$, US$, ≈, ~, mm, px, anos, bi, %)
  - overflow_x        : estouro horizontal do elemento (scrollWidth > clientWidth + 2)

Uso:
  python3 auditar_microtipografia.py caminho/arquivo.html --viewport 1920x1080
  python3 auditar_microtipografia.py caminho/arquivo.html --json /tmp/report.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

JS_AUDIT = r"""
() => {
  const CONNECTORS = new Set([
    'a', 'o', 'as', 'os', 'de', 'da', 'do', 'das', 'dos',
    'em', 'na', 'no', 'nas', 'nos', 'e', 'ou', 'para', 'por',
    'com', 'sem', 'que', 'um', 'uma', 'ao', 'aos', 'à', 'às', 'se', 'é'
  ]);
  const SHORT_UNITS = new Set(['mm', 'cm', 'px', 'pt', 'kg', 'g', 'ml', 'l', 'anos', 'ano', 'bi', 'mi', 'mil', 'dias', 'h', 's', '%']);
  const PREFIX_SYMS = new Set(['r$', 'us$', '≈', '~', '€', '£']);

  const SELECTORS = 'h1, h2, h3, h4, p, li, .t-lead, .t-sub, .t-caption, .def-term, .def-text';

  function getVisualLines(el) {
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, {
      acceptNode: (node) => {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        const par = node.parentElement;
        if (!par) return NodeFilter.FILTER_REJECT;
        const tag = par.tagName.toLowerCase();
        if (['script', 'style', 'svg'].includes(tag)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });

    const words = [];
    let node;
    while ((node = walker.nextNode())) {
      const txt = node.nodeValue;
      // Mantém grupos ligados por NBSP (\u00a0) como uma única palavra visual
      const re = /[^\s \t\r\n]+/g;
      let m;
      while ((m = re.exec(txt)) !== null) {
        const range = document.createRange();
        range.setStart(node, m.index);
        range.setEnd(node, m.index + m[0].length);
        const rects = Array.from(range.getClientRects()).filter(r => r.width > 0.5 && r.height > 0.5);
        if (!rects.length) continue;
        // Usa o primeiro retângulo (ignora splits mínimos)
        const r = rects[0];
        const rawWord = m[0];
        // Última parte visível dentro do token NBSP para detectar conectivo pendurado real
        const subparts = rawWord.split('\u00a0').filter(Boolean);
        const lastSub = subparts[subparts.length - 1] || rawWord;
        const firstSub = subparts[0] || rawWord;
        words.push({
          text: rawWord.replace(/\u00a0/g, ' '),
          lastSub,
          firstSub,
          top: r.top,
          bottom: r.bottom,
          left: r.left,
          right: rects[rects.length - 1].right,
          lineH: Math.max(8, r.height)
        });
      }
    }

    if (!words.length) return [];

    // Agrupa por linha usando proximidade vertical
    const lines = [];
    for (const w of words) {
      const midY = (w.top + w.bottom) / 2;
      let placed = null;
      for (const ln of lines) {
        if (Math.abs(midY - ln.midY) < Math.min(ln.lineH, w.lineH) * 0.55) {
          placed = ln;
          break;
        }
      }
      if (!placed) {
        placed = { midY, lineH: w.lineH, left: w.left, right: w.right, words: [w] };
        lines.push(placed);
      } else {
        placed.words.push(w);
        placed.left = Math.min(placed.left, w.left);
        placed.right = Math.max(placed.right, w.right);
      }
    }
    lines.sort((a, b) => a.midY - b.midY);
    return lines.map(ln => ({
      width: ln.right - ln.left,
      words: ln.words.sort((a, b) => a.left - b.left)
    }));
  }

  function cleanWord(s) {
    return (s || '').toLowerCase().replace(/^["'“”‘’(\[—–-]+|["'“”‘’)\].,;:!?—–-]+$/g, '');
  }

  function isShortHeadingOrCaption(el) {
    const tag = el.tagName.toLowerCase();
    if (['h1', 'h2', 'h3', 'h4'].includes(tag)) return true;
    return el.classList.contains('t-lead') || el.classList.contains('t-sub') || el.classList.contains('t-caption') || el.classList.contains('def-term');
  }

  const slides = Array.from(document.querySelectorAll('.slide'));
  const containers = slides.length ? slides : [document.body];
  const findings = [];
  let checkedSlides = 0;

  containers.forEach((container, cIdx) => {
    const slideNum = slides.length ? (Number(container.getAttribute('data-slide')) || (cIdx + 1)) : 1;
    // Se for deck de slides, ativa temporariamente o slide para medir layout real sem display:none
    let prevDisplay = null;
    let prevVis = null;
    let prevPos = null;
    if (slides.length) {
      prevDisplay = container.style.display;
      prevVis = container.style.visibility;
      prevPos = container.style.position;
      container.style.display = 'block';
      container.style.visibility = 'visible';
    }
    checkedSlides++;

    const els = Array.from(container.querySelectorAll(SELECTORS));
    els.forEach((el) => {
      // Pula elementos dentro de .site-interactive-stage ou .site-print-stage oculto
      if (el.closest('.site-print-stage') && getComputedStyle(el.closest('.site-print-stage')).display === 'none') return;
      if (el.closest('.deck-controls')) return;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') return;
      // Evita checar elemento pai que contenha outro bloco já checado
      if (el.querySelector('p, h1, h2, h3, h4, li')) return;

      const textFull = (el.innerText || '').trim();
      if (textFull.length < 10) return;

      // Checa overflow horizontal
      if (el.scrollWidth > el.clientWidth + 4 && el.clientWidth > 60 && cs.overflowX !== 'visible') {
        findings.push({
          slide: slideNum,
          type: 'overflow_x',
          tag: el.tagName.toLowerCase(),
          detail: `scrollWidth=${el.scrollWidth} > clientWidth=${el.clientWidth}`,
          snippet: textFull.slice(0, 80)
        });
      }

      const lines = getVisualLines(el);
      if (lines.length < 2) return;

      const isHeading = isShortHeadingOrCaption(el);

      // 1. Conectivos pendurados e quebras de unidade em linhas intermediárias
      for (let i = 0; i < lines.length - 1; i++) {
        const curWords = lines[i].words;
        const nxtWords = lines[i + 1].words;
        const lastW = curWords[curWords.length - 1];
        const firstNext = nxtWords[0];
        const lw = cleanWord(lastW.lastSub);
        const fnw = cleanWord(firstNext.firstSub);

        if (CONNECTORS.has(lw)) {
          findings.push({
            slide: slideNum,
            type: 'hanging_connector',
            tag: el.tagName.toLowerCase(),
            isHeading,
            word: lastW.lastSub,
            lineIndex: i + 1,
            totalLines: lines.length,
            detail: `conectivo "${lastW.lastSub}" pendurado no fim da linha ${i + 1}/${lines.length}`,
            snippet: curWords.slice(-3).map(w => w.text).join(' ') + ' / ' + nxtWords.slice(0, 2).map(w => w.text).join(' ')
          });
        }

        if (PREFIX_SYMS.has(lw) || (/\d/.test(lw) && SHORT_UNITS.has(fnw))) {
          findings.push({
            slide: slideNum,
            type: 'unit_break',
            tag: el.tagName.toLowerCase(),
            isHeading,
            detail: `quebra entre "${lastW.lastSub}" e "${firstNext.firstSub}"`,
            snippet: curWords.slice(-2).map(w => w.text).join(' ') + ' / ' + nxtWords.slice(0, 2).map(w => w.text).join(' ')
          });
        }
      }

      // 2. Palavra órfã e viúva curta na última linha
      const lastLine = lines[lines.length - 1];
      const prevLine = lines[lines.length - 2];
      // Conta tokens reais separados por espaço (incluindo o interior de NBSP para ser honesto)
      const visualWordsLast = lastLine.words.length;
      const ratio = prevLine.width > 0 ? lastLine.width / prevLine.width : 1;

      if (visualWordsLast === 1 && lastLine.words[0].text.split(/\s+/).length === 1) {
        findings.push({
          slide: slideNum,
          type: 'orphan',
          tag: el.tagName.toLowerCase(),
          isHeading,
          word: lastLine.words[0].text,
          detail: `palavra órfã "${lastLine.words[0].text}" na última linha (${lines.length} linhas, ${(ratio * 100).toFixed(0)}%)`,
          snippet: textFull.slice(-70)
        });
      } else if (isHeading && ratio < 0.22 && lines.length <= 4) {
        findings.push({
          slide: slideNum,
          type: 'short_widow',
          tag: el.tagName.toLowerCase(),
          isHeading,
          detail: `viúva curta (${(ratio * 100).toFixed(0)}% da linha anterior)`,
          snippet: lastLine.words.map(w => w.text).join(' ')
        });
      }
    });

    if (slides.length) {
      container.style.display = prevDisplay;
      container.style.visibility = prevVis;
      container.style.position = prevPos;
    }
  });

  return { checkedSlides, findings };
}
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Auditoria de microtipografia e quebras de linha (PT-BR).")
    ap.add_argument("html_file", help="Caminho para o arquivo HTML.")
    ap.add_argument("--viewport", default="1920x1080", help="Dimensão LxA (padrão: 1920x1080).")
    ap.add_argument("--json", dest="json_out", default="", help="Salvar relatório completo em JSON.")
    ap.add_argument("--limit", type=int, default=40, help="Máximo de achados exibidos no terminal.")
    args = ap.parse_args()

    html_path = Path(args.html_file).resolve()
    if not html_path.is_file():
        print(f"Arquivo não encontrado: {html_path}")
        return 2

    w_str, h_str = args.viewport.lower().split("x", 1)
    vw, vh = int(w_str), int(h_str)

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": vw, "height": vh})
        page.goto(f"file://{html_path}", wait_until="load")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(400)
        res = page.evaluate(JS_AUDIT)
        browser.close()

    findings = res["findings"]
    by_type: dict[str, int] = {}
    slides_affected = set()
    for f in findings:
        by_type[f["type"]] = by_type.get(f["type"], 0) + 1
        slides_affected.add(f["slide"])

    summary = {
        "file": str(html_path),
        "viewport": args.viewport,
        "checked_slides": res["checkedSlides"],
        "affected_slides_count": len(slides_affected),
        "affected_slides": sorted(slides_affected),
        "total_findings": len(findings),
        "by_type": by_type,
        "findings": findings,
    }

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"=== AUDITORIA MICROTIPOGRAFIA: {html_path.name} ({args.viewport}) ===")
    print(f"Slides verificados : {res['checkedSlides']}")
    print(f"Slides com achados : {len(slides_affected)}")
    print(f"Total de achados   : {len(findings)} -> {by_type}")
    for f in findings[: args.limit]:
        mark = "[T]" if f.get("isHeading") else "[p]"
        print(f"  Slide {f['slide']:03d} {mark} {f['type']:<17} | {f['detail']} | {f['snippet']}")
    if len(findings) > args.limit:
        print(f"  ... (+{len(findings) - args.limit} achados; use --json para ver todos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
