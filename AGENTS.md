# Regras Permanentes de Agentes (`IA_automa-o`)

Este arquivo espelha [`GEMINI.md`](./GEMINI.md) para compatibilidade com múltiplos agentes (Antigravity, Gemini CLI, Codex, Claude Code).

## REGRAS INEGOCIÁVEIS CURVO BRANDING & LAB.GENS 2027
- **Identidade oficial sempre vence esboço antigo:** nunca copiar estética de esboço antigo da Carola (como títulos de capa gigantes de 168px) quando já existe o `brandbook-curvo-2027.html` aprovado. Seguir sempre a escala tipográfica, paleta (Mineral `#F6F6F4`, Grafite `#0D0D0D`, Floresta `#1E3A2F`, Sage `#8FB8A5`), lockup oficial F9 + wordmark e seta 45° `↗` (nunca piscando).
- **Proibição definitiva do símbolo aberto antigo (`bigk` / antigo K9):** proibido existir em qualquer arquivo ativo. Usar exclusivamente `05_FINALIZADOS/04_LOGO/curvo-simbolo-f9-*.svg`.
- **Regra de Fotografia e Ilustração Editorial:** toda imagem precisa ilustrar diretamente o assunto da página. Fotos editoriais devem seguir o padrão P&B de alto contraste da Curvo (deixando coloridos apenas mockups reais da própria marca em Mineral/Floresta). Proibido encher páginas com fotos genéricas ou aleatórias sem relação com o texto; quando a página for puramente técnica/tabela e não precisar de foto, usar diagramação editorial limpa com elementos da marca. Sempre comprimir/otimizar imagens para manter o HTML leve.
- **Regra de HTML Vivo e Responsivo:** Brandbooks e Guides Visuais usam motor interativo tela por tela (`.rail-nav`, teclado, wheel, blindagem anti-corte em janela achatada `1366×650`/`1280×620` + mobile `<= 860px` recomposto + `@media print`). Documentos longos (como o Manual de 6 Partes) mantêm leitura leve nas páginas internas, mas trazem capa principal e capas divisórias por Parte no padrão do Brandbook com animações editoriais calmas (F9 orbital sutil, seta `↗` suave sem piscar, barra de progresso/navegação por Parte para sensação clara de evolução).
- **Preservação e Higiene:** nunca apagar material original feito com a Carola (sempre preservar em `assets/originais_carola/`). Lab.Gens = segredo industrial (zero `.psd`/`.ai` entregues ao cliente); Curvo Branding = arquivos de base de produção apenas em `BASE_PRODUCAO/`. Zero travessões (`—`/`–`), zero `IA`/`AI`/`k9`/`v2` em peças públicas, zero coral/laranja `#E65D4F`, zero roxo/neon, zero emojis como ícone de UI.
- **Portão obrigatório antes de reportar "pronto":** rodar `scripts/auditar_entrega_curvo.py` e abrir visualmente os prints das páginas críticas.
- **Motor oficial obrigatório (`templates/curvo-curtain-engine/`):** todo HTML novo (Brandbook, Guide Visual, Proposta, Site, divisórias de Manual) DEVE injetar diretamente:
  1. `curvo-curtain.css/js` — rolagem **cortina sobre cortina** (lâmina nova sobe cobrindo a anterior, nunca empurrando; recuo sutil `scale(0.945)` + véu na lâmina de baixo), **topbar flutuante em pílula** com símbolo nítido (`20–26px`, nunca pontinho quebrado), **trilho lateral oficial `.rail-nav` + `.rail-dot`** exato do `brandbook-curvo-2027.html` (pontos `5px` -> `1.65x` ativo em Floresta `#1E3A2F` / Sage `#8FB8A5`, tooltip flutuante à esquerda, tema adaptativo claro/escuro automático), anti-clipping desktop curto (`1366×650`/`1280×620`), mobile `<= 860px` e `@media print` 16:9 limpo.
  2. `curvo-mockups-showcase.css/js` — **Carrossel de Mockups em camadas** no HTML (`mock-carousel`, card central `data-pos="0"` nítido, vizinhos `±1`/`±2` desfocados e clicáveis, setas, swipe horizontal e lightbox `×`/`‹`/`›`/`Esc`) que se desmonta automaticamente em **Grade Estática 3×2 Grande e Nítida** no `@media print`/PDF. **REGRA DE BLOQUEIO:** proibido usar grid estático simples com texto *"clique para ampliar"* em qualquer Brandbook ou Guide Visual. Proibido criar motor de rolagem próprio do zero.
- **Matriz Universal de Aplicação em Suportes & Ambientes (O Porquê — obrigatória em todo Brandbook e Guide Visual):** além dos exemplos prontos, todo Brandbook e Guide Visual DEVE incluir a matriz replicável de **Geometria do Suporte** (Cilíndrico/Curvo como copo, caneca e garrafa; Plano Vertical como caderno e sacola; Plano Horizontal Largo como desk mat e fachada; Têxtil & Costura; Micro-escala & Digital) e **Materialidade & Fundo** (Fundo Claro, Fundo Escuro, Substratos Especiais como vidro jateado, gravação a laser, hot-stamping e serigrafia 1 cor), explicando sempre o racional técnico (*por quê*) para qualquer novo objeto.
- **Limpeza editorial absoluta (Zero Copy de Bastidor):** Brandbooks, Guides Visuais e apresentações finais falam exclusivamente com voz editorial limpa de marca. Proibido incluir nas capas ou lâminas: `ATO 1`, `ATO 2`, `ATO 3`, pílulas técnicas de bastidor (`18 Lâminas · 3 Atos`, `18 lâminas organizadas por decisão de bancada`, `100% Offline · Safari`, `PDF Estático 16:9`, `Zero Editáveis ao Cliente`), códigos de pastas internas (`02_GUIDE_VISUAL`, `01_BRANDBOOK/`, `05_FINALIZADOS/`, `Fluxo 02_ESTUDO → APR → 05_FINALIZADOS`), nomes de referências/benchmarks em títulos (`Modelo Sadia`, `IBM 2x`, `Modelo ibis`, `Starbucks`, `Mailchimp`, `Electrolux`, `Heineken`), texto *"clique para ampliar"* e nomes de scripts ou matrizes de teste internos (`auditar_finalizados_carola.py`, `1366×650`, `1280×620`, `sem Ghostscript`, `Safari Standalone`). Capas devem conter apenas assinatura oficial, título limpo, subtítulo curto de 1 linha e ano.

