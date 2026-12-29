# Regras Permanentes do Workspace (`IA_automa-o`)

Este arquivo é a fonte única de regras do estúdio e espelha [`AGENTS.md`](./AGENTS.md) de forma 100% idêntica para compatibilidade entre todos os agentes (Antigravity / `agy`, Gemini CLI, Aider Local, OpenCode, Codex e Claude Code).

---

## Parte I — Operação do Estúdio

### 1. Economia de Contexto
- No início de cada sessão, leia apenas [`skills/INDEX.md`](./skills/INDEX.md) e carregue o `SKILL.md` completo **somente** quando o pedido ativar o gatilho correspondente.
- Consulte [`CONTEXT.md`](./CONTEXT.md) apenas quando precisar das convenções de infraestrutura ou de `2027/<Nome_do_Projeto>/Assets/`.

### 2. Atalhos Permanentes de Aulas no Obsidian (`play` / `pausar` / `encerrar`)
- **`play`**, **`play <titulo>`** ou **`play <curso> | <modulo> | <titulo>`**:
  1. Inicie imediatamente em segundo plano (fora do sandbox no macOS para acessar BlackHole, Ollama e o cofre Obsidian), **sem rodar `--stop` antes** (o próprio `--play` já encerra gravações ativas e preserva aulas pausadas):
     ```zsh
     .venv/bin/python -u scripts/anotar_aula.py --play "<argumentos_ou_vazio>"
     ```
     Presets fixos do `--play`: `--device "BlackHole"`, `--block-seconds 90`, `--llm ollama`, `--llm-model qwen2.5:7b`, `--finish-status concluida`, memória em `~/.config/anotar_aula/last_session.json`. Se a aula anterior estiver pausada (`paused: true`) ou com `0` blocos e nenhum título for passado, retoma exatamente a mesma aula; caso contrário mantém o último curso/módulo e auto-numera a próxima aula.
  2. Aguarde a confirmação `Gravando continuamente...` e informe o link clicável da nota no Obsidian.
- **`pausar`**:
  1. Execute `.venv/bin/python scripts/anotar_aula.py --pause` (suspende a captura salvando o trecho parcial, mantém `status: em-andamento` e `paused: true` sem encerrar a nota).
  2. Confirme a pausa e informe que basta digitar `play` para retomar a mesma aula.
- **`encerrar`**:
  1. Execute `.venv/bin/python scripts/anotar_aula.py --stop` (envia `SIGINT` limpo ou fecha sessão pausada, aguarda o bloco final e marca `status: concluida`).
  2. Confirme o salvamento e informe o link da nota final no Obsidian.

### 3. Política Free-First & Proteção de Créditos (Google Flow / Kling / Magnific)
- O MCP `flow` roda com `FLOW_MCP_DEFAULT_MAX_CREDITS=0` (*quote-only* / *dry-run* para vídeos pagos; imagens **Nano Banana 3** custam `0` créditos).
- Ordem obrigatória: (1) gerar primeiro frames, rascunhos, personagens e imagens gratuitas (Nano Banana 3 / cota diária), (2) testar movimento gratuito no **Wan 2.2** quando aplicável, (3) só gastar créditos pagos no Google Flow (Veo/Omni), Kling ou Magnific após apresentar cotação e receber aprovação explícita do usuário.
- Nunca pedir senha nem tentar logar pelo usuário; para autenticar o Google Flow, apenas abrir o Chrome dedicado (`npm --prefix /Users/macbookpro/mcp-servers/flow-mcp run login`) e avisar o usuário.

### 4. Roteamento de Executores no Mac (Resumo)
Detalhes: [`skills/roteamento-agentes-local/SKILL.md`](./skills/roteamento-agentes-local/SKILL.md).
- **Aider Local** (`aider-local [skill]`, `flint-1.1`, custo zero): CSS/HTML, responsividade, refatoração mecânica, scripts simples, docs, `/ask`. Arquivos explícitos + caminho único.
- **OpenCode / Grok** (cotas free): paralelo, tarefas médias, segunda opinião.
- **`agy`** (cota semanal): arquitetura, bug multi-arquivo, revisão crítica, destravar o local.
- **Colab Pro**: renders pesados em `/content/work`.
- Aider carrega apenas `GEMINI.md` + `skills/INDEX.md` fixos + 1 skill sob demanda. O hub no Drive é a fonte única.

