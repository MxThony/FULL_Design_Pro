# Regras Permanentes do Workspace (`IA_automa-o`)

## REGRAS INEGOCIÁVEIS CURVO BRANDING & LAB.GENS 2027
- **Identidade oficial sempre vence esboço antigo:** nunca copiar estética de esboço antigo da Carola (como títulos de capa gigantes de 168px) quando já existe o `brandbook-curvo-2027.html` aprovado. Seguir sempre a escala tipográfica, paleta (Mineral `#F6F6F4`, Grafite `#0D0D0D`, Floresta `#1E3A2F`, Sage `#8FB8A5`), lockup oficial F9 + wordmark e seta 45° `↗` (nunca piscando).
- **Proibição definitiva do símbolo aberto antigo (`bigk` / antigo K9):** proibido existir em qualquer arquivo ativo. Usar exclusivamente `05_FINALIZADOS/04_LOGO/curvo-simbolo-f9-*.svg`.
- **Regra de Fotografia e Ilustração Editorial:** toda imagem precisa ilustrar diretamente o assunto da página. Fotos editoriais devem seguir o padrão P&B de alto contraste da Curvo (deixando coloridos apenas mockups reais da própria marca em Mineral/Floresta). Proibido encher páginas com fotos genéricas ou aleatórias sem relação com o texto; quando a página for puramente técnica/tabela e não precisar de foto, usar diagramação editorial limpa com elementos da marca. Sempre comprimir/otimizar imagens para manter o HTML leve.
- **Regra de HTML Vivo e Responsivo:** Brandbooks e Guides Visuais usam motor interativo tela por tela (`.rail-nav`, teclado, wheel, blindagem anti-corte em janela achatada `1366×650`/`1280×620` + mobile `<= 860px` recomposto + `@media print`). Documentos longos (como o Manual de 6 Partes) mantêm leitura leve nas páginas internas, mas trazem capa principal e capas divisórias por Parte no padrão do Brandbook com animações editoriais calmas (F9 orbital sutil, seta `↗` suave sem piscar, barra de progresso/navegação por Parte para sensação clara de evolução).
- **Preservação e Higiene:** nunca apagar material original feito com a Carola (sempre preservar em `assets/originais_carola/`). Lab.Gens = segredo industrial (zero `.psd`/`.ai` entregues ao cliente); Curvo Branding = arquivos de base de produção apenas em `BASE_PRODUCAO/`. Zero travessões (`—`/`–`), zero `IA`/`AI`/`k9`/`v2` em peças públicas, zero coral/laranja `#E65D4F`, zero roxo/neon, zero emojis como ícone de UI.
- **Portão obrigatório antes de reportar "pronto":** rodar `scripts/auditar_entrega_curvo.py` e abrir visualmente os prints das páginas críticas.
- **Motor oficial obrigatório (`templates/curvo-curtain-engine/`):** todo HTML novo (Brandbook, Guide Visual, Proposta, Site, divisórias de Manual) DEVE injetar diretamente `curvo-curtain.css/js` (topbar flutuante em pílula sem barra preta fixa atrás + transição cortina uma lâmina sobre a outra + `.rail-nav`) e `curvo-mockups-showcase.css/js`. Proibido criar motor de rolagem próprio do zero.
- **Limpeza editorial absoluta (zero texto de bastidor):** Brandbooks, Guides Visuais e apresentações finais falam exclusivamente com voz editorial limpa de marca. Proibido incluir nas capas ou lâminas: pílulas técnicas de bastidor (`18 Lâminas · 3 Atos`, `100% Offline · Safari`, `PDF Estático 16:9`, `Zero Editáveis ao Cliente`), códigos de pastas internas fora de mapas de arquivo (`02_GUIDE_VISUAL`, `01_BRANDBOOK/`, `05_FINALIZADOS/`), nomes de referências/benchmarks em títulos (`Modelo Sadia`, `IBM 2x`, `Modelo ibis`, `Starbucks`, `Mailchimp`, `Electrolux`, `Heineken`), e nomes de scripts ou matrizes de teste internos (`auditar_finalizados_carola.py`, `1366×650`, `1280×620`, `sem Ghostscript`, `Safari Standalone`). Capas devem conter apenas assinatura oficial, título limpo, subtítulo curto de 1 linha e ano.

