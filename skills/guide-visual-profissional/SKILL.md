---
name: guide-visual-profissional
description: >-
  Manual técnico objetivo e rápido de consulta da identidade visual (Brand Visual Guide):
  versões de logo, grade de construção, área de proteção, redução mínima, usos incorretos,
  paleta completa (HEX/RGB/CMYK), tipografia, aplicações e botões clicáveis de download de
  assets. Ative quando o cliente pedir Guide Visual, Manual de Marca técnico ou guia rápido.
source: https://github.com/SkillMedev/brand-visual-identity
author: SkillMedev (adaptado para padrao tecnico do estudio)
---

# Guide Visual Profissional (Manual Técnico de Identidade Visual)

Skill baseada em `SkillMedev/brand-visual-identity` ([referência original](./references/brand-guidelines-original.md)) e estruturada como **manual técnico objetivo, escaneável e pronto para consulta rápida** por designers, fornecedores, gráficas e desenvolvedores.

Diferente do **Brandbook completo** (que aprofunda estratégia, manifesto e narrativa editorial em múltiplos spreads), o **Guide Visual** prioriza precisão técnica, medidas exatas e aplicação imediata sem texto inflado.

---

## Regras Obrigatórias do Estúdio (NÃO NEGOCIÁVEIS)

1. **Fidelidade absoluta ao `brand.json`**: quando partir de uma apresentação existente, execute primeiro [`skills/apresentacao-para-brandbook/SKILL.md`](../apresentacao-para-brandbook/SKILL.md) para extrair o `brand.json` real. Nunca invente códigos HEX/RGB/CMYK, fontes ou proporções ausentes no material original; marque lacunas para confirmação do usuário.
2. **Links e Botões de Download Obrigatórios**: mapeie todos os links externos fornecidos pelo usuário (ex.: Dropbox/Drive da logo na seção de Marca, download das fontes na seção de Tipografia, pasta de templates/mockups na seção de Aplicações).
   - No HTML standalone: renderize botões limpos com `<a href="..." target="_blank" rel="noopener noreferrer">` para abrir sempre em nova aba.
   - Nos PDFs (Alta e Low): todos os botões e links **devem continuar sendo hiperlinks clicáveis vetoriais reais** (nunca rasterize textos ou botões).
3. **HTML Standalone + 3 Entregáveis**: construa o HTML seguindo [`skills/html-standalone/SKILL.md`](../html-standalone/SKILL.md) e exporte sempre `*-standalone.html`, `*-alta.pdf` e `*-low.pdf` via `python3 scripts/exportar_branding.py <guide.html>`.
4. **Acabamento Profissional Anti-IA**: zero travessões (`—`/`–`), zero emojis e zero clichês de IA (aplique [`skills/texto-humano/SKILL.md`](../texto-humano/SKILL.md)). Priorize grid técnico limpo, hierarquia tipográfica rigorosa e respiro visual.

---

## Estrutura Técnica Padrão do Guide Visual

Organize o documento em seções curtas, diretas e fáceis de consultar (formato paisagem 16:9 ou páginas técnicas padronizadas com `@page`):

### 1. Capa e Índice Rápido
- Nome da marca, versão do manual, mês/ano e sumário clicável (âncoras internas).

### 2. Sistema de Logo (Marca)
- **Assinatura principal** e **variações aprovadas** (horizontal, vertical/empilhada, símbolo isolado/monograma, versão monocromática preta e versão negativa branca).
- **Aplicação sobre fundos**: quais fundos são aprovados (claro, escuro, cor institucional, fotografia com contraste mínimo).
- **Botão externo (quando fornecido pelo usuário)**: `Baixar arquivos da logo` (`target="_blank" rel="noopener noreferrer"`).

### 3. Grade de Construção e Proporções
- Malha construtiva em unidade modular (`x`), mostrando relações de largura, altura, alinhamento óptico e distância entre símbolo e tipografia.
- Sempre vetorizada em SVG nítido (nunca screenshot borrado).

### 4. Área de Proteção (Respiro) e Redução Mínima
- **Área de proteção**: zona livre obrigatória ao redor da marca definida em múltiplos de `x` (nenhum texto, borda ou elemento gráfico pode invadir essa margem).
- **Redução mínima**: tamanho mínimo garantido para legibilidade em **Digital (`px`)** e **Impresso (`mm`)**, tanto para a assinatura completa quanto para o símbolo reduzido (favicon / avatar).

### 5. Usos Incorretos (Proibições Visuais)
- Grade objetiva de exemplos reais do que **não fazer** (cada item com rótulo curto e objetivo):
  - Distorcer ou achatar proporções;
  - Alterar cores fora da paleta oficial;
  - Aplicar sombras pesadas, brilhos, contornos ou gradientes não previstos;
  - Rotacionar ou reorganizar símbolo e tipografia;
  - Aplicar sobre fundos sem contraste suficiente;
  - Invadir a área de proteção ou usar abaixo da redução mínima.

### 6. Paleta Cromática Completa
- Divisão clara entre **Cores Principais**, **Cores Secundárias / Apoio** e **Neutros**.
- Para cada swatch, exibir obrigatoriamente:
  - Nome do papel semântico (ex.: Primária, Fundo, Texto, Acento);
  - **HEX** (web/digital);
  - **RGB** (telas);
  - **CMYK** (impressão gráfica);
  - Pantone (apenas se fornecido oficialmente no material da marca);
  - Nota objetiva de **contraste WCAG** (quais combinações passam para texto normal e texto grande).
- Barra visual de **proporção de uso** (ex.: 60% neutro / 30% cor base / 10% acento).

