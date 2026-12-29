#!/usr/bin/env python3
"""
Auditoria tecnica de assets: imagens (Pillow), HTML/Markdown, standalone offline,
contraste WCAG 2.1 em variaveis :root e escalabilidade de SVGs.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image


EXTENSOES_IMAGEM = {".png", ".jpg", ".jpeg", ".webp"}
EXTENSOES_TEXTO = {".html", ".htm", ".md"}
EXTENSOES_SVG = {".svg"}

TRAVESSAO_LONGO = "\u2014"
TRAVESSAO_MEDIO = "\u2013"
TERMO_VERSAO_PROIBIDO = "v" + "2"
COR_PROIBIDA = "#e65d4f"

BG_KEYS = ("bg", "background", "surface", "canvas", "card", "fundo", "paper", "base", "panel")
TEXT_KEYS = ("text", "ink", "fg", "foreground", "muted", "secondary", "title", "body", "texto", "copy")


def hex_para_rgb(valor: str) -> tuple[int, int, int] | None:
    v = valor.strip().lower()
    m_hex = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m_hex:
        h = m_hex.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    m_rgb = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", v)
    if m_rgb:
        r, g, b = int(m_rgb.group(1)), int(m_rgb.group(2)), int(m_rgb.group(3))
        if max(r, g, b) <= 255:
            return (r, g, b)
    return None


def luminancia_relativa(rgb: tuple[int, int, int]) -> float:
    def canal(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def razao_contraste(rgb1: tuple[int, int, int], rgb2: tuple[int, int, int]) -> float:
    l1 = luminancia_relativa(rgb1)
    l2 = luminancia_relativa(rgb2)
    claro, escuro = max(l1, l2), min(l1, l2)
    return (claro + 0.05) / (escuro + 0.05)


def extrair_texto_visivel_html(conteudo: str) -> str:
    sem_blocos = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", conteudo, flags=re.S | re.I)
    sem_comentarios = re.sub(r"<!--.*?-->", " ", sem_blocos, flags=re.S)
    sem_tags = re.sub(r"<[^>]+>", " ", sem_comentarios)
    return html_lib.unescape(sem_tags)


def auditar_imagem(path: Path, rel: str, alertas: list[dict[str, str]], aprovados: list[str]) -> None:
    try:
        with Image.open(path) as img:
            w, h = img.size
            dpi_info = img.info.get("dpi")
    except Exception as exc:
        alertas.append(
            {
                "regra": "IMAGEM_LEITURA",
                "caminho": rel,
                "mensagem": f"Nao foi possivel ler metadados da imagem: {exc}",
            }
        )
        return

    ratio = w / h if h else 0.0
    problemas_img = 0

    if 0.95 <= ratio <= 1.05:
        if w < 2160 or h < 2160:
            problemas_img += 1
            alertas.append(
                {
                    "regra": "RESOLUCAO_QUADRADO",
                    "caminho": rel,
                    "mensagem": f"Imagem quadrada {w}x{h}px abaixo do minimo 2027 (2160x2160px).",
                }
            )
    elif 1.70 <= ratio <= 1.85:
        if w < 2422 or h < 1362:
            problemas_img += 1
            alertas.append(
                {
                    "regra": "RESOLUCAO_16_9",
                    "caminho": rel,
                    "mensagem": f"Imagem 16:9 {w}x{h}px abaixo do minimo 2027 (2422x1362px).",
                }
            )

    if max(w, h) < 1080:
        problemas_img += 1
        alertas.append(
            {
                "regra": "RESOLUCAO_BAIXA",
                "caminho": rel,
                "mensagem": f"Imagem com resolucao reduzida ({w}x{h}px, menor que 1080px).",
            }
        )

    if dpi_info:
        try:
            dpi_x = float(dpi_info[0]) if isinstance(dpi_info, (tuple, list)) else float(dpi_info)
            dpi_y = float(dpi_info[1]) if isinstance(dpi_info, (tuple, list)) and len(dpi_info) > 1 else dpi_x
            if min(dpi_x, dpi_y) < 150:
                problemas_img += 1
                alertas.append(
                    {
                        "regra": "DPI_BAIXO",
                        "caminho": rel,
                        "mensagem": f"Metadado DPI abaixo de 150 ({dpi_x:.0f}x{dpi_y:.0f} DPI).",
                    }
                )
        except (TypeError, ValueError):
            pass

    if problemas_img == 0:
        aprovados.append(f"Imagem {rel}: {w}x{h}px dentro dos padroes tecnicos.")


def auditar_svg_tag(tag_abertura: str, origem: str, alertas: list[dict[str, str]]) -> bool:
    tem_viewbox = bool(re.search(r"\bviewBox\s*=", tag_abertura, flags=re.I))
    tem_w = re.search(r'\bwidth\s*=\s*["\']([^"\']+)["\']', tag_abertura, flags=re.I)
    tem_h = re.search(r'\bheight\s*=\s*["\']([^"\']+)["\']', tag_abertura, flags=re.I)

    if not tem_viewbox:
        alertas.append(
            {
                "regra": "SVG_VIEWBOX",
                "caminho": origem,
                "mensagem": "SVG sem atributo viewBox (compromete escalabilidade vetorial).",
            }
        )
        return False

    if tem_w and tem_h:
        w_val = tem_w.group(1).strip().lower()
        h_val = tem_h.group(1).strip().lower()
        if not w_val.endswith("%") and not h_val.endswith("%") and w_val != "auto" and h_val != "auto":
            if re.fullmatch(r"\d+(?:\.\d+)?(?:px)?", w_val) and re.fullmatch(r"\d+(?:\.\d+)?(?:px)?", h_val):
                alertas.append(
                    {
                        "regra": "SVG_DIMENSAO_FIXA",
                        "caminho": origem,
                        "mensagem": f"SVG com dimensoes fixas ({w_val} x {h_val}); prefira controle fluido por CSS.",
                    }
                )
                return False
    return True


def auditar_contraste_root(conteudo: str, rel: str, alertas: list[dict[str, str]], aprovados: list[str]) -> None:
    root_blocks = re.findall(r":root\s*\{([^}]*)\}", conteudo, flags=re.S | re.I)
    if not root_blocks:
        return

    vars_rgb: dict[str, tuple[str, tuple[int, int, int]]] = {}
    for bloco in root_blocks:
        for m in re.finditer(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);", bloco):
            nome = m.group(1).strip()
            valor_raw = m.group(2).strip()
            rgb = hex_para_rgb(valor_raw)
            if rgb:
                vars_rgb[nome] = (valor_raw, rgb)

    if not vars_rgb:
        return

    bgs = {k: v for k, v in vars_rgb.items() if any(t in k.lower() for t in BG_KEYS)}
    txts = {k: v for k, v in vars_rgb.items() if any(t in k.lower() for t in TEXT_KEYS) and k not in bgs}

    if not bgs or not txts:
        return

    falhas = 0
    checou = 0
    for bg_name, (bg_hex, bg_rgb) in bgs.items():
        bg_lum = luminancia_relativa(bg_rgb)
        for txt_name, (txt_hex, txt_rgb) in txts.items():
            # Evita cruzar pares explicitamente opostos (ex.: dark bg com dark text reservado a light theme)
            bg_l = bg_name.lower()
            txt_l = txt_name.lower()
            if ("dark" in bg_l and "dark" in txt_l) or ("light" in bg_l and "light" in txt_l):
                continue
            # So avalia se ambos tiverem polaridade compativel com uso de fundo + texto ou se for bg principal
            txt_lum = luminancia_relativa(txt_rgb)
            if abs(bg_lum - txt_lum) < 0.02 and ("muted" not in txt_l):
                continue
            checou += 1
            ratio = razao_contraste(bg_rgb, txt_rgb)
            if ratio < 4.5:
                falhas += 1
                alertas.append(
                    {
                        "regra": "WCAG_CONTRASTE",
                        "caminho": rel,
                        "mensagem": (
                            f"Contraste baixo ({ratio:.2f}:1 < 4.5:1) entre "
                            f"{txt_name} ({txt_hex}) e {bg_name} ({bg_hex})."
                        ),
                    }
                )

    if checou > 0 and falhas == 0:
        aprovados.append(f"Contraste WCAG 2.1 (:root) em {rel}: {checou} par(es) validado(s) >= 4.5:1.")


def auditar_standalone_html(
    conteudo: str,
    html_path: Path,
    rel: str,
    erros_criticos: list[dict[str, str]],
    aprovados: list[str],
) -> None:
    bloqueios = 0

    # 1. @import url(http...)
    for m in re.finditer(r"@import\s+(?:url\()?['\"]?https?://[^)'\"\s;]+", conteudo, flags=re.I):
        bloqueios += 1
        erros_criticos.append(
            {
                "regra": "STANDALONE_IMPORT_EXTERNO",
                "caminho": rel,
                "mensagem": f"Importacao CSS externa proibida no modo standalone: {m.group(0)[:90]}",
            }
        )

    # 2. src="http..."
    for m in re.finditer(r"""\bsrc\s*=\s*["'](https?://[^"']+)["']""", conteudo, flags=re.I):
        bloqueios += 1
        erros_criticos.append(
            {
                "regra": "STANDALONE_SRC_EXTERNO",
                "caminho": rel,
                "mensagem": f"Recurso externo src= proibido no modo standalone: {m.group(1)[:90]}",
            }
        )

    # 3. href="http..." fora de <a>
    for m in re.finditer(r"""<([a-zA-Z0-9]+)([^>]*?\bhref\s*=\s*["'](https?://[^"']+)["'][^>]*)>""", conteudo, flags=re.I | re.S):
        tag = m.group(1).lower()
        url = m.group(3)
        if tag != "a":
            bloqueios += 1
            erros_criticos.append(
                {
                    "regra": "STANDALONE_HREF_EXTERNO",
                    "caminho": rel,
                    "mensagem": f"Tag <{tag}> com href externo proibida no modo standalone: {url[:90]}",
                }
            )

    # 4. Caminhos relativos quebrados em src=, href= (exceto <a> para âncoras/http/mailto) e url(...)
    base_dir = html_path.parent
    for m in re.finditer(r"""<([a-zA-Z0-9]+)([^>]*?\b(?:src|href)\s*=\s*["']([^"']+)["'][^>]*)>""", conteudo, flags=re.I | re.S):
        tag = m.group(1).lower()
        ref = m.group(3).strip()
        if not ref or ref.startswith(("#", "data:", "mailto:", "tel:", "javascript:", "http://", "https://", "blob:")):
            continue
        if tag == "a" and not ref.startswith("./"):
            continue
        alvo_local = (base_dir / ref.split("?")[0].split("#")[0]).resolve()
        if not alvo_local.exists():
            bloqueios += 1
            erros_criticos.append(
                {
                    "regra": "STANDALONE_CAMINHO_QUEBRADO",
                    "caminho": rel,
                    "mensagem": f"Caminho relativo quebrado em <{tag}>: {ref}",
                }
            )

    for m in re.finditer(r"""url\(\s*['"]?(\./[^)'"]+)['"]?\s*\)""", conteudo, flags=re.I):
        ref = m.group(1).strip()
        alvo_local = (base_dir / ref.split("?")[0].split("#")[0]).resolve()
        if not alvo_local.exists():
            bloqueios += 1
            erros_criticos.append(
                {
                    "regra": "STANDALONE_CAMINHO_QUEBRADO",
                    "caminho": rel,
                    "mensagem": f"Caminho relativo quebrado em CSS url(): {ref}",
                }
            )

    if bloqueios == 0:
        aprovados.append(f"Standalone offline ({rel}): zero dependencias externas ou caminhos quebrados.")


def auditar_texto_ou_html(
    path: Path,
    rel: str,
    perfil: str,
    standalone: bool,
    erros_criticos: list[dict[str, str]],
    alertas: list[dict[str, str]],
    aprovados: list[str],
) -> None:
    conteudo = path.read_text(encoding="utf-8", errors="replace")
    eh_html = path.suffix.lower() in {".html", ".htm"}
    visivel = extrair_texto_visivel_html(conteudo) if eh_html else conteudo

    bloqueios_iniciais = len(erros_criticos)

    # 1. Travessoes
    if TRAVESSAO_LONGO in visivel or TRAVESSAO_MEDIO in visivel:
        erros_criticos.append(
            {
                "regra": "TRAVESSAO_PROIBIDO",
                "caminho": rel,
                "mensagem": "Travessao longo ou medio detectado no texto visivel.",
            }
        )

    # 2. Termo de versao proibido em texto visivel
    if re.search(r"\b" + TERMO_VERSAO_PROIBIDO + r"\b", visivel, flags=re.I):
        erros_criticos.append(
            {
                "regra": "TERMO_VERSAO_PROIBIDO",
                "caminho": rel,
                "mensagem": "Marcador de versao proibido detectado no texto visivel.",
            }
        )

    # 3. Cor proibida #E65D4F (no arquivo inteiro, incluindo CSS)
    if re.search(re.escape(COR_PROIBIDA), conteudo, flags=re.I):
        erros_criticos.append(
            {
                "regra": "COR_PROIBIDA",
                "caminho": rel,
                "mensagem": "Cor proibida #E65D4F detectada no arquivo.",
            }
        )

    # 4. Mencoes publicas proibidas nos perfis curvo e labgens
    if perfil in {"curvo", "labgens"}:
        padroes_proibidos = [
            (r"\bIA\b", 0, "Mencao publica proibida: IA"),
            (r"\bAI\b", 0, "Mencao publica proibida: AI"),
            (r"intelig[eê]ncia\s+artificial", re.I, "Mencao publica proibida: inteligencia artificial"),
            (r"\bK9\b", re.I, "Mencao publica proibida: K9"),
            (r"\b0?6\s+clientes\b", re.I, "Mencao publica proibida: 6 clientes"),
            (r"\b0?6\s+vagas\b", re.I, "Mencao publica proibida: 06 vagas"),
            (r"\b3D\b", re.I, "Mencao publica proibida: 3D listado em texto publico"),
        ]
        for regex, flags, msg in padroes_proibidos:
            if re.search(regex, visivel, flags=flags):
                erros_criticos.append(
                    {
                        "regra": "MENCAO_PROIBIDA",
                        "caminho": rel,
                        "mensagem": msg,
                    }
                )

    # 5. Standalone offline
    if eh_html and standalone:
        auditar_standalone_html(conteudo, path, rel, erros_criticos, aprovados)

    # 6. Contraste WCAG 2.1 em :root
    if eh_html:
        auditar_contraste_root(conteudo, rel, alertas, aprovados)

        # 7. SVGs inline no HTML
        svgs = re.findall(r"<svg\b[^>]*>", conteudo, flags=re.I | re.S)
        if svgs:
            ok_svgs = 0
            for idx, tag in enumerate(svgs, start=1):
                if auditar_svg_tag(tag, f"{rel}#svg[{idx}]", alertas):
                    ok_svgs += 1
            if ok_svgs == len(svgs):
                aprovados.append(f"SVGs inline em {rel}: {len(svgs)} SVG(s) com viewBox e escalabilidade ok.")

    if len(erros_criticos) == bloqueios_iniciais:
        aprovados.append(f"Texto e regras editoriais ({rel}): zero bloqueios criticos.")


def auditar_alvo(alvo: Path, perfil: str, standalone: bool) -> dict[str, Any]:
    erros_criticos: list[dict[str, str]] = []
    alertas: list[dict[str, str]] = []
    aprovados: list[str] = []

    if not alvo.exists():
        erros_criticos.append(
            {
                "regra": "ALVO",
                "caminho": str(alvo),
                "mensagem": "Arquivo ou pasta alvo nao encontrado.",
            }
        )
        return {
            "alvo": str(alvo),
            "perfil": perfil,
            "standalone": standalone,
            "erros_criticos": erros_criticos,
            "alertas": alertas,
            "aprovados": aprovados,
            "estatisticas": {"arquivos_auditados": 0},
        }

    arquivos = [alvo] if alvo.is_file() else sorted([p for p in alvo.rglob("*") if p.is_file()])
    base = alvo.parent if alvo.is_file() else alvo
    auditados = 0

    for arq in arquivos:
        ext = arq.suffix.lower()
        rel = arq.name if alvo.is_file() else str(arq.relative_to(base))
        if ext in EXTENSOES_IMAGEM:
            auditados += 1
            auditar_imagem(arq, rel, alertas, aprovados)
        elif ext in EXTENSOES_TEXTO:
            auditados += 1
            auditar_texto_ou_html(arq, rel, perfil, standalone, erros_criticos, alertas, aprovados)
        elif ext in EXTENSOES_SVG:
            auditados += 1
            conteudo_svg = arq.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"<svg\b[^>]*>", conteudo_svg, flags=re.I | re.S)
            if m:
                if auditar_svg_tag(m.group(0), rel, alertas):
                    aprovados.append(f"SVG {rel}: viewBox e escalabilidade ok.")
            else:
                alertas.append(
                    {
                        "regra": "SVG_INVALIDO",
                        "caminho": rel,
                        "mensagem": "Arquivo .svg sem tag raiz <svg>.",
                    }
                )

    return {
        "alvo": str(alvo),
        "perfil": perfil,
        "standalone": standalone,
        "erros_criticos": erros_criticos,
        "alertas": alertas,
        "aprovados": aprovados,
        "estatisticas": {"arquivos_auditados": auditados},
    }


def formatar_markdown(resultado: dict[str, Any]) -> str:
    linhas = [
        "# Relatorio de Auditoria de Assets Tecnicos",
        "",
        f"- **Alvo:** `{resultado['alvo']}`",
        f"- **Perfil:** `{resultado['perfil']}`",
        f"- **Standalone:** `{resultado['standalone']}`",
        f"- **Arquivos auditados:** {resultado['estatisticas']['arquivos_auditados']}",
        f"- **Status:** {'BLOQUEADO' if resultado['erros_criticos'] else 'APROVADO'}",
        "",
        f"## Erros Criticos ({len(resultado['erros_criticos'])})",
    ]
    if resultado["erros_criticos"]:
        for item in resultado["erros_criticos"]:
            linhas.append(f"- **[{item['regra']}]** `{item['caminho']}`: {item['mensagem']}")
    else:
        linhas.append("- Nenhum erro critico.")

    linhas.append("")
    linhas.append(f"## Alertas ({len(resultado['alertas'])})")
    if resultado["alertas"]:
        for item in resultado["alertas"]:
            linhas.append(f"- **[{item['regra']}]** `{item['caminho']}`: {item['mensagem']}")
    else:
        linhas.append("- Nenhum alerta.")

    linhas.append("")
    linhas.append(f"## Aprovados ({len(resultado['aprovados'])})")
    for item in resultado["aprovados"]:
        linhas.append(f"- {item}")

    linhas.append("")
    return "\n".join(linhas)


def imprimir_resumo(resultado: dict[str, Any]) -> None:
    print("=" * 72)
    print(
        f"AUDITORIA DE ASSETS TECNICOS | PERFIL: {resultado['perfil'].upper()} | "
        f"STANDALONE: {'SIM' if resultado['standalone'] else 'NAO'}"
    )
    print(f"Alvo: {resultado['alvo']}")
    print(f"Arquivos auditados: {resultado['estatisticas']['arquivos_auditados']}")
    print("-" * 72)
    print(f"ERROS CRITICOS ({len(resultado['erros_criticos'])}):")
    if resultado["erros_criticos"]:
        for item in resultado["erros_criticos"]:
            print(f"  [BLOQUEIO] [{item['regra']}] {item['caminho']}: {item['mensagem']}")
    else:
        print("  Nenhum.")

    print(f"\nALERTAS ({len(resultado['alertas'])}):")
    if resultado["alertas"]:
        for item in resultado["alertas"]:
            print(f"  [ALERTA]   [{item['regra']}] {item['caminho']}: {item['mensagem']}")
    else:
        print("  Nenhum.")

    print(f"\nAPROVADOS ({len(resultado['aprovados'])}):")
    for item in resultado["aprovados"]:
        print(f"  [OK]       {item}")
    print("=" * 72)


def salvar_saida(resultado: dict[str, Any], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() == ".md":
        out_path.write_text(formatar_markdown(resultado), encoding="utf-8")
    else:
        out_path.write_text(json.dumps(resultado, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auditoria tecnica de imagens, HTML/Markdown, standalone offline, WCAG e SVGs."
    )
    parser.add_argument("--alvo", required=True, help="Arquivo ou pasta a auditar (somente leitura).")
    parser.add_argument(
        "--perfil",
        choices=["curvo", "labgens", "generico"],
        default="curvo",
        help="Perfil editorial: curvo (padrao), labgens ou generico.",
    )
    parser.add_argument(
        "--standalone",
        action="store_true",
        help="Exige HTML 100% offline sem dependencias externas ou caminhos relativos quebrados.",
    )
    parser.add_argument("--out", default="", help="Caminho opcional de saida (.json ou .md).")
    args = parser.parse_args()

    alvo = Path(args.alvo).expanduser().resolve()
    resultado = auditar_alvo(alvo, args.perfil, args.standalone)
    imprimir_resumo(resultado)

    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        salvar_saida(resultado, out_path)
        print(f"Relatorio salvo em: {out_path}")

    return 1 if resultado["erros_criticos"] else 0


if __name__ == "__main__":
    sys.exit(main())