### 5. Integridade de Entregáveis, Portais e Isolamento Multi-Tenant
- Nunca montar artes ou Stories improvisados (fundo desfocado, logo fora de lugar ou texto chutado sobre foto errada) quando não existir arquivo oficial em `ENTREGA_CLIENTE_FINAL/`.
- Nunca sobrepor texto HTML/CSS em Stories ou artes estáticas que já tenham tipografia na própria imagem.
- Se faltar vídeo/arte final, exibir card tipográfico limpo ("Em produção") na paleta oficial do cliente e deixar qualquer aviso **fora** da área da arte.
- Respeitar estritamente o filtro de período/quinzena ativo (ex.: `quinzena=q1` mostra apenas Dias 01 a 15 em todas as abas; nunca vazar `Dia 16+`).
- No mobile, abrir simuladores em nova aba limpa, sem barras brancas do portal empilhadas sobre a barra estilo Instagram.
- **Isolamento 100% multi-tenant no Portal e `/simulador/`:** um cliente **NUNCA** pode ver dados, mídia ou estado de outro cliente (mobile ou desktop). Proibido fallback hardcoded para `youboost` ou qualquer outro cliente; `localStorage`/`sessionStorage` devem usar chaves isoladas por `tenant_slug`.

### 6. Preservação, Higiene e Trilha de Auditoria Pre-Mortem
- **Preservação Carola:** nunca apagar material original feito com a Carola (preservar sempre em `assets/originais_carola/`).
- **Editáveis por marca:** Lab.Gens = segredo industrial (**zero** `.psd`/`.ai` entregues ao cliente); Curvo Branding = arquivos de base de produção apenas em `BASE_PRODUCAO/`.
- **Entrega limpa em `05_FINALIZADOS/`:** entra apenas o arquivo final pronto (**1 único HTML autocontido offline** + PDFs finais). O HTML fonte editável fica em `03_APR/` ou `02_ESTUDO/`, nunca duplicado junto do standalone.
- **Portões obrigatórios antes de aprovar entregas finais:** acionar [`agents/auditor-premortem.md`](./agents/auditor-premortem.md) e rodar os scripts de auditoria com `.venv/bin/python`:
  - `scripts/auditar_brandbook.py <caminho/brandbook.html>` (antes de `scripts/exportar_branding.py`)
  - `scripts/auditar_entrega_curvo.py`
  - `scripts/auditar_finalizados_carola.py` (`--modo labgens` ou `--modo curvo`)
  - `scripts/auditar_assets_tecnicos.py` (`--perfil curvo|labgens|generico`, `--standalone`, DPI, WCAG 2.1, `viewBox`)
  - `scripts/capturar_qa_mobile.py` (5 viewports Playwright: `360x800`, `375x667`, `390x844`, `430x932`, `1440x900`)

### 7. Pipeline Oficial de Clone Fotorrealista Boutique (`kling-clone-boutique`)
- **Skill:** [`skills/kling-clone-boutique/SKILL.md`](./skills/kling-clone-boutique/SKILL.md) (Blender 3D Previs + `frame0` 1:1 + Kling 4.0 Omni/Flash + pós 1080p 35mm + legenda Geist + F9 top-right + assinatura vertical oficial).
- **Agente:** [`agents/diretor-clone-boutique.md`](./agents/diretor-clone-boutique.md) | **Referência:** [`repertorio/video-ia/direcao/FLUXO_COMPLETO_CLONE_BOUTIQUE.md`](./repertorio/video-ia/direcao/FLUXO_COMPLETO_CLONE_BOUTIQUE.md).
- **Scripts CLI:** `scripts/tratar_lote_kling_1080p.py` (upscale `1080x1920` zero crop, grading 35mm, voz `-14 LUFS`, WAV 48 kHz) e `scripts/gerar_legenda_reflow_geist.py` (Geist 3 palavras/bloco, Bold `1.12x` com reflow real, Safe Zone `Y=1350-1440px`).

