---
name: kling-clone-boutique
description: Pipeline completo de Reels/filmes de clone fotorrealista (Blender 3D Previs + frame0 1:1 + Kling 4.0 Omni/Flash + color grading 35mm + voz anti-IA + trilha 120 BPM + legenda dinamica Geist com reflow + F9 top-right + assinatura vertical animada oficial). Use em qualquer producao ou edicao de video clone da Curvo Branding, Lab.Gens ou clientes.
---
# Skill: Kling Clone Boutique (Curvo / Lab.Gens)

## 1. Previs 3D (Blender via agy)
- Salvar prompts >5 linhas em `.md` e enviar apenas 1 linha no `agy`.
- Exportar `720x1280`, `24 fps`: `<cena>_preview.mp4`, `<cena>_frame0.png`, `<cena>_contact_sheet.png`.

## 2. Frame 0 (1:1 com o 3D)
- Gerar `01_IMAGE1_frame0.jpg` ancorado no `<cena>_frame0.png` + `identity_master` + cenário de referência.

## 3. Kling 4.0 Omni (Falas) e Kling 4.0 Flash (B-rolls 4s)
- Prompts SEMPRE com `@Image1`, `@Image2`, `@Video1`, `@Voz` (nunca `[Image1]`).
- Adicionar +1s a +2s de folga em cenas faladas para preservar cadência natural.
- Desligar botão `Audio` quando anexar `@Video1` 3D mudo; conferir `720p · Xs · 9:16`; baixar sem marca d'água.
- Usar **Kling 4.0 Flash** para B-rolls de 4s sem fala (~40% menos créditos).

## 4. Pós-Produção Boutique 1080p
- Rodar `scripts/tratar_lote_kling_1080p.py` (upscale `1080x1920` zero crop + color grading 35mm unificado + voz anti-IA `-14 LUFS` + WAVs 48 kHz).
- Aplicar speed-ramps (abertura ~1.4x com zoom-in, B-rolls ~1.35x de 1.2s-1.5s, pilastra ~2.2x, claquete 1.5x-1.9x -> CLACK -> slow-mo ~0.40x).
- Mixar trilha rítmica audível (`-14/-15 dB` sob a voz, `-6/-8 dB` em aberturas/transições/fechamento) + SFX sutis.
- Renderizar legenda dinâmica `Geist` com `scripts/gerar_legenda_reflow_geist.py` (3 palavras/bloco, palavra ativa Bold `1.12x` com reflow real, Safe Zone `Y=1350-1440px`, sem sombra pesada).
- Posicionar `curvo-simbolo-f9-negativo.png` (`~62px`, `Y=195px`, `right=95px`, opacidade `0.82`) e fechar com transição suave para Grafite `#141414` + `curvo-simbolo-f9-negativo-alpha.webm` grandão fechando no lockup vertical oficial (`Curvo,` Bold + `Branding` Light, zero corte de letra).
- Validar sempre `QA_TIMELINE_CONTACT_SHEET.png` + `ffprobe`/`ebur128`.
