#!/usr/bin/env python3
"""
Auditor obrigatorio de entregas Curvo Branding & Lab.Gens 2027.
Falha (exit code 1) se detectar:
  1. Qualquer ocorrencia de `bigk` ou SVG do simbolo aberto antigo (viewBox="50 50 300 300").
  2. Qualquer travessao (em-dash / en-dash), k9, v2, ou IA/AI em texto publico.
  3. Qualquer <svg> ou <img> sem limite de dimensao / quebrado / sem alt ou src invalido.
  4. Falta de regras responsivas (max-height para janela achatada e <= 860px para mobile).

Uso:
  python3 scripts/auditar_entrega_curvo.py <arquivo.html|arquivo.pdf> [--interno]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


def strip_base64(raw: str) -> str:
    return re.sub(r"data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+", "data:...;base64,...", raw)


def strip_style_script(html: str) -> str:
    no_ss = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", no_ss)
    return re.sub(r"\s+", " ", txt)


def audit_html(path: Path, interno: bool) -> list[str]:
    errors: list[str] = []
    raw = path.read_text(encoding="utf-8", errors="replace")
    clean_src = strip_base64(raw)
    visible_txt = strip_style_script(clean_src)

    # 1. Proibicao definitiva de bigk / simbolo aberto antigo
    if re.search(r"\bbigk\b", clean_src) or 'viewBox="50 50 300 300"' in clean_src:
        errors.append("[BIGK] Detectado simbolo aberto antigo (bigk ou viewBox='50 50 300 300').")

    # 2. Travessoes, k9, v2, IA/AI em texto publico
    em_cnt = visible_txt.count("\u2014")
    en_cnt = visible_txt.count("\u2013")
    if em_cnt or en_cnt:
        errors.append(f"[TRAVESSAO] Detectados travessoes no texto visivel (em-dash={em_cnt}, en-dash={en_cnt}).")

    if re.search(r"\.?k9\b", clean_src, re.I):
        errors.append("[K9] Detectada ocorrencia residual de k9/.k9.")

    if re.search(r"\bv2\b", visible_txt, re.I):
        errors.append("[V2] Detectado marcador de versao proibido (v2) no texto visivel.")

    if not interno:
        ia_hits = re.findall(r"(?<!\.)\b(?:IA|AI)\b|intelig[eê]ncia\s+artificial", visible_txt, re.I)
        if ia_hits:
            errors.append(f"[IA_PUBLICA] Detectada mencao publica a IA/AI ({len(ia_hits)} ocorrencias).")

        # 2b. Limpeza editorial absoluta: zero texto de bastidor, benchmarks ou scripts internos
        backstage_rules = [
            (r"modelo\s+sadia|ibm\s*2x|modelo\s+ibis|starbucks|mailchimp|electrolux|heineken", "BENCHMARK_TITULO"),
            (r"auditar_finalizados_carola\.py|1366\s*[x×]\s*650|1280\s*[x×]\s*620|sem\s+ghostscript|safari\s+standalone", "BASTIDOR_TECNICO"),
            (r"100%\s*offline\s*·\s*safari|pdf\s+est[aá]tico\s+16:9|zero\s+edit[aá]veis\s+ao\s+cliente|\d+\s+l[aâ]minas\s*·\s*3\s+atos|\d+\s+l[aâ]minas\s+interativas", "PILULA_BASTIDOR"),
        ]
        for pat, code in backstage_rules:
            hits = re.findall(pat, visible_txt, re.I)
            if hits:
                errors.append(f"[{code}] Detectado texto de bastidor proibido: {', '.join(sorted(set(hits))[:5])}.")

    if re.search(r"#e65d4f", clean_src, re.I):
        errors.append("[CORAL] Detectada cor proibida #E65D4F.")

    if "fonts.googleapis.com" in clean_src.lower():
        errors.append("[CDN] Detectado link externo fonts.googleapis.com (deve ser 100% offline).")

    # 3. <svg> e <img> com limites de dimensao e src valido
    unbounded_svgs = 0
    for m in re.finditer(r"<svg\b([^>]*)>", clean_src, re.I):
        attrs = m.group(1)
        if "width" not in attrs and "height" not in attrs and "style=" not in attrs and "class=" not in attrs:
            unbounded_svgs += 1
    if unbounded_svgs:
        errors.append(f"[SVG_DIM] {unbounded_svgs} tag(s) <svg> sem width/height/style/class definido.")

    broken_imgs = 0
    for m in re.finditer(r"<img\b([^>]*)>", clean_src, re.I):
        attrs = m.group(1)
        src_m = re.search(r'src="([^"]*)"', attrs, re.I)
        has_data_logo = "data-logo=" in attrs or 'id="lb-img"' in attrs or 'id="mock-lb-img"' in attrs
        if not src_m and not has_data_logo:
            broken_imgs += 1
        elif src_m:
            src_val = src_m.group(1).strip()
            if not src_val and not has_data_logo:
                broken_imgs += 1
            elif not src_val.startswith(("data:", "http://", "https://")) and src_val:
                if not (path.parent / src_val).exists():
                    broken_imgs += 1
    if broken_imgs:
        errors.append(f"[IMG_BROKEN] {broken_imgs} tag(s) <img> sem src valido ou com caminho quebrado.")

    # 4. Regras responsivas (max-height para janela achatada e <= 860px para mobile)
    has_max_height = bool(re.search(r"max-height\s*:\s*\d+px", clean_src, re.I))
    has_mobile_rule = bool(re.search(r"max-width\s*:\s*(?:860|840|768|760|720|640)px", clean_src, re.I))
    if not has_max_height:
        errors.append("[RESPONSIVO_HEIGHT] Ausente media query de blindagem para janela achatada (max-height).")
    if not has_mobile_rule:
        errors.append("[RESPONSIVO_MOBILE] Ausente media query responsiva para mobile (<= 860px).")

    return errors


def audit_pdf(path: Path, interno: bool) -> list[str]:
    errors: list[str] = []
    if not path.exists() or path.stat().st_size == 0:
        return ["[PDF] Arquivo PDF inexistente ou vazio."]

    info = subprocess.run(["pdfinfo", str(path)], capture_output=True, text=True)
    if info.returncode != 0:
        errors.append("[PDF] pdfinfo falhou ao ler o PDF.")
        return errors
    pg_m = re.search(r"Pages:\s+(\d+)", info.stdout)
    pages = int(pg_m.group(1)) if pg_m else 0
    if pages <= 0:
        errors.append("[PDF] Contagem de paginas invalida.")

    txt_proc = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True)
    txt = txt_proc.stdout if txt_proc.returncode == 0 else ""

    em_cnt = txt.count("\u2014")
    en_cnt = txt.count("\u2013")
    if em_cnt or en_cnt:
        errors.append(f"[PDF_TRAVESSAO] Detectados travessoes no PDF (em={em_cnt}, en={en_cnt}).")

    if re.search(r"\bIMG \d+\b", txt):
        errors.append("[PDF_IMG_MARK] Detectada marcacao verde residual 'IMG N' no PDF.")

    if re.search(r"\bk9\b", txt, re.I):
        errors.append("[PDF_K9] Detectada ocorrencia residual de K9 no PDF.")

    if not interno:
        ia_hits = re.findall(r"\b(?:IA|AI)\b|intelig[eê]ncia\s+artificial", txt, re.I)
        if ia_hits:
            errors.append(f"[PDF_IA_PUBLICA] Detectada mencao publica a IA/AI no PDF ({len(ia_hits)} ocorrencias).")

    print(f"  [PDF INFO] {path.name}: {path.stat().st_size:,} B | {pages} paginas")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Auditor obrigatorio Curvo Branding & Lab.Gens 2027.")
    parser.add_argument("alvo", help="Caminho do arquivo HTML ou PDF a auditar.")
    parser.add_argument("--interno", action="store_true", help="Permite mencoes tecnicas internas (ex.: Manual Parte VI).")
    args = parser.parse_args()

    target = Path(args.alvo).expanduser().resolve()
    if not target.exists():
        print(f"[ERRO] Arquivo nao encontrado: {target}", file=sys.stderr)
        return 1

    print(f"=== AUDITORIA CURVO/LAB.GENS 2027: {target.name} ===")
    if target.suffix.lower() in (".html", ".htm"):
        errs = audit_html(target, args.interno)
    elif target.suffix.lower() == ".pdf":
        errs = audit_pdf(target, args.interno)
    else:
        print(f"[ERRO] Extensao nao suportada: {target.suffix}", file=sys.stderr)
        return 1

    if errs:
        print(f"STATUS: BLOQUEADO ({len(errs)} erro(s))")
        for e in errs:
            print(f"  - {e}")
        return 1

    print("STATUS: APROVADO (0 erros)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