---

## Parte II — Constituição Mestre das 17 Regras Invioláveis (Curvo Branding & Lab.Gens 2027)

Aplicação obrigatória em **100% das entregas**: Brandbooks, Guides Visuais, Propostas Comerciais, Apresentações, Sites, Portais, Manuais e Social Media. Toda regra nova gravada na Constituição Mestre deve ser mantida sincronizada entre `AGENTS.md` e `GEMINI.md`.

### REGRA 1 — IDENTIDADE OFICIAL, SISTEMA F9, ASSINATURA E RESPIRO
- **Identidade oficial sempre vence esboço antigo:** nunca copiar estética de esboço antigo da Carola (ex.: títulos de capa de 168px) quando existe o `brandbook-curvo-2027.html` aprovado.
- **Paleta oficial fiel:** Mineral `#F6F6F4` (claro), Grafite `#141414` / `#0D0D0D` (escuro), Verde Floresta `#1E3A2F` / `#152A22` e Sage `#8FB8A5`. **Proibido** `#000000` e `#FFFFFF` puros como fundo de página, coral/laranja `#E65D4F`, roxo/neon e emojis como ícone de UI. Seta oficial 45° `↗` sempre suave, nunca piscando.
- **Símbolo oficial único — Sistema F9:** usar exclusivamente `05_FINALIZADOS/04_LOGO/curvo-simbolo-f9-*.svg` e `curvo-simbolo-f9-negativo-alpha.webm`. **Proibição absoluta** do símbolo antigo (`K9` / `bigk` / `k9.js`) em qualquer arquivo ativo.
- **Assinatura oficial de rodapé Curvo:** usar sempre o lockup oficial **F9 + `Curvo, Branding`**. **Proibido** escrever `"Identidade por"` ou `"por"` antes de `Curvo, Branding`.
- **Respiro e escala contida (luxo silencioso):** logo/símbolo ocupa no máximo **35% a 48% da largura** (ou **32% a 42% da altura** em símbolos/monogramas) do contêiner, com **24% a 32% de padding** ao redor.

### REGRA 2 — CAPA DE ABERTURA OFICIAL (PÁGINA 01) E MÓN 3D VIVO
- Fundo Grafite `#141414` (com vinheta sutil para Verde Floresta `#152A22`) ou Mineral `#F6F6F4` conforme a marca.
- **Logo oficial legível:** `56–66px` em canvas 1920px ou `36–42px` em 1440px (nunca minúscula nem quebrada).
- **Ativo 3D vivo à direita:** na Curvo, símbolo **F9 3D orbital real** em `<canvas>`; na Lab.Gens ou em qualquer seção `#labgens` / página onde o **Món** aparecer, portar obrigatoriamente o componente **Món 3D real em Three.js / WebGL** (`skills/mon-3d-labgens/SKILL.md`: corpo em cerâmica, anel orbital translúcido, flutuação, olhos verdes sem boca interativos). **Estritamente proibido** PNG/WebP 2D estático, mal recortado, SVG 2D girando ou hover 2D antigo.
- **Tipografia e rodapé:** título forte em 2 linhas + subtítulo travado na mesma largura óptica; rodapé ancorado na base com assinatura oficial, título limpo, subtítulo de 1 linha e ano. **Zero** pílulas técnicas ou códigos de pasta na capa.

### REGRA 3 — CAPA DE ENCERRAMENTO OBRIGATÓRIA (ÚLTIMA PÁGINA)
- **Nenhuma entrega termina seca** em tabela, checklist, texto comum ou página em branco.
- Todo Brandbook, Guide Visual, Proposta, Apresentação e Manual fecha com **Capa de Encerramento oficial**: fundo escuro (`#141414` / `#152A22`), símbolo oficial (F9 3D / Món) em composição calma, frase de fechamento limpa, **canais oficiais de contato clicáveis** (site, e-mail, WhatsApp/Instagram) e assinatura oficial.