## 1. Economia de Contexto
- Leia primeiro apenas [`skills/INDEX.md`](./skills/INDEX.md) e carregue skills completas sob demanda.

## 2. Atalhos Permanentes de Aulas no Obsidian (`play` / `pausar` / `encerrar`)

- **`play`** ou **`play <titulo>`** ou **`play <curso> | <modulo> | <titulo>`**:
  1. Inicie imediatamente em segundo plano (sem chamar `--stop` antes, pois o próprio `--play` encerra gravações ativas e preserva aulas pausadas):
     ```zsh
     .venv/bin/python -u scripts/anotar_aula.py --play "<argumentos_ou_vazio>"
     ```
     Presets fixos do `--play`: `--device "BlackHole"`, `--block-seconds 90`, `--llm ollama`, `--llm-model qwen2.5:7b`, `--finish-status concluida`. Se a aula anterior estiver pausada (`paused: true`) e nenhum novo título for passado, retoma exatamente a mesma aula de onde parou; caso contrário mantém último curso/módulo e auto-numera a próxima aula.
  2. Aguarde a confirmação `Gravando continuamente...` e informe o link da nota no Obsidian.

- **`pausar`**:
  1. Execute `.venv/bin/python scripts/anotar_aula.py --pause` (suspende a captura salvando o trecho parcial, mantém `status: em-andamento` e `paused: true` sem encerrar a nota).
  2. Confirme a pausa e informe que basta digitar `play` para retomar a mesma aula.

- **`encerrar`**:
  1. Execute `.venv/bin/python scripts/anotar_aula.py --stop` (envia `SIGINT` limpo ou fecha uma sessão pausada, aguarda o último bloco e marca `status: concluida`).
  2. Confirme o salvamento e informe o link da nota final no Obsidian.

## 3. Política Free-First & Proteção de Créditos (Google Flow / Kling / Magnific)
- O MCP `flow` roda com `FLOW_MCP_DEFAULT_MAX_CREDITS=0` (*quote-only* / *dry-run* para vídeos pagos; imagens **Nano Banana 3** custam `0` créditos).
- Ordem obrigatória: (1) gerar frames/rascunhos/imagens gratuitas primeiro (Nano Banana 3 / cota diária), (2) testar gratuito no Wan 2.2 quando aplicável, (3) só gastar créditos de vídeo no Flow (Veo/Omni), Kling ou Magnific após cotação e aprovação explícita do usuário.
- Nunca pedir senha nem tentar logar pelo usuário; para login no Flow, apenas abrir o Chrome dedicado (`npm --prefix /Users/macbookpro/mcp-servers/flow-mcp run login`) e avisar o usuário.

## 4. Roteamento de Executores no Mac (resumo)
Detalhes: [`skills/roteamento-agentes-local/SKILL.md`](./skills/roteamento-agentes-local/SKILL.md).
- **Aider Local** (`aider-local [skill]`, `flint-1.1`, custo zero): CSS/HTML, responsividade, refatoração mecânica, scripts simples, docs, `/ask`. Arquivos explícitos + caminho único.
- **OpenCode / Grok** (cotas free): paralelo, tarefas médias, segunda opinião. **`agy`** (cota semanal): arquitetura, bug multi-arquivo, revisão crítica, destravar o local.
- **Colab Pro**: renders pesados em `/content/work`.
- Aider: só `GEMINI.md` + `INDEX.md` fixos; 1 skill sob demanda. Hub no Drive é a única fonte.

## 5. Integridade de Entregáveis e Portais de Cliente (Anti-Gambiarra)
- Nunca montar artes ou Stories improvisados (fundo desfocado, logo fora de lugar ou texto chutado sobre foto errada) quando não existir arquivo oficial em `ENTREGA_CLIENTE_FINAL/`.
- Nunca sobrepor texto HTML/CSS em Stories ou artes estáticas que já tenham tipografia na própria imagem.
- Se faltar vídeo/arte final, exibir card tipográfico limpo ("Em produção") na paleta oficial do cliente e deixar qualquer aviso **fora** da área da arte.
- Respeitar estritamente o filtro de período/quinzena ativo (ex.: `quinzena=q1` mostra apenas Dias 01 a 15 em todas as abas; nunca vazar `Dia 16+`).
- No mobile, abrir simuladores em nova aba limpa, sem barras brancas do portal empilhadas sobre a barra estilo Instagram.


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

## Trilha de Auditoria Técnica e Pre-Mortem

Antes de aprovar entregas finais da Curvo Branding ou do Lab.Gens, acione [`agents/auditor-premortem.md`](./agents/auditor-premortem.md) e rode os 3 scripts CLI (somente leitura nos alvos) com `.venv/bin/python`:
- `scripts/auditar_finalizados_carola.py`: valida regra de editáveis (`--modo labgens` ou `--modo curvo` com `BASE_PRODUCAO/`), higiene da Carola e separação Brandbook vs. Guide Visual.
- `scripts/auditar_assets_tecnicos.py`: audita resoluções 2027/DPI via Pillow, regras editoriais e proibições por perfil (`--perfil curvo|labgens|generico`), modo `--standalone` offline, contraste WCAG 2.1 em `:root` e `viewBox` de SVGs.
- `scripts/capturar_qa_mobile.py`: captura screenshots e executa auditoria matemática via Playwright nos 5 viewports oficiais (`360x800`, `375x667`, `390x844`, `430x932` e `1440x900`).

## Padrão Permanente de Alto Volume — Constituição Mestre das 12 Regras Invioláveis (Curvo Branding & Lab.Gens 2027)

