#!/usr/bin/env python3
"""
Captura de screenshots e auditoria matematica de QA mobile e desktop via Playwright.

Viewports oficiais:
- Mobile: 360x800, 375x667, 390x844, 430x932
- Desktop: 1440x900
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path
from typing import Any
from urllib.parse import quote

from playwright.sync_api import sync_playwright


VIEWPORTS = [
    {"nome": "mobile_360x800", "width": 360, "height": 800, "mobile": True},
    {"nome": "mobile_375x667", "width": 375, "height": 667, "mobile": True},
    {"nome": "mobile_390x844", "width": 390, "height": 844, "mobile": True},
    {"nome": "mobile_430x932", "width": 430, "height": 932, "mobile": True},
    {"nome": "desktop_1440x900", "width": 1440, "height": 900, "mobile": False},
]

JS_AUDIT = r"""
(isMobile) => {
  const vw = window.innerWidth;
  const docEl = document.documentElement;
  const scrollWidth = Math.max(docEl.scrollWidth, document.body ? document.body.scrollWidth : 0);
  const overflowHorizontal = scrollWidth > vw + 1;

  const isVisible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const style = window.getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity) <= 0.01) {
      return false;
    }
    const rect = el.getBoundingClientRect();
    return rect.width > 0.5 && rect.height > 0.5;
  };

  const describeEl = (el) => {
    const tag = el.tagName.toLowerCase();
    const id = el.id ? '#' + el.id : '';
    const cls = typeof el.className === 'string' && el.className.trim()
      ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.')
      : '';
    const txt = (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 48);
    return `${tag}${id}${cls}${txt ? ' "' + txt + '"' : ''}`;
  };

  // a) Elementos estourando largura horizontal
  const overflowElementos = [];
  if (overflowHorizontal) {
    for (const el of document.querySelectorAll('*')) {
      if (!isVisible(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.right > vw + 1) {
        overflowElementos.push({
          elemento: describeEl(el),
          right: Math.round(r.right),
          viewportWidth: vw,
          excessoPx: Math.round(r.right - vw),
        });
        if (overflowElementos.length >= 10) break;
      }
    }
  }

  const effectiveZ = (el) => {
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const st = window.getComputedStyle(cur);
      const z = parseInt(st.zIndex, 10);
      if (st.position !== 'static' && !Number.isNaN(z)) return z;
      cur = cur.parentElement;
    }
    return 0;
  };

  // b) Anti-colisao entre fixed/sticky/absolute e textos visiveis
  const colisoesCriticas = [];
  const overlays = [];
  for (const el of document.querySelectorAll('*')) {
    if (!isVisible(el)) continue;
    const style = window.getComputedStyle(el);
    const pos = style.position;
    if (pos !== 'fixed' && pos !== 'sticky' && pos !== 'absolute') continue;
    const rect = el.getBoundingClientRect();
    const zIndex = effectiveZ(el);
    // Ignora camadas de fundo explicitamente atras do conteudo
    if (zIndex < 0) continue;
    // Ignora containers que cobrem praticamente toda a tela e sao transparentes/pointer-events none
    if (style.pointerEvents === 'none' && rect.width >= vw * 0.9 && rect.height >= window.innerHeight * 0.9) continue;
    overlays.push({ el, pos, rect, style, zIndex });
  }

  const textEls = [];
  for (const el of document.querySelectorAll('h1, h2, h3, h4, p, a, button')) {
    if (!isVisible(el)) continue;
    const txt = (el.innerText || '').trim();
    if (!txt) continue;
    const rect = el.getBoundingClientRect();
    const zIndex = effectiveZ(el);
    textEls.push({ el, rect, zIndex });
  }

  for (const ov of overlays) {
    for (const tx of textEls) {
      if (ov.el === tx.el || ov.el.contains(tx.el) || tx.el.contains(ov.el)) continue;
      // Se o overlay esta em um stacking context abaixo do texto (ex.: section z-index:1 sob header z-index:120), nao cobre o texto
      if (ov.zIndex < tx.zIndex) continue;

      const xOverlap = Math.min(ov.rect.right, tx.rect.right) - Math.max(ov.rect.left, tx.rect.left);
      const yOverlap = Math.min(ov.rect.bottom, tx.rect.bottom) - Math.max(ov.rect.top, tx.rect.top);
      if (xOverlap > 8 && yOverlap > 8) {
        // Verifica se o overlay tem fundo visivel, borda ou texto proprio (evita wrappers absolutos vazios)
        const bg = ov.style.backgroundColor;
        const hasBg = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
        const hasText = (ov.el.innerText || '').trim().length > 0;
        const hasBorder = parseFloat(ov.style.borderTopWidth) > 0 || parseFloat(ov.style.borderBottomWidth) > 0;
        if (!hasBg && !hasText && !hasBorder && ov.pos === 'absolute') continue;

        colisoesCriticas.push({
          overlay: describeEl(ov.el),
          position: ov.pos,
          texto: describeEl(tx.el),
          sobreposicaoPx: { largura: Math.round(xOverlap), altura: Math.round(yOverlap) },
        });
        if (colisoesCriticas.length >= 25) break;
      }
    }
    if (colisoesCriticas.length >= 25) break;
  }

  // c) Texto cortado (overflow: hidden com scroll maior que client)
  const textosCortados = [];
  for (const el of document.querySelectorAll('h1, h2, h3, h4, p, span, a, button, li, label')) {
    if (!isVisible(el)) continue;
    const txt = (el.innerText || '').trim();
    if (!txt) continue;
    const style = window.getComputedStyle(el);
    const clipX = style.overflowX === 'hidden' && el.scrollWidth > el.clientWidth + 2;
    const clipY = style.overflowY === 'hidden' && el.scrollHeight > el.clientHeight + 2;
    if (clipX || clipY) {
      textosCortados.push({
        elemento: describeEl(el),
        eixo: clipX && clipY ? 'x+y' : (clipX ? 'x' : 'y'),
        scroll: { w: el.scrollWidth, h: el.scrollHeight },
        client: { w: el.clientWidth, h: el.clientHeight },
      });
      if (textosCortados.length >= 25) break;
    }
  }

  // d) Alvos de toque no mobile (< 44px)
  const alvosToquePequenos = [];
  if (isMobile) {
    for (const el of document.querySelectorAll('button, a, [role="button"], input, select')) {
      if (!isVisible(el)) continue;
      const style = window.getComputedStyle(el);
      // Tolera links inline dentro de paragrafos ou itens de lista
      if (el.tagName.toLowerCase() === 'a' && style.display === 'inline' && el.closest('p, li')) {
        continue;
      }
      const r = el.getBoundingClientRect();
      if (r.width < 44 || r.height < 44) {
        alvosToquePequenos.push({
          elemento: describeEl(el),
          largura: Math.round(r.width),
          altura: Math.round(r.height),
        });
        if (alvosToquePequenos.length >= 30) break;
      }
    }
  }

  // e) Tipografia mobile (h1 > 4 linhas ou palavra orfa isolada na ultima linha)
  const alertasTipografia = [];
  if (isMobile) {
    for (const h1 of document.querySelectorAll('h1')) {
      if (!isVisible(h1)) continue;
      const textNodes = [];
      const walker = document.createTreeWalker(h1, NodeFilter.SHOW_TEXT, null);
      let node;
      while ((node = walker.nextNode())) {
        if (node.nodeValue && node.nodeValue.trim()) textNodes.push(node);
      }

      const linhasMap = [];
      for (const tn of textNodes) {
        const str = tn.nodeValue;
        const regex = /\S+/g;
        let match;
        while ((match = regex.exec(str)) !== null) {
          const range = document.createRange();
          range.setStart(tn, match.index);
          range.setEnd(tn, match.index + match[0].length);
          const rects = range.getClientRects();
          if (!rects.length) continue;
          const top = Math.round(rects[0].top);
          let linha = linhasMap.find((l) => Math.abs(l.top - top) <= 4);
          if (!linha) {
            linha = { top, palavras: [] };
            linhasMap.push(linha);
          }
          linha.palavras.push(match[0]);
        }
      }

      linhasMap.sort((a, b) => a.top - b.top);
      const numLinhas = linhasMap.length;
      if (numLinhas > 4) {
        alertasTipografia.push({
          elemento: describeEl(h1),
          tipo: 'H1_EXCESSO_LINHAS',
          linhas: numLinhas,
          mensagem: `h1 com ${numLinhas} linhas no mobile (limite recomendado: ate 4 linhas).`,
        });
      }
      if (numLinhas >= 2) {
        const ultima = linhasMap[numLinhas - 1].palavras;
        if (ultima.length === 1) {
          alertasTipografia.push({
            elemento: describeEl(h1),
            tipo: 'H1_PALAVRA_ORFA',
            palavra: ultima[0],
            mensagem: `h1 com palavra orfa isolada na ultima linha: "${ultima[0]}".`,
          });
        }
      }
    }
  }

  return {
    viewportWidth: vw,
    scrollWidth,
    overflowHorizontal,
    overflowElementos,
    colisoesCriticas,
    textosCortados,
    alvosToquePequenos,
    alertasTipografia,
  };
}
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return