### REGRA 4 — MOTOR HTML OFICIAL ÚNICO (`templates/curvo-functional-signature/`)
Todo HTML interativo (Brandbook, Guide Visual, Proposta, Site, divisórias de Manual) DEVE herdar diretamente `templates/curvo-functional-signature/` (`curvo-curtain.css/js`, `curvo-coverflow.css/js`, `curvo-qa-audit.mjs`). **Proibido** criar motor próprio do zero ou usar o legado `curvo-curtain-engine`:
- **Rolagem cortina-sobre-cortina:** lâmina nova sobe cobrindo a anterior (nunca empurrando/piscando); lâmina anterior recua suavemente em escala + véu. Documentos longos (Manual de 6 Partes) mantêm leitura leve nas páginas internas, com capa principal e divisórias no padrão do Brandbook.
- **Animação editorial calma:** split de títulos palavra por palavra (`stagger 0.08–0.10s`) e entrada escalonada de subtítulos e cards.
- **Topbar flutuante em pílula:** símbolo F9/Món nítido à esquerda (`20–22px`), sumário clicável, barra de progresso verde e contador `01 / XX` (ocultos no `@media print`).
- **Trilho lateral compacto com Dynamic Pagination Dots (`.rail-nav`):** altura fixa exibindo janela deslizante de **7 a 9 bolinhas** por vez (`transform: translateY(...)` suave); efeito de profundidade nas pontas (`scale(0.65)` / `scale(0.42)`) quando houver mais lâminas fora da janela; tooltip à esquerda (`01 · Título`) e contraste claro/escuro automático. Proibido esticar uma pílula gigante de ponta a ponta.
- **Anti-clipping e print:** `padding-top` blindado para a topbar nunca cobrir conteúdo (`1440×900`, `1366×650`, `1280×620`), mobile recomposto (`<= 860px`) e `@media print` 16:9 limpo (zerando `box-shadow` e `filter`).

### REGRA 5 — MOTOR OFICIAL DE CARROSSEL COVERFLOW 3D (`curvo-coverflow`)
Todo carrossel de mockups, cases ou galerias DEVE usar `templates/curvo-functional-signature/curvo-coverflow.css` e `curvo-coverflow.js` (API `window.initCurvoCoverflow(rootSelector)` com auto-init em `[data-curvo-coverflow]` e `.mock-stage`). **Proibido** grid estático simples com texto *"clique para ampliar"*:
- **Sangria lateral full-bleed:** `.mock-stage` com `width: 100vw; margin-left: calc(50% - 50vw); margin-right: calc(50% - 50vw);` protegido por `overflow-x: clip` na `.slide` pai (zero scroll horizontal).
- **Controles 100% ativos:** setas `<`/`>` (`z-index: 40`, `pointer-events: auto`, mínimo `44×44px`), clique nos cards vizinhos desfocados, dots + contador sincronizados, drag com mouse e swipe touch (`threshold 40px`).
- **Wheel horizontal no Trackpad macOS isolado da cortina vertical:** listener `wheel` (`{ passive: false }`) no `.mock-stage` para gestos horizontais (`|deltaX| > |deltaY|` acima de `18px`, ou `shiftKey + deltaY`) chamando `e.preventDefault()` e `e.stopPropagation()` com cooldown `420ms` (exatamente 1 card por gesto, sem disparar troca vertical de lâmina).
- **Lightbox + Download + Print:** clique na imagem central abre Lightbox (`×`/`‹`/`›`/`Esc`/`ArrowLeft`/`ArrowRight`); botão de download chama `e.stopPropagation()` e entrega `.png`/`.jpg` direto; em `@media print`, desmonta automaticamente para **Grade Estática 3×2 Grande e Nítida** (`filter: none; transform: none; opacity: 1;`) ocultando controles.

### REGRA 6 — PROFUNDIDADE ESTRATÉGICA EM MÚLTIPLAS LÂMINAS (BRANDBOOK)
- **Proibido** comprimir Manifesto, Posicionamento, DNA Estratégico e Identidade Verbal em 1 única lâmina rasa.
- Todo Brandbook Completo dedica **4 a 5 lâminas** ao Bloco Estratégico: (1) Manifesto & Tese Central, (2) DNA Estratégico & Pilares, (3) Posicionamento & Território de Mercado, (4) Identidade Verbal, Tom de Voz & Campo Léxico, (5) Arquitetura de Marca & Ecossistema.