Consolidação definitiva de **todas as 12 regras obrigatórias** gravadas a partir de `CONSTITUICAO_ENTREGAS_CURVO_LABGENS.md` e `SPEC_PADRAO_ALTO_VOLUME_BRANDBOOKS_E_GUIDES.md`, aplicadas em **100% das entregas**: Brandbooks, Guides Visuais, Propostas Comerciais, Apresentações, Sites e Manuais, utilizando obrigatoriamente `templates/curvo-functional-signature/` (`curvo-curtain.css/js`, `curvo-mockups-showcase.css/js` e `curvo-qa-audit.mjs`).

### REGRA 1 — CAPA DE ABERTURA OFICIAL (PÁGINA 01) — ZERO "CAPA IMPROVISADA"
- Fundo Grafite `#141414` (com vinheta sutil para Verde Floresta Profundo `#152A22`) ou Mineral `#F6F6F4` conforme a marca.
- **Logo oficial em escala legível** (nunca minúscula nem quebrada; `56–66px` em canvas 1920px ou `36–42px` em 1440px).
- **Ativo 3D vivo à direita (Regra Permanente `skills/mon-3d-labgens/SKILL.md`):** Símbolo F9 3D orbital real em `<canvas>` (`function F9`) na Curvo; na Lab.Gens ou em qualquer seção `#labgens` / página da Curvo Branding onde o **Món** aparecer, é **OBRIGATÓRIO** portar o componente 3D tridimensional real e animado (Three.js / WebGL `initMon()`) do site oficial da Lab.Gens (corpo 3D em cerâmica, anel orbital translúcido girando, flutuação, olhos verdes sem boca que seguem o cursor, piscam e reagem ao clique). **ESTRITAMENTE PROIBIDO** usar PNG/WebP 2D estático, mal recortado ou hover 2D antigo. Nunca SVG 2D estático girando.
- **Tipografia com quebra intencional:** título principal forte em 2 linhas + **subtítulo travado na mesma largura óptica do título** (sem quebra torta nem buraco vazio embaixo).
- **Rodapé ancorado na base** com metadados limpos da marca. **ZERO** pílulas técnicas ou códigos de pasta na capa.

### REGRA 2 — CAPA DE ENCERRAMENTO OBRIGATÓRIA (ÚLTIMA PÁGINA DE TUDO)
- **Nenhuma entrega pode terminar seca** em tabela, checklist, texto comum ou página em branco. **TODO** Brandbook, Guide Visual, Proposta, Apresentação e Manual deve fechar com uma **Lâmina/Capa de Encerramento oficial**:
  - Fundo escuro de fechamento (Grafite `#141414` / Verde Floresta Profundo `#152A22`) espelhando a elegância da Capa de Abertura.
  - Símbolo oficial (F9 3D / Món) em composição calma ou marca d'água sutil.
  - Frase de fechamento limpa + **canais oficiais de contato clicáveis** (site, e-mail, WhatsApp/Instagram) + assinatura da marca.

### REGRA 3 — ASSINATURA DE FUNCIONALIDADE DA MARCA + DYNAMIC PAGINATION DOTS (`.rail-nav`)
Todo HTML interativo deve herdar literalmente `templates/curvo-functional-signature/`:
- **Rolagem cortina-sobre-cortina** (nunca empurrando, nunca piscando; lâmina anterior recua suavemente em escala + véu).
- **Split de títulos palavra por palavra** (reveal mascarado calmo, stagger `0.08–0.10s`) + entrada escalonada de subtítulos e cards.
- **Quebra de texto impecável:** `text-wrap: balance` em títulos, `text-wrap: pretty` em parágrafos, zero palavra órfã em português, lead de abertura em no máximo 2 linhas.
- **Topbar flutuante em pílula** com símbolo F9/Món nítido à esquerda (`20–22px`, nunca pontinho quebrado) + barra de progresso verde + contador `01 / XX`.
- **Trilho Lateral Compacto com Dynamic Pagination Dots (`.rail-nav`):**
  - **PROIBIDO** esticar uma pílula gigante de uma ponta a outra da tela quando houver muitos slides/páginas.
  - A pílula vertical mantém **altura fixa e compacta** exibindo uma **janela deslizante de 7 a 9 bolinhas visíveis** por vez.
  - Conforme o usuário avança ou volta, a janela desliza suavemente com animação de deslocamento (`transform: translateY(...)` com transição elástica calma).
  - **Efeito de profundidade nas pontas (estilo Instagram / chat):** quando existirem mais lâminas acima ou abaixo fora da janela visível, as **bolinhas das extremidades diminuem progressivamente de tamanho e opacidade** (`scale(0.65)` na penúltima, `scale(0.42)` na última da borda). Quando chega à borda real (topo absoluto ou fim absoluto), os pontos ficam no tamanho normal.
  - Tooltip flutuante à esquerda (`01 · Título`) + contraste adaptativo claro/escuro conforme a lâmina ativa.
- **Anti-clipping obrigatório:** `padding-top` blindado para a topbar **NUNCA** cobrir o título ou elementos da lâmina (`1440×900`, `1366×650`, `1280×620`) + mobile intencional (`<= 860px`) + `@media print` 16:9 limpo.

### REGRA 4 — PROFUNDIDADE ESTRATÉGICA EM MÚLTIPLAS LÂMINAS (ZERO MANIFESTO RASO)
- **PROIBIDO** comprimir Manifesto, Posicionamento, DNA Estratégico e Identidade Verbal dentro de 1 única lâmina rasa.
- Todo **Brandbook Completo** deve dedicar um **Bloco Estratégico Profundo de 4 a 5 lâminas**:
  1. **Manifesto & Tese Central** (ex.: *Ambição Inteligente*, razão de existir, visão e crença).
  2. **DNA Estratégico & Pilares** (propósito, causa, pilares 2027: Negócios, Marca, Tecnologias Emergentes, Capital Estratégico).
  3. **Posicionamento & Território de Mercado** (envergadura intelectual, o que somos vs. o que não somos, critério de cliente).
  4. **Identidade Verbal, Tom de Voz & Campo Léxico** (como falamos, vocabulário proprietário, termos proibidos).
  5. **Arquitetura de Marca & Ecossistema** (Curvo como Marca Mãe estratégica + Lab.Gens como núcleo de continuidade + Món).