def iniciar_servidor_temporario(serve_dir: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(serve_dir))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    porta = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, porta


def resolver_url(url_arg: str, serve_dir: str) -> tuple[str, socketserver.TCPServer | None]:
    if serve_dir:
        pasta_base = Path(serve_dir).expanduser().resolve()
        if not pasta_base.is_dir():
            raise FileNotFoundError(f"Diretorio --serve-dir nao encontrado: {pasta_base}")
        httpd, porta = iniciar_servidor_temporario(pasta_base)
        if url_arg.startswith(("http://", "https://")):
            return url_arg, httpd
        alvo = Path(url_arg).expanduser()
        if alvo.is_absolute():
            rel = alvo.resolve().relative_to(pasta_base).as_posix()
        else:
            rel = alvo.as_posix().lstrip("/")
        return f"http://127.0.0.1:{porta}/{quote(rel)}", httpd

    if url_arg.startswith(("http://", "https://", "file://")):
        return url_arg, None

    caminho = Path(url_arg).expanduser().resolve()
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo HTML nao encontrado: {caminho}")
    return caminho.as_uri(), None


def formatar_markdown(relatorio: dict[str, Any]) -> str:
    linhas = [
        "# Relatorio de QA Mobile e Desktop",
        "",
        f"- **URL auditada:** `{relatorio['url']}`",
        f"- **Prefixo:** `{relatorio['nome']}`",
        f"- **Total overflow horizontal:** {relatorio['resumo']['total_overflow_horizontal']}",
        f"- **Total colisoes criticas:** {relatorio['resumo']['total_colisoes_criticas']}",
        f"- **Total textos cortados:** {relatorio['resumo']['total_textos_cortados']}",
        f"- **Total alvos de toque < 44px (mobile):** {relatorio['resumo']['total_alvos_toque_pequenos']}",
        f"- **Total alertas de tipografia h1 (mobile):** {relatorio['resumo']['total_alertas_tipografia']}",
        f"- **Status:** {'BLOQUEADO' if relatorio['resumo']['bloqueado'] else 'APROVADO'}",
        "",
    ]

    for vp in relatorio["viewports"]:
        a = vp["auditoria"]
        linhas.extend(
            [
                f"## Viewport {vp['nome']} ({vp['width']}x{vp['height']})",
                f"- **Overflow horizontal:** {'SIM' if a['overflowHorizontal'] else 'NAO'} (scrollWidth={a['scrollWidth']}px, innerWidth={a['viewportWidth']}px)",
                f"- **Colisoes criticas:** {len(a['colisoesCriticas'])}",
                f"- **Textos cortados:** {len(a['textosCortados'])}",
                f"- **Alvos de toque < 44px:** {len(a['alvosToquePequenos'])}",
                f"- **Alertas tipografia h1:** {len(a['alertasTipografia'])}",
                f"- **Screenshots:** `{vp['screenshots']['above_the_fold']}` | `{vp['screenshots']['full_page']}`",
            ]
        )
        for col in a["colisoesCriticas"][:5]:
            linhas.append(f"  - Colisao ({col['position']}): `{col['overlay']}` sobre `{col['texto']}`")
        for clip in a["textosCortados"][:5]:
            linhas.append(f"  - Texto cortado ({clip['eixo']}): `{clip['elemento']}`")
        for tip in a["alertasTipografia"][:5]:
            linhas.append(f"  - Tipografia: {tip['mensagem']}")
        linhas.append("")

    return "\n".join(linhas)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Captura screenshots e executa auditoria matematica de QA mobile/desktop com Playwright."
    )
    parser.add_argument("--url", required=True, help="URL http(s), file:// ou caminho local de arquivo HTML.")
    parser.add_argument("--out", required=True, help="Pasta de saida para screenshots e relatorios.")
    parser.add_argument("--nome", default="qa", help="Prefixo para os arquivos de screenshot (padrao: qa).")
    parser.add_argument(
        "--serve-dir",
        default="",
        help="Pasta opcional para subir servidor HTTP local temporario durante o QA.",
    )
    args = parser.parse_args()

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    url_final, httpd = resolver_url(args.url, args.serve_dir)
    resultados_vp: list[dict[str, Any]] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            for vp in VIEWPORTS:
                context = browser.new_context(
                    viewport={"width": vp["width"], "height": vp["height"]},
                    is_mobile=vp["mobile"],
                    has_touch=vp["mobile"],
                    device_scale_factor=2 if vp["mobile"] else 1,
                )
                page = context.new_page()
                page.goto(url_final, wait_until="load", timeout=30000)
                try:
                    page.wait_for_load_state("networkidle", timeout=4000)
                except Exception:
                    pass
                page.wait_for_timeout(1500)

                auditoria = page.evaluate(JS_AUDIT, vp["mobile"])

                shot_fold = out_dir / f"{args.nome}_{vp['width']}x{vp['height']}_above_the_fold.png"
                shot_full = out_dir / f"{args.nome}_{vp['width']}x{vp['height']}_full.png"
                page.screenshot(path=str(shot_fold), full_page=False)
                page.screenshot(path=str(shot_full), full_page=True)

                resultados_vp.append(
                    {
                        "nome": vp["nome"],
                        "width": vp["width"],
                        "height": vp["height"],
                        "mobile": vp["mobile"],
                        "screenshots": {
                            "above_the_fold": str(shot_fold),
                            "full_page": str(shot_full),
                        },
                        "auditoria": auditoria,
                    }
                )
                context.close()
            browser.close()
    finally:
        if httpd is not None:
            httpd.shutdown()
            httpd.server_close()

    total_overflow = sum(1 for v in resultados_vp if v["auditoria"]["overflowHorizontal"])
    total_colisoes = sum(len(v["auditoria"]["colisoesCriticas"]) for v in resultados_vp)
    total_cortados = sum(len(v["auditoria"]["textosCortados"]) for v in resultados_vp)
    total_toque = sum(len(v["auditoria"]["alvosToquePequenos"]) for v in resultados_vp)
    total_tipografia = sum(len(v["auditoria"]["alertasTipografia"]) for v in resultados_vp)
    bloqueado = total_overflow > 0 or total_colisoes > 0

    relatorio = {
        "url": url_final,
        "nome": args.nome,
        "resumo": {
            "total_overflow_horizontal": total_overflow,
            "total_colisoes_criticas": total_colisoes,
            "total_textos_cortados": total_cortados,
            "total_alvos_toque_pequenos": total_toque,
            "total_alertas_tipografia": total_tipografia,
            "bloqueado": bloqueado,
        },
        "viewports": resultados_vp,
    }

    json_path = out_dir / "relatorio_qa_mobile.json"
    md_path = out_dir / "relatorio_qa_mobile.md"
    json_path.write_text(json.dumps(relatorio, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(formatar_markdown(relatorio), encoding="utf-8")

    print("=" * 72)
    print(f"QA MOBILE E DESKTOP | URL: {url_final}")
    print("-" * 72)
    for v in resultados_vp:
        a = v["auditoria"]
        status_vp = "BLOQUEIO" if (a["overflowHorizontal"] or a["colisoesCriticas"]) else "OK"
        print(
            f"  [{status_vp:8}] {v['width']}x{v['height']} | "
            f"overflow={a['overflowHorizontal']} | colisoes={len(a['colisoesCriticas'])} | "
            f"cortados={len(a['textosCortados'])} | toque<44={len(a['alvosToquePequenos'])} | "
            f"h1_alertas={len(a['alertasTipografia'])}"
        )
    print("-" * 72)
    print(f"Relatorios salvos em:\n  {json_path}\n  {md_path}")
    print("=" * 72)

    return 1 if bloqueado else 0


if __name__ == "__main__":
    sys.exit(main())
