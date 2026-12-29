#!/usr/bin/env python3
import re
import sys
from pathlib import Path


def audit(html_path: Path) -> int:
    html = html_path.read_text(encoding="utf-8")
    errors = []

    # 1. Mobile & iPhone Safari obrigatorios
    required = [
        ("viewport-fit=cover", "Meta viewport sem viewport-fit=cover (bug iPhone Safari)"),
        ("100dvh", "Sem 100dvh para viewport dinamica no iOS"),
        ("visualViewport", "Sem suporte a window.visualViewport no resize"),
        ("text-size-adjust", "Sem -webkit-text-size-adjust: 100%"),
        ("safe-area-inset", "Sem safe-area-inset para notch/home bar"),
        ("overflow-x: hidden", "Sem overflow-x: hidden para evitar rolagem lateral"),
        ("orientationchange", "Sem listener orientationchange"),
    ]
    for token, msg in required:
        if token not in html:
            errors.append(f"[MOBILE/SAFARI] {msg}")

    if "Math.max(0.25" in html:
        errors.append("[MOBILE/SAFARI] Piso Math.max(0.25, ...) detectado (estoura 480px em iPhone 390px)")

    # 2. Respiro de logo (Sistema de Marca)
    for m in re.finditer(r"\.logo-specimen\s+img\s*\{([^}]*)\}", html, re.S):
        block = m.group(1)
        mw = re.search(r"max-width:\s*(\d+)%", block)
        if mw and int(mw.group(1)) > 52:
            errors.append(f"[RESPIRO] .logo-specimen img com max-width {mw.group(1)}% (limite alto padrao: <= 48%)")

    # 3. Botoes de download de logos e fontes
    if "download" not in html.lower() and ".zip" not in html.lower():
        errors.append("[DOWNLOADS] Nenhum botao/link de download de logos (ZIP/arquivos) encontrado")
    if "fonts.google.com/specimen/" not in html:
        errors.append("[DOWNLOADS] Nenhum link de download para as fontes oficiais encontrado")

    # 4. Zero travessoes em texto visivel basico
    visible = re.sub(r"<style[^>]*>.*?</style>|<script[^>]*>.*?</script>", "", html, flags=re.S | re.I)
    visible = re.sub(r"<!--.*?-->", "", visible, flags=re.S)
    if "\u2014" in visible or "\u2013" in visible:
        errors.append("[TEXTO] Travessao (em-dash/en-dash) detectado no HTML")

    if errors:
        print(f"FALHOU NA AUDITORIA ({len(errors)} problemas):")
        for e in errors:
            print(" -", e)
        return 1

    print(f"OK: {html_path.name} passou em todas as travas de alto padrao e iPhone Safari.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 scripts/auditar_brandbook.py <arquivo.html>")
        sys.exit(2)
    sys.exit(audit(Path(sys.argv[1]).expanduser().resolve()))