### REGRA 5 — DOWNLOAD OBRIGATÓRIO EM FORMATOS UNIVERSAIS (ARMAZENA WEBP, BAIXA PNG/JPG/SVG)
- Todo Brandbook, Guide Visual, Portal de Clientes e página de ativos HTML deve ter **botões reais de download offline (`.zip`, `PNG`, `JPG`, `SVG`)** nos blocos de ativos (Logos, Iconografia, Destaques, Mockups, Capas e Artes de Redes Sociais).
- **Regra WebP -> PNG/JPG obrigatória no download:** internamente podemos armazenar e exibir imagens em `.webp` para leveza e performance, mas **NUNCA entregar `.webp` ao usuário quando ele clicar em Baixar**. Todo botão de download deve converter automaticamente (ex.: via `<canvas>.toBlob('image/png')` no cliente ou arquivo exportado) e liberar em **formatos conhecidos (`PNG` para artes/logos/capas, `JPG` para fotos, `SVG` para vetores)**.
- **Nunca mutilar a biblioteca no Guide Visual:** exibir **100% dos 32 ícones em grade compacta** + botão de destaque **"Baixar kit completo (.zip)"**.
- **Cards compactos na Iconografia completa:** `[01. + ícone 20×20px + título 12.5–13px]` na **mesma faixa superior**, categoria discreta abaixo (`10px`) e botões `SVG / PNG / ↓` enxutos (`22px`), garantindo que todas as fileiras caibam inteiras sem sobrepor a topbar e sem cortar a última linha.

### REGRA 6 — CARROSSEL DE MOCKUPS (HTML) -> GRADE 3×2 GRANDE (PDF)
- **No HTML:** usar obrigatoriamente o **Carrossel em Camadas (`curvo-mockups-showcase`)** com card central nítido, vizinhos borrados clicáveis, swipe horizontal e lightbox (`×`/`‹`/`›`/`Esc`). **PROIBIDO** grid simples com texto *"clique para ampliar no HTML"*.
- **No PDF (`@media print`):** desmontar automaticamente para **Grade Estática 3×2 Grande e Nítida** (`filter: none; transform: none; opacity: 1;`), ocultando controles interativos.

### REGRA 7 — MATRIZ UNIVERSAL DE APLICAÇÃO DA MARCA (O "PORQUÊ" REPLICÁVEL)
Todo Brandbook e Guide Visual deve incluir a Matriz Universal com fórmula replicável e racional técnico:
- **Cilíndrico/Curvo** (caneca, copo, garrafa): máx. `25%–32%` da face visível, terço superior-médio, Mono 1 cor em vidro/metal.
- **Plano Vertical** (caderno, caixa, capa): grid `8px`, margem mínima `2x`, lockup vertical centralizado ou horizontal no topo esquerdo.
- **Plano Horizontal Largo** (desk mat, banner, Meet): lockup horizontal 1 linha, `18%–25%` da largura útil, Key Line de canto.
- **Têxtil & Costura** (tote, sleeve, uniforme): respiro `2x` de costuras; `< 45 mm` usar só símbolo.
- **Micro-escala & Digital** (caneta, favicon, avatar): Orçamento PP (apenas símbolo `>= 24px` / `>= 10mm`).
- **Materialidade:** Claro/Mineral -> Positivo; Escuro/Floresta/Foto -> Negativo; Vidro/Laser/Baixo-relevo/Silk 1 cor -> Mono.

### REGRA 8 — PALETA OFICIAL FIEL & DIREÇÃO FOTOGRÁFICA EDITORIAL CONTEXTUAL (ZERO PAREDE/PERSIANA)
- **Proibido preto puro `#000000` e branco puro `#FFFFFF` como fundo de página.** Usar **Mineral `#F6F6F4`** (claro), **Grafite `#141414`** (escuro), **Verde Floresta `#1E3A2F` / `#152A22`** e **Sage Mineral `#8FB8A5`**.
- **Direção Fotográfica Contextual Obrigatória:** **PROIBIDO** usar fotos genéricas/sem sentido (parede de tijolo, sombra de persiana granulada, texturas aleatórias). Toda fotografia deve ter afinidade semântica direta com consultoria de branding estratégico, arquitetura contemporânea minimalista, mesa de conselho, impressos editoriais de luxo, estúdio de design ou retratos sóbrios de liderança, tratada em **duotone Grafite `#141414` -> Mineral `#F6F6F4`** (`45–85 KB`).

### REGRA 9 — ZERO CORTE DE TABELAS E ZERO PÁGINA VAZIA/DESCONEXA
- **Trava Anti-Overflow Horizontal em Tabelas (`.tb`, `.row`, `.c2`, `.c3`, `.c4`, `.c5`, `.c7`):** toda coluna flexível de grid CSS deve usar `minmax(0, 1fr)` com `min-width: 0`, `box-sizing: border-box`, `overflow-wrap: break-word` e `max-width: 100%` para **NUNCA** cortar a última coluna à direita.
- **Zero Página "Solta no Vazio":** páginas curtas de texto nunca podem ficar com parágrafos flutuando no vazio — devem usar composição editorial intencional (Split 50/50 com foto editorial pertinente ou card estruturado com destaque e ritmo visual equilibrado).