### REGRA 7 — ESTRUTURA CANÔNICA DO GUIDE VISUAL TÉCNICO (21 BLOCOS ESSENCIAIS)
Todo Guide Visual Técnico segue integralmente `02_ESTUDO/ESTRUTURA_OBRIGATORIA_GUIDE_VISUAL_CURVO_LABGENS.md`:
Capa Oficial (01), Sumário Interativo (02), Ativos Distintivos (03), Construção do Símbolo (04), Assinaturas/Área de Proteção/Redução (05), Proibições (06), Território Cromático Defensivo + WCAG + Tokens (07), Tipografia + Download de Fontes (08), Grid 8px e Aspect Ratios (09), Orçamento de Elementos PP/P/M/G (10), Identidade Verbal Operacional (11), Direção Fotográfica (12), Vídeo/Reels/Motion/Áudio (13), Ecossistema Digital e Avatares PNG (14), Iconografia 100% Completa (15), Aplicações em Carrossel Coverflow 3D -> Grade 3×2 PDF (16), Matriz Universal de Aplicação (17), Arquitetura de Entrega & Governança (18), **Auditoria Pre-Mortem com os 5 Portões Obrigatórios** (19), Central de Downloads & Kits Completos `.zip` offline (20) e Capa de Encerramento Oficial (21).

### REGRA 8 — DOWNLOADS UNIVERSAIS (DESKTOP + SAFARI iOS) E CENTRAL DE KITS `.ZIP` OFFLINE
- **Padrão único de download (Desktop + Safari iOS):** usar exclusivamente **`Blob` + `<a download>`** 100% offline, com conversão automática **`WebP -> PNG/JPG`** via `<canvas>.toBlob(...)` (`PNG` para artes/logos/capas/avatares, `JPG` para fotos, `SVG` para vetores). **Estritamente proibido** entregar `.webp` ao usuário e **proibido** depender de `navigator.share` / AirDrop.
- **Botões por lâmina de ativo:** todo Brandbook, Guide Visual, Portal e página de ativos inclui botões diretos de download em cada bloco utilizável (Logos SVG/PNG, Tokens `.css`/`.json`, Fontes `.ttf`/`.woff2`/`.zip` ou links Google Fonts preservados no PDF, Avatares PNG, Iconografia SVG/PNG, Mockups PNG/JPG).
- **Iconografia 100% completa no Guide Visual:** exibir todos os 32 ícones em cards compactos (`[01. + ícone 20×20px + título 12.5–13px]` na mesma faixa, categoria `10px` abaixo, botões `SVG / PNG / ↓` de `22px`) sem sobrepor a topbar nem cortar a última fileira.
- **Lâmina pré-final de Central de Downloads (`.zip` offline):** antes da Capa de Encerramento, incluir empacotador ZIP leve em JS puro (método STORE, zero CDN) agrupando por categoria + botão **Kit Completo (.zip)**.
- **Impressão limpa:** ocultar `.gv-dl-btn`, `.kit-dl-btn` e `.copy-btn` no `@media print` (`display: none !important;`), preservando hiperlinks vetoriais reais quando houver links externos de kit/fontes.

### REGRA 9 — MATRIZ UNIVERSAL DE APLICAÇÃO EM SUPORTES & AMBIENTES (O "PORQUÊ")
Todo Brandbook e Guide Visual inclui a matriz replicável explicando o racional técnico para qualquer suporte:
- **Cilíndrico/Curvo** (caneca, copo, garrafa): máx. `25%–32%` da face visível, terço superior-médio, Mono 1 cor em vidro/metal.
- **Plano Vertical** (caderno, caixa, capa): grid `8px`, margem mínima `2x`, lockup vertical centralizado ou horizontal no topo esquerdo.
- **Plano Horizontal Largo** (desk mat, banner, fachada, Meet): lockup horizontal 1 linha, `18%–25%` da largura útil, Key Line de canto.
- **Têxtil & Costura** (tote, sleeve, uniforme): respiro `2x` de costuras; `< 45 mm` usar só símbolo.
- **Micro-escala & Digital** (caneta, favicon, avatar): Orçamento PP (apenas símbolo `>= 24px` / `>= 10mm`).
- **Materialidade:** Claro/Mineral -> Positivo; Escuro/Floresta/Foto -> Negativo; Vidro/Laser/Baixo-relevo/Hot-stamping/Silk 1 cor -> Mono.

