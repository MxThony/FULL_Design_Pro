# Repertorio Tecnico: Video IA, Blender Headless e Clone Realista

Curadoria leve de referencias, templates e workflows reutilizaveis do estudio. Nunca salve arquivos pesados (`.mp4`, `.mov`, `.wav`, checkpoints `.safetensors`) aqui.

## Estrutura de Pastas

- `direcao/`: referencias de enquadramento, lentes, luz e linguagem de camera.
- `roteiros/`: templates de `shotlist.json`, prompts estruturados e guias de teste A/B.
- `bpy_templates/`: presets de cena e movimentos de camera em Python (`bpy`) para Blender headless.
- `workflows/`: arquivos `workflow_api.json` validados para execucao headless no ComfyUI (Colab Pro).
- `voz/`: guias de gravacao de amostra limpa (15 a 30s), checklists de prosodia PT-BR e presets de pos-processamento -14 LUFS.

## Categorias de Curadoria (GitHub e Modelos)

### Video V2V, Multi-Ref e Costura
- **ComfyUI-Tessiiiz-WanVideoToolkit**: controle Multi-Ref e utilitarios para Wan 2.2 Fun VACE.
- **ComfyUI-Wan-VACE-Video-Joiner**: costura continua de takes de 5 a 8s para videos longos (>60s).
- **Wan 2.2 VACE**: motor open-weight Apache 2.0 (uso comercial liberado, sem audio nativo).
- **Lightricks/LTX-2 (LTX-2.5)**: prototipos rapidos com audio (codigo Apache 2.0; conferir licenca comunitaria dos pesos).

### Lookdev de Frame 0, Mascara e Luz
- **FLUX.1 Fill**: inpainting/edicao precisa de roupa, cenario e objetos no Frame 0.
- **SAM 2**: segmentacao de sujeito/fundo com alta precisao.
- **IC-Light**: relighting coerente no Frame 0 antes do disparo V2V.

### Profundidade, Camera e Animacao Facial / Lip-Sync
- **Depth Anything V2**: mapa de profundidade a partir de video real para atuacao complexa de rosto e maos.
- **LivePortrait**: transferencia de expressoes faciais e direcao de olhar.
- **LatentSync**: sincronizacao labial de alta fidelidade guiada por audio -14 LUFS.

### Clonagem de Voz PT-BR Local (Mac M3 Max)
- **Qwen3-TTS (`Qwen3-TTS-12Hz-1.7B-Base`)**: Apache 2.0, padrao comercial aberto para TTS zero-shot.
- **mlx-audio**: execucao nativa otimizada em Apple Silicon (M3 Max).
- **Chatterbox PT-BR (Multilingual V3)**: MIT, leve, marca d'agua inaudivel Perth (manutencao encerrada em ago/2026).
- **Seed-VC (v1/v2)**: Speech-to-Speech / Voice Conversion sobre atuacao guia humana (conferir licenca do checkpoint escolhido).