### REGRA 10 — PORTUGUÊS IMPECÁVEL, DATAS REAIS & ZERO COPY DE BASTIDOR
- **Acentuação 100% obrigatória** em todos os títulos, labels, botões e ícones (`Negócios`, `Diagnóstico`, `Estratégia`, `Sumário`, `Aprovação`, `Aplicações` — nunca sem acento).
- **Zero copy de bastidor ou etiqueta de formato em peças voltadas ao cliente/público:** proibido `ATO 1/2/3`, `18 LÂMINAS`, `100% OFFLINE · SAFARI`, `PDF ESTÁTICO 16:9`, `02_LOGO/`, `02_GUIDE_VISUAL`, `01_BRANDBOOK/`, `02_ESTUDO → APR`, `(MODELO SADIA)`, `(IBM 2X)`, `clique para ampliar no HTML`, `[PONTO...]`, travessões (`—`/`–`), `bigk` ou menção pública a `IA`/`AI`.
- **Em artes de redes sociais / capas de vídeo / peças prontas para postar:** **PROIBIDO** estampar etiquetas de formato/bastidor dentro da arte (como `"Reels"`, `"Story"`, `"Feed"`, `"Carrossel"`, `"Capa"` no cantinho).
- **Validação rigorosa de datas:** sempre que uma peça trouxer data comemorativa ou de publicação, conferir o calendário real antes de exportar (ex.: Natal é **25 de dezembro**, nunca 24 que é véspera).

### REGRA 11 — SINCRONIA MATEMÁTICA DE NAVEGAÇÃO
- Ao adicionar, remover ou reordenar qualquer lâmina, validar automaticamente que `slides.length === railDots.length === totalCounter` e que todos os links do Sumário, Topbar e `.rail-dot` apontam para o índice real.

### REGRA 12 — QA AUTOMÁTICO + VISUAL REAL EM 100% DAS PÁGINAS ANTES DE DECLARAR PRONTO
Nenhuma entrega é dada como concluída sem:
1. **Varredura DOM automática em 100% das páginas/lâminas** via `node templates/curvo-functional-signature/curvo-qa-audit.mjs` / Playwright nos **4 viewports obrigatórios para compatibilidade Mac 16:10 + TV 16:9 espelhada** (`1920x1080`, `1920x960`, `1512x820`, `1280x720`), além de `1440×900` e `1366×650`, comprovando:
   - `horizontalOverflow === 0` (`scrollWidth <= clientWidth` em todos os containers e tabelas)
   - `topbarOverlap === 0` (nenhum título ou card invadindo a área da topbar)
   - `verticalClippingSlides === 0` / `verticalClip === 0` (`maxBottom <= window.innerHeight - 16`, nenhum card, diagrama, fileira de ícones ou texto cortado na base em janela, Mac 16:10 ou TV 16:9 espelhada; proibido dimensionamento preso apenas em `vw` que estoure `100dvh` em monitores largos)
   - `brokenImages === 0`, `brokenLogos === 0`, `backstageCopy === 0`, `emDashes === 0`, `missingAccents === 0`.
2. **Prints visuais inspecionados** (Capa, Sumário, Manifesto/DNA, Tabelas 3/4 colunas, Iconografia completa, Carrossel de Mockups + Grade 3×2 no PDF, Páginas com Foto e Capa de Encerramento).
3. **PDF estático re-exportado** e conferido via Chrome headless (nunca entregar HTML atualizado com PDF velho).

### REGRA 13 — BLINDAGEM OBRIGATÓRIA SAFARI MAC + SAFARI iOS (IPHONE / WEBKIT REAL)
Público high-ticket usa majoritariamente **iPhone / Safari**. Nenhuma entrega web (Portal Lab.Gens, Site Curvo 2027, Site Lab.Gens, Brandbooks, Guides Visuais, Manuais ou Propostas HTML) pode ser validada apenas em Chrome/Chromium. **Obrigatório blindar os 10 pontos abaixo e validar em motor WebKit real (`Playwright WebKit`: Desktop Safari `1440×900` + iPhone 15 Pro `390×844` com touch e margem segura inferior de 80px):**
1. **Viewport Dinâmico & Safe Area:** `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`; usar `100dvh` (com fallback `100vh`) em modais, drawers, slides em cortina e heros full-screen; rodapés fixos/sticky com `padding-bottom: calc(16px + env(safe-area-inset-bottom))` e headers fixos com `padding-top: calc(12px + env(safe-area-inset-top))`.
2. **Anti-Zoom iOS em Inputs:** em `@media (max-width: 860px)`, garantir `input, textarea, select { font-size: 16px !important; }` para evitar zoom forçado no iPhone.
3. **Prefixo `-webkit-backdrop-filter`:** sempre declarar `-webkit-backdrop-filter` junto de `backdrop-filter` em toda regra de blur/glassmorphism.
4. **`position: sticky` sem `overflow: hidden` no pai:** usar `overflow: clip` em containers ancestrais de elementos `sticky`, ou estruturar modais em flex 3 zonas rígidas (`header` `flex-shrink: 0` + `body` `flex: 1 1 auto; min-height: 0; overflow-y: auto` + `footer` `flex-shrink: 0; position: sticky; bottom: 0`).
5. **Zero Scroll Duplo em Modais no iOS:** `overscroll-behavior: contain` e `-webkit-overflow-scrolling: touch` no corpo rolável, travando o scroll do fundo enquanto o modal está aberto.
6. **Clipboard Blindado no Safari iOS:** manter texto/link pronto em memória para chamar `navigator.clipboard.writeText(texto)` sincronamente no evento de clique (sem `await` prévio que quebre o *User Gesture*), sempre com fallback `textarea` + `select()` + `setSelectionRange(0, 99999)` + `document.execCommand('copy')`.
7. **Downloads Compatíveis com Safari iOS (`WebP -> PNG`):** converter `.webp` para `.png` via `<canvas>.toBlob(..., 'image/png')` antes do download; em iOS/iPadOS, priorizar `navigator.share({ files: [pngFile] })` quando `navigator.canShare` suportar, com fallback para `Blob` + `<a download="arquivo.png">`.
8. **Vídeos (`<video>`) no Safari iOS:** sempre incluir `playsinline webkit-playsinline preload="metadata"` (e `muted` se autoplay) + `poster` válido.
9. **Touch Targets (`>= 44×44px`) e Anti Sticky-Hover:** botões mobile com área mínima `44×44px`; isolar efeitos puramente de mouse em `@media (hover: hover) and (pointer: fine)`.
10. **Datas SQL e Regex no Safari:** normalizar timestamps do D1 trocando espaço por `T` (`.replace(' ', 'T')`) antes de `new Date(...)` para eliminar `Invalid Date` no Safari.
- **Gate WebKit obrigatório (`curvo-qa-audit.mjs`):** `consoleErrors === 0`, `pageErrors === 0` (incl. `Invalid Date` = 0), `horizontalOverflow === 0`, `inputsBelow16px === 0` no mobile, `bottomActionButtonsVisible === true` sem rolar (com margem de 80px da barra inferior do Safari iOS), `brokenImages === 0`.