### REGRA 10 — DIREÇÃO FOTOGRÁFICA EDITORIAL CONTEXTUAL
- Toda fotografia deve ilustrar diretamente o assunto da página (consultoria estratégica, arquitetura minimalista, mesa de conselho, impressos editoriais de luxo, estúdio ou retratos sóbrios de liderança), tratada em **P&B / duotone Grafite `#141414` -> Mineral `#F6F6F4`** (`45–85 KB` otimizada), deixando coloridos apenas mockups reais da marca.
- **Proibido** fotos genéricas ou sem contexto (parede de tijolo, sombra de persiana, texturas aleatórias). Em páginas puramente técnicas/tabelas, usar diagramação editorial limpa com elementos da marca.

### REGRA 11 — ZERO CORTE DE TABELAS, ZERO PÁGINA VAZIA E LARGURA MÁXIMA EDITORIAL
- **Trava anti-overflow em tabelas (`.tb`, `.row`, `.c2`–`.c7`):** toda coluna flexível usa `minmax(0, 1fr)`, `min-width: 0`, `box-sizing: border-box`, `overflow-wrap: break-word` e `max-width: 100%`.
- **Zero página solta no vazio:** páginas curtas usam composição editorial intencional (Split 50/50 com foto pertinente ou card estruturado).
- **Trilho central em telas grandes (Portais, Painéis e Web Apps):** conteúdo estrutural sempre dentro de `max-width: 1280px` (teto absoluto `1320px`), `width: 100%`, `margin-inline: auto` e `padding-inline: clamp(20px, 4vw, 48px)`. Fundos/headers podem ser `100%` full-bleed, mas o conteúdo interno alinha exatamente ao mesmo trilho `1280px`.

### REGRA 12 — PORTUGUÊS IMPECÁVEL, MICROTIPOGRAFIA, DATAS REAIS E ZERO COPY DE BASTIDOR
- **Acentuação e microtipografia:** 100% acentuado (`Negócios`, `Diagnóstico`, `Estratégia`, `Sumário`, `Aprovação`, `Aplicações`); `text-wrap: balance` em títulos, `text-wrap: pretty` em parágrafos, zero palavras órfãs ou preposições/artigos pendurados no fim da linha; lead em no máximo 2 linhas.
- **Zero travessões:** proibição absoluta de `—` e `–` em títulos, kickers e textos visíveis.
- **Hierarquia de títulos compostos (zero barra `/` solta):** nunca deixar `/` pendurada separando dois níveis; quebrar em 2 linhas distintas (nível 1 peso `600–700`, cor primária; nível 2 logo abaixo em peso `400–500`, `75–82%` do tamanho, `#4A5550` no claro ou `rgba(246,246,244,0.78)` no escuro). Em kickers mono de linha única, usar ponto médio `·`.
- **Zero copy de bastidor em peças públicas/clientes:** proibido `ATO 1/2/3`, `18 LÂMINAS`, `100% OFFLINE · SAFARI`, `PDF ESTÁTICO 16:9`, códigos de pastas (`01_BRANDBOOK/`, `02_GUIDE_VISUAL`, `05_FINALIZADOS/`, `02_ESTUDO → APR`), nomes de benchmarks (`Modelo Sadia`, `IBM 2x`, `Modelo ibis`, `Starbucks`, `Mailchimp`, `Electrolux`, `Heineken`), *"clique para ampliar"*, nomes de scripts/viewports (`auditar_finalizados_carola.py`, `1366×650`, `sem Ghostscript`), `IA`/`AI`/`k9`/`v2`/`bigk` e etiquetas de formato dentro da arte (`"Reels"`, `"Story"`, `"Feed"`, `"Carrossel"`, `"Capa"`).
- **Datas e anos reais:** validar sempre no calendário real antes de exportar (ex.: Natal é **25 de dezembro**, nunca 24; Natal de dezembro de 2026 nunca exibe `2027`).

