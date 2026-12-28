# Fluxo Oficial: Reels e Filmes de Clone Fotorrealista (Padrão Boutique Curvo / Lab.Gens)

Este documento consolida o fluxo validado de ponta a ponta para produzir filmes verticais (`1080x1920`, 24 fps) com clone digital fotorrealista, câmera 3D real, voz clonada natural e pós-produção de campanha boutique.

## Visão Geral das 6 Fases

| Fase | Ferramenta | Entregável | Tempo Médio |
| :--- | :--- | :--- | :--- |
| 1. Roteiro e Decupagem | Gemini + Guia da Marca | 4 a 6 takes falados + 2 a 3 B-rolls de 4s | 10 min |
| 2. Previs 3D de Câmera | Blender Headless via `agy` | `<cena>_preview.mp4` + `frame0.png` + `contact_sheet.png` | 5 min |
| 3. `frame0` 1:1 Fotorrealista | Geração de imagem guiada pelo 3D | `01_IMAGE1_frame0.jpg` por cena | 5 min |
| 4. Geração de Vídeo | Kling 4.0 Omni (falas) + Kling 4.0 Flash (B-rolls) | `.mov` 720p sem marca d'água em `DOWLOAD_KLING/` | 10 min |
| 5. Tratamento 1080p + Voz Anti-IA | `scripts/tratar_lote_kling_1080p.py` | Clipes `1080x1920` com Color Grade 35mm + WAVs 48 kHz | 3 min |
| 6. Montagem Boutique + Legenda + Assinatura | `agy` + `scripts/gerar_legenda_reflow_geist.py` | MP4 final `-14 LUFS` + `QA_TIMELINE_CONTACT_SHEET.png` | 5 min |

## Regras de Ouro (Zero Retrabalho)

1. **Prompts no `agy`:** sempre salve prompts com mais de 5 linhas em arquivo `.md` e envie apenas 1 linha curta no `agy`: `Leia e execute exatamente o arquivo <caminho>.md`. Evita o bug de colagem multilinha com acentos no Antigravity CLI.
2. **Fidelidade 1:1 no Frame 0:** gere o `01_IMAGE1_frame0` usando sempre o `<cena>_frame0.png` do Blender + `identity_master` + referência do cenário. Qualquer desalinhamento de ângulo ou pilastra faz o Kling saltar no primeiro segundo.
3. **Prompts no Kling 4.0:** use SEMPRE `@Image1`, `@Image2`, `@Video1`, `@Voz` com espaços ao redor (nunca colchetes `[Image1]`). Sempre desligue o botão **Audio** quando subir `@Video1` 3D mudo e confira `720p · Xs · 9:16`.
4. **Folga de Cadência (+1s a +2s):** adicione 1 a 2 segundos extras nas cenas faladas no Kling 4.0 Omni para a voz clonada não acelerar e manter o timbre calmo real.
5. **Kling 4.0 Flash nos B-rolls:** cenas de apoio de 4s sem fala (zenital 90 graus, fachada de vidro/horizonte, over-the-shoulder) economizam ~40% de créditos mantendo a mesma física de câmera 3D.
6. **Download sem Watermark:** mantenha a opção sem marca d'água ativa no Kling Pro para fazer upscale 1080p com **zero crop**.
7. **Padrão Boutique de Edição:**
   - Color grading 35mm unificado em todos os clipes (highlight roll-off, lift suave, `saturation=0.91`, split-toning sutil, grão fino `noise=c0s=2.5`).
   - Trilha com batida audível (120 BPM, `-14/-15 dB` sob a voz, `-6/-8 dB` em aberturas/transições/fechamento) + SFX refinados (whooshes, reforço de claquete, sub-drop).
   - Legenda dinâmica `Geist` (blocos de ~3 palavras, palavra ativa `Geist Bold` + `1.12x` com reflow real frame a frame para zero sobreposição, sem sombra pesada, `Y=1350-1440px`).
   - Símbolo F9 negativo discreto (`~62px`, opacidade `0.82`) no canto superior direito da Safe Zone (`Y=195px`, `right=95px`), saindo antes da assinatura final.
   - Assinatura vertical oficial usando `curvo-simbolo-f9-negativo-alpha.webm` (nunca o `.webm` horizontal antigo que corta o `g` de `Branding`).