### REGRA 14 — CAPAS EDITÁVEIS DE REELS NO PHOTOSHOP 2027 (CURVO BRANDING & LAB.GENS)
Referência completa em [`REGRAS_CAPAS_REELS_PHOTOSHOP_CURVO_2027.md`](./REGRAS_CAPAS_REELS_PHOTOSHOP_CURVO_2027.md). Toda capa de Reels/vídeo da Curvo Branding ou clientes do Portal Lab.Gens segue obrigatoriamente:
- **1 único `.psd` mestre com Pranchetas (Artboards) no Photoshop 2027:** toda série ou campanha de capas deve nascer em **1 único arquivo `.psd` mestre com Pranchetas** (`1080×1920`, 9:16, 150 DPI, ex.: `CURVO_FAZENDA_BOA_VISTA_CAPAS_2027.psd` com 5 pranchetas) e exportação em `.png` de alta nitidez. **PROIBIDO** pulverizar uma série em vários `.psd` soltos ou gerar capa final apenas como HTML/CSS chapado.
- **Estrutura limpa de camadas dentro de cada Prancheta** (grupos recolhidos ao salvar): `01_TEXTOS` (camadas de texto editáveis), `02_ASSINATURA` (assinatura `Curvo, Branding` em vetor/Smart Object, **SEMPRE alinhada à DIREITA**), `03_CONTRASTE_LEITURA` (degradê sutil garantindo contraste AA/AAA sem matar a fotografia), `04_FOTO_BASE` (fotografia **full-bleed 1080×1920** em Smart Object embutido), `05_GUIAS_FEED_4X5` (guias não-imprimíveis em `Y=285px` a `Y=1635px`, margens laterais `90px`).
- **Retrato meio corpo centralizado sem cortar cabeça no 4:5:** quando a protagonista aparecer na capa, ampliar o Smart Object para enquadramento de **meio corpo** mais centralizado (nunca pequena, recuada ou torta na borda), mantendo o topo da cabeça sempre seguro abaixo de `Y=285px` (nunca cortar no grid 4:5). Alternar retratos editoriais em cena real com fotografias arquitetônicas/contextuais alinhadas à paleta Curvo 2027 (`Mineral #F5F5F4`, `Grafite #111312`, `Verde Floresta #1F3A32`, `Sage #7F9A8B`).
- **Equilíbrio óptico de quebra de linha, hierarquia de peso e contraste adaptativo do kicker:**
  - Quebrar títulos de forma equilibrada sem palavra sobrando na ponta da linha de cima (ex.: `Construir uma` / `vez não basta.` em vez de `Construir uma vez` / `não basta.`).
  - Aplicar **hierarquia real de peso e tamanho** entre título principal (Bold, maior) e subtítulo/pergunta (Regular/Light, menor), no máximo 2 níveis.
  - **Contraste adaptativo do kicker:** quando o kicker subir para área clara (como céu), usar **cor escura** (`#141414` ou `#152A22`) e ajustar o enquadramento do Smart Object se galhos/folhas atrapalharem a leitura.
  - Estritamente proibido texto de bastidor (`"Reels"`, `"Story"`, `"Capa"`, `"Roteiro 01"`, `"01/05"`, `"Cenário A"`, `"Gravação Carola"`, `"40-50s"`, travessões `—`/`–` ou datas fictícias).
- **Portal Lab.Gens:** exibir nota discreta de sugestão de capa para roteiros não gravados, preview e botão Baixar sincronizados em `.png` (nunca `.webp`) com cache-bust `?v=` novo, e abrir sempre em lightbox fullscreen com botão `×` ao clicar/tocar.

---

## Travas Permanentes — Regras 13 e 14 da Constituição Mestre (Curvo Branding & Lab.Gens 2027)

Fonte oficial espelhada: `CONSTITUICAO_ENTREGAS_CURVO_LABGENS.md` (Regras 13 e 14). Aplicação obrigatória em 100% das entregas, capas, posts, portais e sites. Nota: estas duas travas convivem com as REGRAS 13 e 14 já listadas acima (Blindagem Safari WebKit e Capas Editáveis no Photoshop 2027) sem substituí-las.

### REGRA 13 (Constituição Mestre) — CAPAS, POSTS E PEÇAS CURVO: ASSINATURA SEMPRE À DIREITA, FULL-BLEED E ZERO REDUNDÂNCIA
- **Assinatura `Curvo, Branding` SEMPRE no rodapé DIREITO** (alinhada à margem direita `X=990` em `1080px`). **PROIBIDO** colocar a marca na esquerda ou no topo em capas de Reels, posts, carrosséis e peças sociais.
- **Capas Full-Bleed `1080x1920` (proibido foto em caixinha quadrada):** a fotografia ou cena editorial deve sangrar de ponta a ponta. **PROIBIDO** reaproveitar template repetitivo de fundo branco com foto presa dentro de quadrado/moldura. Todo texto e assinatura ficam dentro da zona segura 4:5 do feed (`Y=285` a `Y=1635`, margens laterais `>= 90px`), com degradê escuro sutil apenas atrás do texto e sem cobrir rostos.
- **Anti-redundância e ano real obrigatório:** nunca repetir a mesma palavra ou data no topo e no rodapé (ex.: `NATAL` em cima e `NATAL` embaixo). Conferir sempre o ano real da data (Natal de dezembro de 2026 **NUNCA** pode exibir `2027`).
- **Atualização sincronizada no Portal (Preview + Baixar + Cache-bust):** ao corrigir qualquer arte, atualizar **os 3 pontos juntos** (arquivo no Dropbox, preview no Portal e arquivo entregue pelo botão Baixar em `.png`/`.jpg`, nunca `.webp`) com parâmetro de versão `?v=` novo.

