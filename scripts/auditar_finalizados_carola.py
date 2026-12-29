#!/usr/bin/env python3
"""
Auditoria de higiene, governanca e estrutura em pastas 05_FINALIZADOS/.

Regras:
- Modo labgens: bloqueia editaveis (.psd, .ai, .aep, .prproj, .indd) em qualquer nivel.
- Modo curvo: bloqueia .psd, .aep, .prproj, .indd; permite .ai e .pdf de base de
  producao somente dentro de subpasta BASE_PRODUCAO/.
- Higiene da Carola: sinaliza lixo de sistema/rascunho e arquivos soltos na raiz.
- Estrutura: em pastas 05_FINALIZADOS/ completas, valida separacao Brandbook vs Guide Visual.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path
from typing import Any


EDITAVEIS_TODOS = {".psd", ".ai", ".aep", ".prproj", ".indd"}
EDITAVEIS_CURVO_BLOQUEADOS = {".psd", ".aep", ".prproj", ".indd"}

LIXO_SISTEMA = {".ds_store", "thumbs.db", "desktop.ini"}
TERMOS_RASCUNHO = (
    "teste",
    "rascunho",
    "backup",
    "v" + "2",
    "final_final",
    "final-final",
    "copia",
)
EXTENSOES_LIXO = {".tmp", ".bak", ".swp", ".orig"}

EXTENSOES_ASSET_RAIZ = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".svg",
    ".eps",
    ".ttf",
    ".otf",
    ".woff",
    ".woff2",
    ".zip",
}

PDF_BASE_PRODUCAO_HINTS = (
    "base_producao",
    "base-producao",
    "base_de_producao",
    "producao",
    "editavel",
    "matriz",
    "curvas_base",
    "fechamento",
)


def tem_pasta_ancestral(rel_path: Path, nome_alvo: str) -> bool:
    alvo_upper = nome_alvo.upper()
    return any(parte.upper() == alvo_upper for parte in rel_path.parts[:-1])


def eh_pdf_base_producao(nome_arquivo: str) -> bool:
    stem = Path(nome_arquivo).stem.lower()
    return any(hint in stem for hint in PDF_BASE_PRODUCAO_HINTS)


def eh_lixo_nome(nome: str) -> str | None:
    lower = nome.lower()
    if lower in LIXO_SISTEMA:
        return "arquivo de sistema"
    if lower.startswith("~$"):
        return "arquivo temporario do Office/Adobe"
    if Path(lower).suffix in EXTENSOES_LIXO:
        return "arquivo temporario ou backup"
    for termo in TERMOS_RASCUNHO:
        if termo == "v" + "2":
            if re.search(r"(?:^|[^a-z0-9])" + ("v" + "2") + r"(?:[^a-z0-9]|$)", lower):
                return "nome com marcador de versao proibido"
        elif termo in lower:
            return f"nome de rascunho ou copia ({termo})"
    if fnmatch.fnmatch(lower, "*final_final*") or fnmatch.fnmatch(lower, "*final final*"):
        return "nome redundante de rascunho final"
    return None


def detectar_pasta_finalizados_completa(pasta: Path, subpastas_raiz: list[Path]) -> bool:
    nome_upper = pasta.name.upper()
    if "05_FINALIZADOS" in nome_upper or nome_upper == "FINALIZADOS":
        return True
    nomes_sub = [p.name.upper() for p in subpastas_raiz]
    return any("BRANDBOOK" in n or "GUIDE" in n for n in nomes_sub)


def auditar_pasta(pasta: Path, modo: str) -> dict[str, Any]:
    erros_criticos: list[dict[str, str]] = []
    alertas: list[dict[str, str]] = []
    aprovados: list[str] = []

    if not pasta.exists() or not pasta.is_dir():
        erros_criticos.append(
            {
                "regra": "ALVO",
                "caminho": str(pasta),
                "mensagem": "Pasta alvo nao encontrada ou nao e um diretorio valido.",
            }
        )
        return {
            "pasta": str(pasta),
            "modo": modo,
            "erros_criticos": erros_criticos,
            "alertas": alertas,
            "aprovados": aprovados,
            "estatisticas": {"arquivos_inspecionados": 0, "subpastas": 0},
        }

    todos_itens = sorted(pasta.rglob("*"))
    arquivos = [p for p in todos_itens if p.is_file()]
    subpastas = [p for p in todos_itens if p.is_dir()]
    subpastas_raiz = sorted([p for p in pasta.iterdir() if p.is_dir()])
    arquivos_raiz = sorted([p for p in pasta.iterdir() if p.is_file()])

    # 1. Regra de editaveis e higiene em todos os arquivos
    editaveis_bloqueados = 0
    ai_em_base_producao = 0
    lixo_encontrado = 0

    for arq in arquivos:
        rel = arq.relative_to(pasta)
        ext = arq.suffix.lower()
        em_base_producao = tem_pasta_ancestral(rel, "BASE_PRODUCAO")

        # a) Editaveis
        if modo == "labgens":
            if ext in EDITAVEIS_TODOS:
                editaveis_bloqueados += 1
                erros_criticos.append(
                    {
                        "regra": "EDITAVEIS_LABGENS",
                        "caminho": str(rel),
                        "mensagem": f"Arquivo editavel ({ext}) proibido no modo labgens.",
                    }
                )
        else:
            if ext in EDITAVEIS_CURVO_BLOQUEADOS:
                editaveis_bloqueados += 1
                erros_criticos.append(
                    {
                        "regra": "EDITAVEIS_CURVO",
                        "caminho": str(rel),
                        "mensagem": f"Arquivo editavel ({ext}) proibido no modo curvo.",
                    }
                )
            elif ext == ".ai":
                if em_base_producao:
                    ai_em_base_producao += 1
                else:
                    editaveis_bloqueados += 1
                    erros_criticos.append(
                        {
                            "regra": "EDITAVEIS_CURVO",
                            "caminho": str(rel),
                            "mensagem": "Arquivo .ai permitido apenas dentro de BASE_PRODUCAO/.",
                        }
                    )
            elif ext == ".pdf" and eh_pdf_base_producao(arq.name) and not em_base_producao:
                editaveis_bloqueados += 1
                erros_criticos.append(
                    {
                        "regra": "BASE_PRODUCAO_CURVO",
                        "caminho": str(rel),
                        "mensagem": "PDF de base de producao deve ficar dentro de BASE_PRODUCAO/.",
                    }
                )

        # b) Higiene da Carola (lixo de bastidor)
        motivo_lixo = eh_lixo_nome(arq.name)
        if motivo_lixo:
            lixo_encontrado += 1
            alertas.append(
                {
                    "regra": "HIGIENE_CAROLA",
                    "caminho": str(rel),
                    "mensagem": f"Lixo de bastidor detectado ({motivo_lixo}).",
                }
            )

    if editaveis_bloqueados == 0:
        if modo == "curvo" and ai_em_base_producao > 0:
            aprovados.append(
                f"Regra de editaveis ({modo}): zero bloqueios ({ai_em_base_producao} arquivo(s) .ai isolados corretamente em BASE_PRODUCAO/)."
            )
        else:
            aprovados.append(f"Regra de editaveis ({modo}): nenhum arquivo editavel proibido encontrado.")

    if lixo_encontrado == 0:
        aprovados.append("Higiene da Carola: nenhum arquivo temporario, de sistema ou rascunho encontrado.")

    # c) Arquivos soltos na raiz que deveriam estar em ASSETS/ ou BASE_PRODUCAO/
    soltos_raiz = 0
    if subpastas_raiz:
        for arq in arquivos_raiz:
            ext = arq.suffix.lower()
            if ext in EXTENSOES_ASSET_RAIZ:
                soltos_raiz += 1
                alertas.append(
                    {
                        "regra": "RAIZ_SOLTA",
                        "caminho": arq.name,
                        "mensagem": "Arquivo de asset solto na raiz; mova para ASSETS/ ou BASE_PRODUCAO/.",
                    }
                )
    if soltos_raiz == 0:
        aprovados.append("Organizacao da raiz: nenhum arquivo de asset solto indevidamente.")

    # d) Estrutura Brandbook vs. Guide Visual (apenas em pasta 05_FINALIZADOS completa)
    if detectar_pasta_finalizados_completa(pasta, subpastas_raiz):
        nomes_upper = [p.name.upper() for p in subpastas_raiz]
        esperadas = [
            ("01_BRANDBOOK", "BRANDBOOK"),
            ("02_GUIDE_VISUAL", "GUIDE"),
            ("03_LOGO", "LOGO"),
            ("04_FONTES", "FONTE"),
        ]
        faltando = []
        for rotulo, chave in esperadas:
            if not any(chave in n for n in nomes_upper):
                faltando.append(rotulo)

        if faltando:
            alertas.append(
                {
                    "regra": "ESTRUTURA_FINALIZADOS",
                    "caminho": pasta.name,
                    "mensagem": "Pastas principais ausentes ou fora do padrao numerado: " + ", ".join(faltando),
                }
            )
        else:
            aprovados.append("Estrutura 05_FINALIZADOS/: pastas principais esperadas presentes.")

        # Verifica mistura de Brandbook Completo com Guide Visual Tecnico na mesma subpasta
        mistura_encontrada = False
        pastas_para_checar = [pasta] + subpastas
        for sub in pastas_para_checar:
            arquivos_sub = [a.name.lower() for a in sub.iterdir() if a.is_file()]
            tem_brandbook = any("brandbook" in n for n in arquivos_sub)
            tem_guide = any(("guide" in n or "guia" in n) for n in arquivos_sub)
            if tem_brandbook and tem_guide:
                mistura_encontrada = True
                rel_sub = "." if sub == pasta else str(sub.relative_to(pasta))
                alertas.append(
                    {
                        "regra": "SEPARACAO_BRANDBOOK_GUIDE",
                        "caminho": rel_sub,
                        "mensagem": "Brandbook Completo e Guide Visual Tecnico misturados na mesma pasta.",
                    }
                )
        if not mistura_encontrada:
            aprovados.append("Separacao editorial: Brandbook Completo e Guide Visual Tecnico nao estao misturados.")

    return {
        "pasta": str(pasta),
        "modo": modo,
        "erros_criticos": erros_criticos,
        "alertas": alertas,
        "aprovados": aprovados,
        "estatisticas": {
            "arquivos_inspecionados": len(arquivos),
            "subpastas": len(subpastas),
        },
    }


def formatar_markdown(resultado: dict[str, Any]) -> str:
    linhas = [
        "# Relatorio de Auditoria 05_FINALIZADOS (Higiene da Carola)",
        "",
        f"- **Pasta auditada:** `{resultado['pasta']}`",
        f"- **Modo:** `{resultado['modo']}`",
        f"- **Arquivos inspecionados:** {resultado['estatisticas']['arquivos_inspecionados']}",
        f"- **Subpastas:** {resultado['estatisticas']['subpastas']}",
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
    print(f"AUDITORIA 05_FINALIZADOS | MODO: {resultado['modo'].upper()}")
    print(f"Pasta: {resultado['pasta']}")
    print(
        f"Arquivos inspecionados: {resultado['estatisticas']['arquivos_inspecionados']} | "
        f"Subpastas: {resultado['estatisticas']['subpastas']}"
    )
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
        description="Audita pastas 05_FINALIZADOS/ quanto a editaveis, higiene da Carola e estrutura."
    )
    parser.add_argument("--pasta", required=True, help="Caminho da pasta a auditar (somente leitura).")
    parser.add_argument(
        "--modo",
        choices=["labgens", "curvo"],
        default="labgens",
        help="Perfil de governanca: labgens (padrao) ou curvo.",
    )
    parser.add_argument(
        "--out",
        default="",
        help="Caminho opcional de saida para relatorio (.json ou .md).",
    )
    args = parser.parse_args()

    pasta = Path(args.pasta).expanduser().resolve()
    resultado = auditar_pasta(pasta, args.modo)
    imprimir_resumo(resultado)

    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        salvar_saida(resultado, out_path)
        print(f"Relatorio salvo em: {out_path}")

    return 1 if resultado["erros_criticos"] else 0


if __name__ == "__main__":
    sys.exit(main())