### REGRA 13 — SINCRONIA MATEMÁTICA DE NAVEGAÇÃO
- Ao adicionar, remover ou reordenar lâminas, validar automaticamente `slides.length === railDots.length === totalCounter` e garantir que todos os links do Sumário, Topbar e `.rail-dot` apontem para o índice real.

### REGRA 14 — BLINDAGEM OBRIGATÓRIA SAFARI MAC + SAFARI iOS (WEBKIT REAL)
Toda entrega web (Portais, Sites, Brandbooks, Guides Visuais, Manuais, Propostas) deve blindar os 10 pontos abaixo e passar em **Playwright WebKit real** (Desktop Safari `1440×900` + iPhone 15 Pro `390×844` touch com margem segura inferior de `80px`):
1. **Viewport dinâmico & Safe Area:** `viewport-fit=cover`, `100dvh` (fallback `100vh`), `visualViewport`, `-webkit-text-size-adjust: 100%`, `safe-area-inset-top/bottom`, `orientationchange` e escala mínima `<= 0.14` (nunca `0.25`).
2. **Anti-zoom iOS em inputs:** em `@media (max-width: 860px)`, `input, textarea, select { font-size: 16px !important; }`.
3. **Prefixo `-webkit-backdrop-filter`:** sempre declarar junto de `backdrop-filter`.
4. **`position: sticky` sem `overflow: hidden` no pai:** usar `overflow: clip` em ancestrais de `sticky` ou modais flex 3 zonas (`header` + `body` rolável `min-height: 0` + `footer` sticky).
5. **Zero scroll duplo em modais iOS:** `overscroll-behavior: contain` e `-webkit-overflow-scrolling: touch`, travando scroll do fundo.
6. **Clipboard blindado no iOS:** chamar `navigator.clipboard.writeText(texto)` sincronamente no clique (sem `await` prévio), com fallback `textarea` + `setSelectionRange(0, 99999)` + `execCommand('copy')`.
7. **Downloads universais no Safari iOS:** seguir integralmente a **Regra 8** (`Blob` + `<a download>` com conversão `WebP -> PNG/JPG`, proibido `.webp` e proibido `navigator.share`/AirDrop).
8. **Vídeos no iOS:** `<video playsinline webkit-playsinline preload="metadata">` (`muted` se autoplay) + `poster` válido.
9. **Touch targets (`>= 44×44px`) & anti sticky-hover:** isolar hover puro em `@media (hover: hover) and (pointer: fine)`.
10. **Datas SQL no Safari:** normalizar timestamps trocando espaço por `T` (`.replace(' ', 'T')`) antes de `new Date(...)` para eliminar `Invalid Date`.

### REGRA 15 — PRODUÇÃO DIGITAL E SOCIAL: TRAVA DO KV-MÃE + LOTES DE PRANCHETAS
Regra sincronizada em `CONTEXT.md`, `REGRAS_CAPAS_REELS_PHOTOSHOP_CURVO_2027.md`, `skills/adobe-producao-publicitaria/SKILL.md` e `skills/photoshop-social-feed-story-carrossel/SKILL.md`:
- **Etapa 1 obrigatória (Trava do KV-Mãe):** em qualquer projeto de social media ou campanha em lote, criar e aprovar primeiro o **KV-mãe** (ex.: `1 feed + 1 story`) antes de desdobrar o restante da grade.
- **Etapa 2 obrigatória (Quebra em Lotes de Pranchetas):** **proibido** criar um único `.psd` gigante com 20–30+ pranchetas. Dividir projetos maiores em **lotes de no máximo 8 a 10 pranchetas por `.psd`** (organizados por semana ou bloco, ex.: `SEMANA_01_POSTS_01-10.psd`, `SEMANA_02_POSTS_11-20.psd`). Manter 1 `.psd` único somente quando a campanha inteira tiver até 10 pranchetas.

