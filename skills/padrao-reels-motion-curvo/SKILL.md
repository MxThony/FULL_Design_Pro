# REGRAS OFICIAIS DE MOTION, REELS E TIPOGRAFIA (CURVO BRANDING & LAB.GENS)

Arquivo de leitura obrigatoria para qualquer agente (agy, OpenCode, Claude Code, Aider) antes de criar ou editar qualquer video, Reels, teaser, brandbook ou apresentacao.

## 1. REGRA DE OURO DOS ASSETS (PROIBIDO INVENTAR OU PEGAR TESTES)
- **Sempre usar ativos finais aprovados** antes de desenhar qualquer coisa em codigo.
- **Videos prontos tem prioridade maxima** sobre imagens estaticas. Para mostrar sites ou brandbooks interativos, **grave video real da rolagem ao vivo (Playwright `recordVideo` em 60fps/30fps com as animacoes reais rodando)** e use `<OffthreadVideo>` no Remotion. **PROIBIDO** simular rolagem de site movendo uma imagem PNG estatica.
- **PROIBIDO** puxar imagens de pastas de teste ou rascunho (ex.: `flow-mcp-out/`, `*_test`, `*_preview`, `_reprovadas_nao_usar/`).
- **Món (Lab.Gens) — REGRA INVIOLAVEL:** usar SEMPRE os arquivos oficiais `/Users/macbookpro/mon_3d_exports/mon-3d.glb`, `/Users/macbookpro/mon_3d_exports/mon-3d-render.png` e a implementacao real em `/Users/macbookpro/workspace-ia/site_labgens`. **PROIBIDO** usar ilustracoes 2D rascunhadas (como `mon_neutro.png`) ou versoes geradas por IA. **O Món NAO tem boca** (proibido desenhar boca, sorriso ou traco abaixo dos olhos; toda expressividade vem apenas dos olhos em pilula `#1E3A2F`, piscadas, inclinacao suave e orbita do anel de vidro fosco).
- **youboost:** usar SEMPRE a pasta `ENTREGA_CLIENTE_FINAL` (ou `public/assets/videos_aprovados/`). Nunca usar rascunhos `l3_*` ou `l4_*`.
- **Curvo Branding 2027:** usar SEMPRE o **Sistema F9** oficial (`05_FINALIZADOS/04_LOGO/curvo-simbolo-f9-*.svg` e `curvo-simbolo-f9-negativo-alpha.webm`), e capturas reais de `01_BRAND_BOOK_DNA/index.html`, `03_SITE/site-novo-2027/index.html`, `04_PROPOSTA/PROPOSTA_2027/Trabalhar nessa pasta/index.html` e `05_PORTFOLIO/ACERVO/`. Proibido usar o antigo símbolo `K9`/`bigk`/`k9.js`.

## 2. TIPOGRAFIA E QUEBRA DE LINHA EM PORTUGUES (ZERO AJUSTE MANUAL)
- **Proibido palavra orfa** (uma unica palavra sobrando na ultima linha de paragrafo ou titulo).
- **Proibido preposicao, artigo ou conjuncao solta no fim de linha** (`de`, `da`, `do`, `das`, `dos`, `por`, `para`, `com`, `em`, `no`, `na`, `e`, `o`, `a`, `um`, `uma`, `&`).
- **Obrigatorio no codigo (HTML/React/Remotion):**
  1. Usar `textWrap: 'balance'` em titulos e `textWrap: 'pretty'` em paragrafos.
  2. Usar espaco inquebravel (`\u00A0` / `&nbsp;`) ligando preposicoes/artigos a palavra seguinte e ligando as duas ultimas palavras de todo paragrafo.
  3. Definir `maxWidth` intencional por bloco para garantir ritmo visual equilibrado (maximo 2 a 3 linhas por tela em Reels).
  4. **Zero travessoes longos** (`—` ou `–`), **zero emojis como icones de UI**, **zero `"v2"`**.