## 1. Economia de Contexto
- No início de cada sessão, leia apenas [`skills/INDEX.md`](./skills/INDEX.md) e carregue o `SKILL.md` completo somente quando o pedido ativar o gatilho correspondente.
- Consulte [`CONTEXT.md`](./CONTEXT.md) apenas quando precisar das convenções de infraestrutura ou de `2027/<Nome_do_Projeto>/Assets/`.

---

## 2. Atalhos Permanentes de Aulas no Obsidian (`play` / `pausar` / `encerrar`)

### Gatilho `play`
Sempre que o usuário digitar apenas **`play`** ou **`play <argumentos>`** (ex.: `play <titulo>` ou `play <curso> | <modulo> | <titulo>`):
1. Inicie imediatamente **em segundo plano** (daemon / background, fora do sandbox no macOS para acessar BlackHole, Ollama e o cofre Obsidian) **sem rodar `--stop` manualmente antes** (o próprio `--play` já encerra qualquer gravação ativa e preserva o estado de pausa quando chamado sem argumentos):
   ```zsh
   .venv/bin/python -u scripts/anotar_aula.py --play "<argumentos_ou_vazio>"
   ```
   O flag `--play` já aplica automaticamente:
   - `--device "BlackHole"` (áudio interno via `Aula Multi-Output (BlackHole)`, sem microfone)
   - `--block-seconds 90`
   - `--llm ollama` com `--llm-model qwen2.5:7b`
   - `--finish-status concluida`
   - Memória de estado em `~/.config/anotar_aula/last_session.json`:
     - Se a última aula estiver **pausada** (`paused: true`) e o usuário digitar apenas `play`, **retoma exatamente a mesma aula** de onde parou (continuando blocos e consolidando a mesma nota).
     - Se a última aula tiver `0` blocos gravados e o usuário digitar apenas `play`, retoma a mesma aula.
     - Se a última aula já foi concluída (`paused: false`, blocos > 0) e o usuário digitar apenas `play`, auto-numera a próxima aula (`01 -> 02 -> 03...`).
     - Se passar apenas `<titulo>`, mantém último `curso`/`modulo` e auto-numera se necessário.
2. Confirme que o log exibiu `Gravando continuamente...` e informe o link clicável da nota no Obsidian para o usuário dar play na aula.

### Gatilho `pausar`
Sempre que o usuário digitar apenas **`pausar`**:
1. Execute:
   ```zsh
   .venv/bin/python scripts/anotar_aula.py --pause
   ```
   (suspende a captura de áudio da aula atual salvando o trecho parcial, **sem** encerrar a nota nem mudar o status para `concluida`; mantém `status: em-andamento` e `paused: true`).
2. Confirme ao usuário que a captura foi pausada, o arquivo segue aberto em `status: em-andamento` e informe o link da nota para retomar com `play`.

### Gatilho `encerrar`
Sempre que o usuário digitar apenas **`encerrar`**:
1. Execute:
   ```zsh
   .venv/bin/python scripts/anotar_aula.py --stop
   ```
   (envia `SIGINT` limpo para o processo `anotar_aula.py` em execução ou finaliza uma aula pausada, aguarda processar o bloco final e marca `status: concluida` no Obsidian).
2. Confirme ao usuário que a gravação foi encerrada, o `status: concluida` foi gravado e informe o link da nota salva no Obsidian.

---

## 3. Política Free-First & Proteção de Créditos (Google Flow / Kling / Magnific)
- **Proteção padrão no MCP `flow` (`~/.gemini/config/mcp_config.json`)**: `FLOW_MCP_DEFAULT_MAX_CREDITS=0` (modo *quote-only* / *dry-run* para qualquer geração ou extensão paga de vídeo; imagens com **Nano Banana 3** custam `0` créditos e passam normalmente).
- **Ordem obrigatória Free-First**:
  1. Gerar primeiro frames, rascunhos, personagens e imagens gratuitas (**Nano Banana 3** / cota diária no Google Flow).
  2. Quando aplicável para testes de movimento/vídeo sem custo, testar primeiro gratuitamente no **Wan 2.2**.
  3. **Nunca** gastar créditos pagos de vídeo no **Google Flow (Veo / Omni)**, **Kling** ou **Magnific** sem apresentar antes a cotação de créditos e receber aprovação explícita do usuário (passando `max_credits` explícito apenas após aprovação).
- **Login manual**: nunca peça senhas nem tente efetuar login pelo usuário; para autenticar o Google Flow, apenas abra o Chrome dedicado (`npm --prefix /Users/macbookpro/mcp-servers/flow-mcp run login`) e avise o usuário.

---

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