### REGRA 14 (Constituição Mestre) — MÓN 3D OFICIAL VIVO E ISOLAMENTO 100% MULTI-TENANT NO PORTAL
- **Món 3D oficial vivo obrigatório:** em qualquer site ou portal da Curvo/Lab.Gens, portar o **Món 3D animado oficial** diretamente do site da Lab.Gens (sem boca, com movimento/rotação/flutuação real). **PROIBIDO** PNG 2D estático, mal recortado ou hover 2D antigo. Referência permanente: `skills/mon-3d-labgens/SKILL.md`.
- **Isolamento 100% multi-tenant no Portal e `/simulador/`:** um cliente **NUNCA** pode ver dados, mídia ou estado de outro cliente (nem no mobile nem no desktop). Proibido fallback hardcoded para `youboost` ou qualquer outro cliente; `localStorage`/`sessionStorage` devem usar chaves isoladas por `tenant_slug`.
- **Sincronização obrigatória com `IA_automa-o/AGENTS.md`:** toda regra nova gravada na Constituição Mestre deve ser espelhada em `IA_automa-o/AGENTS.md` e `IA_automa-o/GEMINI.md` (Google Drive) para que `agy` e OpenCode carreguem automaticamente em qualquer sessão.


### REGRA 15 (Constituição Mestre) - DOWNLOADS INDIVIDUAIS POR LÂMINA E CENTRAL DE KITS COMPLETOS (.ZIP OFFLINE) EM TODO BRANDBOOK E GUIDE VISUAL
- **Botões de download individuais em cada lâmina de ativo utilizável:** todo Brandbook e todo Guide Visual Técnico (HTML standalone) deve obrigatoriamente incluir botões diretos de download em cada lâmina de ativo utilizável: logos e símbolos (SVG + PNG), cores e tokens (cópia HEX + `.css` e `.json`), fontes oficiais (`.ttf` / `.woff2` / `.zip` extraídas dos base64 embutidos), avatares (sempre em `.png`), ícones (SVGs individuais + pacote) e mockups (`.png` / `.jpg`). **PROIBIDO** entregar `.webp` no download ou depender de `navigator.share`/AirDrop; usar sempre `Blob` + `<a download>` direto e 100% offline.
- **Lâmina pré-final obrigatória de Central de Downloads & Kits Completos (.zip offline):** imediatamente antes da capa final de encerramento, incluir uma lâmina dedicada com empacotador ZIP leve em JS puro (método STORE, zero CDN) agrupando todos os ativos por categoria (Logos/Símbolos, Tipografia, Avatares em PNG, Iconografia SVG, Paleta/Tokens) + botão principal em destaque para o **Kit Completo (.zip)** com pastas organizadas.
- **Limpeza editorial no `@media print`:** todos os botões de download e cópia (`.gv-dl-btn`, `.kit-dl-btn`, `.copy-btn`) devem ficar ocultos na impressão (`display: none !important;`) para que o PDF estático 16:9 permaneça 100% limpo.

### REGRA 16 (Constituição Mestre) - MOTOR OFICIAL DE CARROSSEL COVERFLOW 3D REUTILIZÁVEL (`curvo-coverflow` NO `curvo-functional-signature/`)
Todo carrossel de mockups, cases ou galerias em qualquer projeto da Curvo Branding ou Lab.Gens (Brandbooks, Guides Visuais, Propostas, Apresentações e Sites) deve herdar o **módulo reutilizável oficial `curvo-coverflow`** (`templates/curvo-functional-signature/curvo-coverflow.css` e `templates/curvo-functional-signature/curvo-coverflow.js`). Proibido recriar do zero ou copiar apenas o CSS sem o controlador JS:
- **Sangria lateral real (Full-Bleed):** o palco (`.mock-stage`) deve estourar para fora da coluna central (`width: 100vw; margin-left: calc(50% - 50vw); margin-right: calc(50% - 50vw);`) para que os cards vizinhos borrados avancem pelas laterais da tela com profundidade real, protegido por `overflow-x: clip` na `.slide` pai (zero barra de rolagem horizontal na página).
- **Setas, vizinhos, dots e drag 100% ativos:**
  - Botões `<` e `>` (`.mock-nav-btn--prev` / `.mock-nav-btn--next` ou `.mock-nav.prev` / `.mock-nav.next`) sempre acima de todos os cards (`z-index: 40`, `pointer-events: auto`, área clicável mínima `44x44px`).
  - Clique direto em qualquer card vizinho (esquerda/direita) traz esse card ao centro.
  - Clique nos dots inferiores + contador `01 / XX` sempre sincronizados.
  - Arraste com mouse e swipe touch (`pointerdown` / `pointermove` / `pointerup`, threshold `40px`, sem bloquear o clique do botão de download).
- **Rolagem horizontal no Trackpad macOS e Mouse (isolada da cortina vertical):**
  - Listener `wheel` (`{ passive: false }`) preso ao `.mock-stage` capturando gestos horizontais (`Math.abs(e.deltaX) > Math.abs(e.deltaY)` acima de `18px`, ou `e.shiftKey && Math.abs(e.deltaY) > 18`).
  - **Obrigatório chamar `e.preventDefault()` e `e.stopPropagation()`** com filtro de inércia/cooldown (`420ms`) para avançar ou voltar **exatamente 1 card por gesto** no trackpad do Mac ou scroll lateral do mouse, **sem jamais acionar a troca vertical de lâmina da cortina**.
- **Lightbox + Download universal + `@media print`:**
  - Clique na imagem do card central abre Lightbox (`×`, `‹`, `›`, `Esc`, teclas `ArrowLeft`/`ArrowRight`).
  - Botão de download no card ativo chama `e.stopPropagation()` e entrega direto em `.jpg` ou `.png` (nunca `.webp`, proibido `navigator.share`).
  - Em `@media print`, desmonta automaticamente para grade estática 3x2 nítida (`filter: none; transform: none; opacity: 1;`) ocultando setas, dots e botões.
