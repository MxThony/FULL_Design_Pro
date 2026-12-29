# Repertório Vivo de Feeling — Ajustes Finos do Estúdio

> **Memória viva de direção de arte e pós-produção (Curvo Branding & Lab.Gens).**
> Leitura obrigatória para [`agents/diretor-acabamento.md`](../../agents/diretor-acabamento.md) e para qualquer agente antes de finalizar entregas de vídeo (Premiere Pro / Remotion / FFmpeg) ou design estático (Photoshop 2027).
> Sempre que o usuário fizer uma correção manual de ritmo, corte, cor, enquadramento ou tipografia, registre o aprendizado no bloco **Append-Only** ao final deste arquivo.

---

## 1. Premiere Pro / Vídeo / Reels

### Ritmo, Cortes e Câmera
- **Cadência visual de 2–4 segundos:** cortes ou mudanças visuais relevantes a cada **2 a 4 segundos** (nunca deixar uma tela parada por 6s+ lendo texto chapado).
- **Corte na batida:** sincronizar cortes secos, entradas de elementos e mudanças de cena exatamente na batida da trilha sonora.
- **Speed-ramps com intenção:** usar acelerações e desacelerações motivadas pelo movimento da cena ou pela música; **proibido** usar transições genéricas gratuitas (zoom blur de preset, glitch sem contexto, wipe datado).
- **Zero frame estático com cara de slide:** todo quadro precisa ter presença cinematográfica (push-in sutil, paralaxe em camadas, movimento real de câmera ou gravação real de tela/rolagem — nunca PNG parado simulando site).

### Áudio, Ducking e Masterização
- **Ducking limpo da trilha:** manter a trilha em **`-14 dB` a `-15 dB`** sob a voz narrada, subindo suavemente para **`-6 dB` a `-8 dB`** em respiros, ganchos e transições sem fala.
- **Masterização obrigatória:** exportar em AAC 48 kHz estéreo 320 kbps com loudness integrado em **`-14 LUFS`** (`±0.5 LUFS`), validado via `ffprobe` / `ebur128`.
- **Nunca entregar mudo:** todo vídeo final deve ter trilha coerente + SFX sutis e táteis nos cortes principais.

### Legenda, Safe Zone e Assinatura
- **Legenda Geist limpa:** fonte `Geist`, no máximo **3 palavras por bloco**, destaque na palavra ativa com **reflow real sem sobreposição** de texto.
- **Safe Zone 9:16 (`1080×1920`) respeitada:** topo `>= 180px`, base `<= 1580px` (margem inferior `>= 320px`, zona ideal de legenda `Y=1350–1440px`), lateral direita `>= 124px`.
- **Identidade oficial:** Sistema **F9** oficial + assinatura `Curvo, Branding` conforme o Brandbook 2027 (proibido `K9`/`bigk`, proibido `"Identidade por"`).

---

## 2. Photoshop 2027 / Social Media / Capas

### Fluxo de Produção e Organização
- **KV-mãe aprovado antes do lote:** nunca desdobrar uma grade inteira antes de aprovar o KV-mãe (ex.: `1 feed + 1 story` ou capa piloto).
- **Limite de 8 a 10 pranchetas por `.psd`:** proibido criar `.psd` gigante com 20–30+ pranchetas; dividir campanhas maiores por semana ou bloco (`SEMANA_01_POSTS_01-10.psd`, `SEMANA_02_POSTS_11-20.psd`).
- **Camadas limpas e incorporadas:** sempre *Place Embedded* (nunca *Place Linked*), vetores como Objeto Inteligente e grupos recolhidos ao salvar.

### Tipografia, Hierarquia e Contraste
- **Equilíbrio óptico de quebra de linha:** quebrar títulos para manter blocos harmônicos sem palavra sobrando na ponta da linha de cima nem órfã na última linha (ex.: `Construir uma` / `vez não basta.` em vez de `Construir uma vez` / `não basta.`).
- **Hierarquia clara de peso e tamanho (máx. 2 níveis):** título principal grande em Bold + subtítulo/pergunta menor em Regular/Light; proibido bloco corrido de texto na capa.
- **Contraste adaptativo do kicker:** quando o kicker subir para áreas claras da foto (como céu ou parede clara), usar **cor escura** (`#141414` ou `#152A22`) e ajustar o enquadramento do Smart Object se galhos/ruídos atrapalharem a leitura.

### Enquadramento, Respiro e Assinatura
- **Retrato meio-corpo centralizado sem cortar cabeça no 4:5:** quando houver retrato na capa `1080×1920`, ampliar o Smart Object para meio-corpo centralizado mantendo o topo da cabeça sempre seguro dentro do corte central 4:5 (`Y=285px` a `Y=1635px`, margens laterais `90px`).
- **Foto full-bleed com respiro contido:** a fotografia sangra de ponta a ponta sem sufocar o respiro negativo; degradê de leitura sutil apenas atrás do texto, sem cobrir rostos.
- **Assinatura `Curvo, Branding` sempre à direita:** posicionada no rodapé **direito** (`X=990` em `1080px`), dentro da zona segura 4:5, nunca à esquerda ou no topo.
- **Zero texto de bastidor:** nunca estampar `"Reels"`, `"Story"`, `"Feed"`, `"Carrossel"`, `"Capa"`, travessões (`—`/`–`) ou datas fictícias dentro da arte.

---

## 3. Registro de Novos Ajustes (Append-Only)

> Adicione novas entradas em ordem cronológica sempre que uma correção manual do usuário revelar um novo critério de acabamento. Formato sugerido:
> `- **[AAAA-MM-DD] [Premiere | Photoshop] — Título curto:** o que foi ajustado manualmente e a regra permanente extraída.`

- **[2026-12-28] [Geral] — Inauguração do Repertório Vivo:** consolidação inicial dos critérios de ritmo/áudio/legenda de Premiere Pro e KV-mãe/lotes/enquadramento/tipografia de Photoshop 2027.