### 7. Sistema Tipográfico
- **Fonte Primária (Display / Títulos)** e **Fonte Secundária (Texto / Interface)** com espécime real (`Aa Bb Cc 0123456789`), pesos aprovados e fallback do sistema.
- Tabela enxuta de **hierarquia tipográfica** (H1, H2, H3, Corpo, Legenda: família, peso, tamanho, line-height, tracking).
- **Botão externo (quando fornecido pelo usuário)**: `Baixar fontes da marca` (`target="_blank" rel="noopener noreferrer"`).

### 8. Elementos de Apoio e Direção de Imagens (quando aplicável)
- Grafismos, padrões, estilo de iconografia (traço, cantos, preenchimento) e diretrizes objetivas de fotografia (luz, enquadramento, tratamento de cor).

### 9. Aplicações Essenciais (Do / Don't)
- 2 a 4 mockups ou aplicações reais da marca presentes no `brand.json` (papelaria, social, digital, embalagem ou sinalização) demonstrando o sistema em uso coerente.
- **Botão externo (quando fornecido pelo usuário)**: `Acessar templates e mockups` (`target="_blank" rel="noopener noreferrer"`).

### 10. Resumo de Voz e Escrita (Opcional e Conciso)
- Se a marca possuir diretrizes verbais na apresentação/brief, incluir 1 página direta com: 3 a 4 traços de personalidade (*É X, não Y*) e tabela curta *Diga isso / Não diga isso* (baseado em [`references/brand-guidelines-original.md`](./references/brand-guidelines-original.md)).

---

## Checklist Final Antes da Exportação

- [ ] Todos os valores HEX, RGB, CMYK e nomes de fontes conferem 100% com o `brand.json`.
- [ ] Todos os links externos solicitados pelo usuário estão presentes em botões limpos com `target="_blank" rel="noopener noreferrer"`.
- [ ] Texto 100% vetorial, sem travessões, sem emojis e sem clichês de IA.
- [ ] Exportado com `python3 scripts/exportar_branding.py` gerando `*-standalone.html`, `*-alta.pdf` e `*-low.pdf` com links clicáveis verificados.


## Regras de Direção de Arte e Entrega de Marcas de Alto Padrão

- **Respiro e escala contida (luxo silencioso):** marcas de alto padrão nunca tentam preencher todo o quadrado, card ou palco. A logo ou símbolo deve ocupar no máximo **35% a 48% da largura** (ou **32% a 42% da altura** em símbolos/monogramas) do seu contêiner, com padding generoso (**24% a 32%** ao redor).
- **Botões clicáveis de download no brandbook (obrigatório):** todo brandbook HTML/PDF deve incluir botões discretos e clicáveis para baixar logos oficiais (ZIP/SVG/PNG/PDF), fontes tipográficas (Google Fonts ou pasta de fontes) e arquivos essenciais do kit da marca, preservando hiperlinks reais nos PDFs.
- **Social media com foco absoluto na imagem:** o feed deve priorizar a fotografia da obra/produto, sem cards fracos com texto grande sobre fundo liso e sem mockups de versões antigas da marca. Assinatura oficial aplicada pequena no canto inferior direito com contraste garantido (véu sutil quando necessário).
- **Entrega limpa em `05_FINALIZADOS/`:** na pasta finalizada do cliente entra apenas o arquivo final redondinho (1 único HTML autocontido offline + PDFs finais). O HTML fonte editável fica em `03_APR/` ou `02_ESTUDO/`, nunca duplicado junto do standalone.


## Trava Obrigatória de Brandbooks (Alto Padrão + iPhone Safari)

Antes de entregar ou rodar `scripts/exportar_branding.py`, rode obrigatoriamente:
`python3 scripts/auditar_brandbook.py <caminho/brandbook.html>`

Regras permanentes auditadas (nunca pular):
- **Respiro e escala contida:** marcas de alto padrão nunca preenchem o quadrado todo. Logo/símbolo ocupa no máximo **35% a 48% da largura** (ou **32% a 42% da altura** em símbolos) com **24% a 32% de padding** ao redor.
- **Botões clicáveis de download:** todo brandbook HTML/PDF inclui botões para baixar logos oficiais (ZIP/SVG/PNG/PDF) e fontes tipográficas (Google Fonts ou pasta local), preservados como links vetoriais nos PDFs.
- **Social media 100% focado na imagem:** sem cards fracos com texto grande sobre fundo liso e sem mockups com marcas antigas. Logo oficial pequena no canto inferior direito com contraste garantido.
- **Mobile e iPhone Safari sem bug:** obrigatório `viewport-fit=cover`, `100dvh`, `visualViewport`, `-webkit-text-size-adjust: 100%`, `safe-area-inset`, `overflow-x: hidden`, `orientationchange` e escala mínima `<= 0.14` (nunca `0.25`, que estoura iPhone 390px). No `@media print`, zerar `box-shadow` e `filter`.
- **Entrega limpa em `05_FINALIZADOS/`:** na pasta finalizada do cliente entra apenas **1 HTML autocontido offline redondinho** + PDFs finais. O HTML fonte editável fica em `03_APR/` ou `02_ESTUDO/`.
- **Sumário e evolução da navegação:** todo brandbook HTML deve ter sumário clicável com todas as lâminas, contador (01 / N), barra de progresso, destaque da seção ativa e atalhos de teclado (ocultos no `@media print`).
- **Assinatura Curvo, Branding:** usar sempre o lockup completo (símbolo seta 45° + wordmark) acompanhado apenas de "por" (nunca "Identidade por").