## 3. RITMO, CAMERA E PRESENCA EDITORIAL (PROIBIDO VIDEO COM CARA DE SLIDE)
- **Nenhum quadro estatico ou vazio:** todo frame deve ter movimento continuo sutil de camera (push-in, paralaxe em 2 a 3 camadas, profundidade de campo ou transicao em cortina).
- **Ritmo firme de Reels:** cortes ou mudancas visuais relevantes a cada **2s a 4s** (nunca deixar uma tela parada por 6s+ lendo texto chapado).
- **Safe Zone obrigatoria (1080x1920):** topo >= 180px, base <= 1580px (margem inferior >= 320px), direita >= 124px.
- **Mockups de celular:** Dynamic Island discreta e fiel a proporcao real (~44x11px em frame de 340px), nunca gigante ou atrapalhando o layout.

## 4. AUDIO OBRIGATORIO EM 100% DOS VIDEOS (NUNCA ENTREGAR MUDO)
- Todo video final deve sair com **trilha sonora coerente + efeitos sonoros (SFX)** sincronizados nos cortes e movimentos principais (cliques tateis, whooshes suaves, impactos graves sutis, chimes leves).
- **Masterizacao obrigatoria:** AAC 48 kHz estereo 320 kbps, loudness integrado em **-14 LUFS (+-0.5 LUFS)**, validado via `ffprobe` e `ffmpeg ebur128` antes de dar a tarefa como concluida.

## 5. ASSINATURA OFICIAL CURVO, BRANDING 2027 (SEGUIR O BRANDBOOK AO PE DA LETRA)
- Sempre exibir o **símbolo F9 oficial** (`05_FINALIZADOS/04_LOGO/curvo-simbolo-f9-*.svg` e `curvo-simbolo-f9-negativo-alpha.webm`, 8 Mineral + 1 Sage `#8FB8A5` no escuro, ou 8 Tinta `#0D0D0D` + 1 Verde Floresta `#1E3A2F` no claro; proibido usar o antigo `K9`/`bigk`) ao lado ou acima do wordmark oficial `Curvo, Branding` (Geist 700 para `Curvo,` e Geist 300 `0.86em` para `Branding`, sempre alinhado à esquerda).
- **Proporção obrigatória do F9 (NUNCA deixar o símbolo pequeno):**
  - **Lockup horizontal 1 linha (`Curvo, Branding`):** caixa do F9 = **1.7x a 1.9x** o `font-size` do wordmark (ex.: wordmark 52px -> F9 88px; wordmark 24px -> F9 46px).
  - **Lockup horizontal com wordmark em 2 linhas (`Curvo,` / `Branding`):** caixa do F9 = **1.9x a 2.5x** a altura total do wordmark empilhado (ex.: wordmark 160px de altura -> F9 320px a 400px; nunca menor que a altura do texto).
  - **Lockup vertical (F9 centralizado acima + texto alinhado à esquerda):** caixa do F9 = **2.1x a 4.2x** o `font-size` (ex.: encerramento 60px -> F9 255px; card 38px -> F9 82px).
- **Background:** símbolo F9 gigante desfocado (`blur(6px-8px)`) em baixa opacidade (`0.06-0.10`) com movimento lento.
- **Seta oficial 45 graus:** espessura grossa fiel ao Brandbook, animada saindo e entrando em máscara (`overflow: hidden`).
- **Proibido** escrever `"Identidade por"` ou `"por"` antes de `Curvo, Branding` (usar sempre o lockup oficial F9 + `Curvo, Branding`).
- **Proibido** laranja/coral (`#E65D4F`), roxo/neon, glow LED exagerado ou serifas.

## 6. GATE DE AUDITORIA ANTES DE RENDERIZAR O MP4 FINAL
Antes de gerar o MP4 final, o agente DEVE:
1. Renderizar prancha de stills dos atos principais com grade de safe zone.
2. Conferir visualmente: zero palavras orfas, zero preposicoes soltas, zero imagens reprovadas, identidade fiel aos arquivos oficiais (ex.: Món comparado com `mon-3d-render.png`).
3. Conferir no `ffprobe`: `1080x1920`, `30 fps`, `H.264 yuv420p bt709`, `AAC 48 kHz`, `-14 LUFS`.
4. Copiar o MP4 final limpo para `CURVO_BRANDING/05_FINALIZADOS/04_MIDIA DIGITAL/`.
