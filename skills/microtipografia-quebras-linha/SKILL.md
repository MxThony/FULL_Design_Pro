---
name: microtipografia-quebras-linha
description: >-
  Regras e auditoria automatizada de microtipografia e quebras de linha em português (PT-BR)
  para HTML/CSS antes de exportar PDFs. Elimina palavras órfãs, viúvas curtas, preposições e
  artigos pendurados no fim da linha, e quebras indevidas em nomes de marca, termos compostos
  e números com unidade. Ative sempre ao criar ou revisar apresentações, brandbooks, guides
  visuais e sites.
author: Anthony Cândido Studio
---

# Microtipografia e Quebras de Linha (PT-BR)

Aplique estas regras em **toda entrega visual baseada em HTML/CSS** (apresentações 16:9, brandbooks, guides visuais, landing pages e sites) **antes** de exportar para PDF ou publicar.

O objetivo é eliminar quebras de linha acidentais que enfraquecem a leitura editorial: palavras soltas na última linha, preposições penduradas na margem direita e nomes compostos partidos ao meio.

---

## 1. Balanceamento de Linhas em CSS

Configure no CSS global:

```css
/* Títulos, headlines, chamadas de abertura e subtítulos curtos (até 3 linhas) */
h1, h2, h3, .t-display-xl, .t-display-lg, .t-display-md, .t-display-sm, .t-sub, .t-lead, .t-caption {
  text-wrap: balance;
}

/* Parágrafos corridos e textos longos */
p, .t-body, .t-body-sm, .def-text, li {
  text-wrap: pretty;
}
```

- Use `text-wrap: balance` em blocos curtos para distribuir o comprimento das linhas de forma visualmente harmônica.
- Use `text-wrap: pretty` em parágrafos corridos para evitar órfãs na última linha sem gerar buracos no meio do texto.
- Quando uma chamada curta continuar desequilibrada mesmo com `balance`, ajuste o `max-width` do contêiner ou insira `&nbsp;` estratégico.

---

## 2. Proibição de Palavras Órfãs e Viúvas

- **Palavra órfã:** última linha de um bloco multilinha contendo apenas **1 palavra solta**.
- **Viúva curta:** última linha de título, subtítulo, callout ou legenda com largura **menor que 22%** da linha anterior.
- **Como corrigir:**
  1. Primeiro, ajuste `max-width` do bloco de texto (reduzir 60px a 140px costuma redistribuir 2 linhas com equilíbrio).
  2. Se persistir, aplique `&nbsp;` entre as **duas últimas palavras** do bloco (quando o par combinado tiver até 26 caracteres, evitando compressão em colunas muito estreitas).
  3. Em casos extremos de títulos curtos, use `<br>` explícito em pausa sintática real (vírgula, ponto final ou antes de um novo sintagma).

---

## 3. Proibição de Conectivos Pendurados no Fim da Linha (PT-BR)

Nunca termine uma linha intermediária com artigo, preposição, conjunção ou monossílabo átono solto:

```text
a, o, as, os, de, da, do, das, dos, em, na, no, nas, nos,
e, ou, para, por, com, sem, que, um, uma, ao, aos, à, às, se, é
```

- **Regra:** ligue o conectivo à palavra seguinte com espaço inquebrável (`&nbsp;`).
  - Errado: `antes da` / `estratégia de marca.`
  - Certo: `antes&nbsp;da&nbsp;estratégia` / `de&nbsp;marca.`
- Em títulos e chamadas, priorize também não encerrar linha com travessão, dois-pontos órfãos ou barra inclinada solta.
- **Cuidado em colunas estreitas:** se muitos conectivos encadeados criarem estouro horizontal (`scrollWidth > clientWidth`), revise a largura da coluna ou ajuste a redação em vez de encadear `&nbsp;` indefinidamente.

---

## 4. Proteção de Termos Compostos, Marcas e Números com Unidade

Nunca deixe o navegador quebrar ao meio:

- **Nomes compostos de marca, submarcas e produtos:** use `&nbsp;` ou `<span style="white-space:nowrap">...</span>`.
- **Nomes de fontes e termos técnicos compostos** (ex.: nomes de duas palavras citados em manuais e especificações).
- **Símbolos e valores com unidade:**
  - `R$&nbsp;100`, `US$&nbsp;3&nbsp;bi`, `≈&nbsp;2045`, `~&nbsp;84&nbsp;anos`
  - `3&nbsp;mm`, `280&nbsp;px`, `122&nbsp;anos`, `4,5&nbsp;cm`
- **Datas ou siglas com número:** `20&nbsp;mm`, `16&nbsp;px`, `1ª&nbsp;onda`.

---

## 5. Auditoria Obrigatória Pré-PDF (Playwright)

Antes de gerar o PDF final de qualquer apresentação, brandbook, guide ou site, execute o auditor incluído nesta skill:

```bash
python3 scripts/auditar_microtipografia.py caminho/para/arquivo.html --viewport 1920x1080
```

Para salvar o relatório em JSON:

```bash
python3 scripts/auditar_microtipografia.py caminho/para/arquivo.html --json relatorio.json
```

O script abre o HTML no Chromium (Playwright), reconstrói as **linhas visuais reais** de cada bloco via `Range.getClientRects()` palavra por palavra e sinaliza:

1. **Conectivo PT-BR pendurado** no final de qualquer linha não-final.
2. **Palavra órfã** (1 palavra na última linha) em blocos multilinhas.
3. **Viúva curta** (última linha `< 22%` da largura da linha anterior) em títulos, subtítulos, leads e legendas.
4. **Quebra indevida** separando símbolo/número de sua unidade (`R$`, `US$`, `≈`, `~`, `mm`, `px`, `anos`, `bi`, `%`).
5. **Estouro horizontal** causado por excesso de `&nbsp;` (`scrollWidth > clientWidth + 2`).

**Fluxo de fechamento:**
1. Rodar `auditar_microtipografia.py` sobre o HTML renderizado (baseline).
2. Aplicar `text-wrap: balance` / `pretty`, `&nbsp;` nos conectivos e termos compostos, e ajustar `max-width` onde houver desequilíbrio.
3. Reexecutar `auditar_microtipografia.py` até zerar conectivos pendurados e órfãs em títulos, subtítulos, callouts e legendas.
4. Validar visualmente no navegador/PDF as seções corrigidas antes da entrega.