### REGRA 16 — CAPAS EDITÁVEIS DE REELS, POSTS E PEÇAS CURVO NO PHOTOSHOP 2027
Referência completa: [`REGRAS_CAPAS_REELS_PHOTOSHOP_CURVO_2027.md`](./REGRAS_CAPAS_REELS_PHOTOSHOP_CURVO_2027.md).
- **`.psd` editável com Pranchetas:** toda capa/peça nasce em `.psd` editável no Photoshop 2027 (`1080×1920`, 9:16, `150 ppcm` / 150 DPI, respeitando a **Regra 15** de KV-mãe e máx. 8–10 pranchetas por `.psd`) e exporta em `.png` de alta nitidez. Proibido gerar capa final apenas como HTML/CSS chapado.
- **Estrutura de camadas (grupos recolhidos ao salvar):** `01_TEXTOS` (editável), `02_ASSINATURA` (vetor/Smart Object), `03_CONTRASTE_LEITURA` (degradê sutil AA/AAA sem cobrir rostos), `04_FOTO_BASE` (**full-bleed `1080×1920`** em Smart Object embutido; proibido foto presa em caixinha quadrada sobre fundo branco repetitivo), `05_GUIAS_FEED_4X5` (`Y=285px` a `Y=1635px`, margens laterais `90px`).
- **Assinatura sempre à direita:** `Curvo, Branding` **SEMPRE no rodapé DIREITO** (`X=990` em `1080px`). Proibido colocar na esquerda ou no topo em capas, posts e peças sociais.
- **Social media com foco absoluto na imagem:** priorizar fotografia real da obra/produto/cena (alternando retratos editoriais com fotografia arquitetônica/contextual), sem cards fracos com texto grande sobre fundo liso e sem mockups de marcas antigas.
- **Retrato meio corpo centralizado:** quando a protagonista aparecer, enquadrar em meio corpo centralizado com topo da cabeça seguro abaixo de `Y=285px` (nunca cortar cabeça no recorte 4:5).
- **Tipografia, equilíbrio óptico e contraste adaptativo:** quebrar títulos sem palavra sobrando na ponta; no máximo 2 níveis de texto (título Bold maior + subtítulo Regular/Light menor); quando o kicker subir para área clara (ex.: céu), usar cor escura (`#141414` ou `#152A22`); zero redundância (não repetir mesma palavra/data no topo e rodapé).
- **Sincronia no Portal Lab.Gens:** atualizar os 3 pontos juntos (Dropbox + Preview + Baixar `.png`, nunca `.webp`) com `?v=` novo; exibir nota discreta de sugestão de capa para roteiros não gravados; abrir sempre em lightbox fullscreen com `×`.

### REGRA 17 — QA AUTOMÁTICO + INSPEÇÃO VISUAL REAL ANTES DE DECLARAR PRONTO
Nenhuma entrega é dada como concluída sem:
1. **Varredura DOM automática em 100% das lâminas** via `node templates/curvo-functional-signature/curvo-qa-audit.mjs` / Playwright nos viewports `1920×1080`, `1920×960`, `1512×820`, `1280×720`, `1440×900`, `1366×650` + WebKit `1440×900` e `390×844`, comprovando zero em: `horizontalOverflow`, `topbarOverlap`, `verticalClip` (`maxBottom <= innerHeight - 16`), `brokenImages`, `brokenLogos`, `backstageCopy`, `emDashes`, `missingAccents`, `consoleErrors`, `pageErrors` (`Invalid Date` = 0), `inputsBelow16px` e `bottomActionButtonsVisible === true`.
2. **Inspeção visual real de prints** das páginas críticas (Capa, Sumário, Manifesto/DNA, Tabelas, Iconografia completa, Carrossel Coverflow + Grade 3×2 no PDF, Páginas com Foto e Capa de Encerramento).
3. **PDF estático re-exportado e conferido** via Chrome headless (nunca entregar HTML novo com PDF antigo).