- **API oficial:** `window.initCurvoCoverflow(rootSelector)` com auto-init em `DOMContentLoaded` para `[data-curvo-coverflow]` e `.mock-stage`.


### REGRA 17 (Constituição Mestre) - LARGURA MÁXIMA EDITORIAL E RESPIRO LATERAL EM TELAS GRANDES (PORTAL, PAINÉIS E WEB APPS)
Nenhum painel, portal ou site da Curvo Branding / Lab.Gens pode esticar conteúdo de ponta a ponta em monitores largos (`1600px`, `1920px`, `2560px` ou ultrawide):
- **Trilho central obrigatório (`max-width: 1280px`):** todo conteúdo estrutural (header interno, barra de contexto, seções principais, grids de cards, cronograma, briefing, central de materiais, simulador e painel interno) deve ficar dentro de um container centralizado com `max-width: 1280px` (teto absoluto `1320px`), `width: 100%`, `margin-inline: auto` e `padding-inline: clamp(20px, 4vw, 48px)`.
- **Fundos full-bleed, conteúdo alinhado:** barras de topo, headers fixos e faixas de fundo podem ocupar `100%` da largura da viewport, mas o conteúdo interno delas deve respeitar exatamente o mesmo `max-width: 1280px` e `margin-inline: auto` do corpo da página, garantindo alinhamento vertical limpo de cima a baixo.
- **Respiro editorial preservado:** em telas grandes, as margens laterais livres fazem parte do design para conforto de leitura e escaneamento visual; nunca esticar cards de 5 colunas ou listas largas até encostar nas bordas do navegador.


### REGRA 18 (Constituição Mestre) - ESTRUTURA CANÔNICA OBRIGATÓRIA DO GUIDE VISUAL TÉCNICO (21 BLOCOS ESSENCIAIS)
Todo **Guide Visual Técnico** entregue pela Curvo Branding ou Lab.Gens deve seguir a estrutura obrigatória documentada em `02_ESTUDO/ESTRUTURA_OBRIGATORIA_GUIDE_VISUAL_CURVO_LABGENS.md`, sem jamais omitir os blocos críticos de governança técnica:
- **Blocos inegociáveis:** Capa Oficial (01), Sumário Interativo (02), Ativos Distintivos (03), Construção do Símbolo (04), Assinaturas/Área de Proteção/Redução (05), Proibições (06), Território Cromático Defensivo + WCAG + Tokens (07), Tipografia + Download de Fontes (08), Grid 8px e Aspect Ratios (09), Orçamento de Elementos PP/P/M/G (10), Identidade Verbal Operacional (11), Direção Fotográfica (12), Vídeo/Reels/Motion/Áudio (13), Ecossistema Digital e Avatares PNG (14), Iconografia 100% Completa (15), Aplicações em Carrossel Coverflow 3D -> Grade 3x2 PDF (16), Matriz Universal de Aplicação (17), Arquitetura de Entrega & Governança (18), **Auditoria Pre-Mortem com os 5 Portões Obrigatórios** (19), Central de Downloads & Kits Completos `.zip` offline (20) e Capa de Encerramento Oficial (21).


### REGRA 19 (Constituição Mestre) - HIERARQUIA TIPOGRÁFICA DE TÍTULOS COMPOSTOS (ZERO BARRA "/" SOLTA)
Em qualquer Manual, Brandbook, Guide Visual, Apresentação ou Site da Curvo Branding ou Lab.Gens, é proibido deixar barra solta `/` no final da linha separando títulos compostos de dois níveis (ex.: `Território editorial 02 / Potenciais não investigados`, `Momento 04 / O negócio que ainda sobrevive`, `Formato 06 / Por Trás do Lastro`):
- **Separação obrigatória em 2 níveis tipográficos distintos:** remover completamente a barra `/` pendurada e estruturar o título composto em duas linhas hierárquicas claras:
  1. **Linha principal (nível 1):** peso forte (`600-700`), tamanho maior e cor primária de alto contraste.
  2. **Linha complementar (nível 2):** posicionada logo abaixo em peso mais leve (`400-500`), tamanho menor (`75-82%` do título principal) e cor secundária refinada (`#4A5550` sobre fundo claro ou `rgba(246, 246, 244, 0.78)` sobre fundo escuro).
- **Kickers de linha única:** quando um identificador composto aparecer em kicker mono compacto (`h3` de páginas escuras de tese/formato), substituir a barra `/` por ponto médio `·` ou empilhamento em dois níveis, jamais deixando `/` pendurada no fim da linha.
- **Zero travessões:** manter a proibição absoluta de travessões (`—` ou `–`) em títulos, kickers e textos visíveis.

## Pipeline Oficial de Clone Fotorrealista Boutique (`kling-clone-boutique`)
- **Skill:** [`skills/kling-clone-boutique/SKILL.md`](./skills/kling-clone-boutique/SKILL.md) — padrão oficial para Reels e filmes de clone fotorrealista da Curvo Branding, Lab.Gens e clientes (Blender 3D Previs + `frame0` 1:1 + Kling 4.0 Omni/Flash + pós 1080p 35mm + legenda Geist + F9 top-right + assinatura vertical oficial).
- **Agente especializado:** [`agents/diretor-clone-boutique.md`](./agents/diretor-clone-boutique.md) — direção técnica e revisão completa de produções de clone boutique.
- **Documentação de referência:** [`repertorio/video-ia/direcao/FLUXO_COMPLETO_CLONE_BOUTIQUE.md`](./repertorio/video-ia/direcao/FLUXO_COMPLETO_CLONE_BOUTIQUE.md).
- **Scripts CLI (executáveis):**
  - `scripts/tratar_lote_kling_1080p.py` — upscale `1080x1920` zero crop, color grading 35mm unificado, voz anti-IA `-14 LUFS` e exportação de WAVs 48 kHz.
  - `scripts/gerar_legenda_reflow_geist.py` — legenda dinâmica `Geist` (3 palavras/bloco, palavra ativa Bold `1.12x` com reflow real, Safe Zone `Y=1350-1440px`).
