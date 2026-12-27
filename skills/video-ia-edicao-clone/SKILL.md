---
name: video-ia-edicao-clone
description: Fluxos de producao de video com IA, edicao V2V no mesmo angulo, direcao de camera via Blender headless (bpy), clone realista visual e clonagem de voz PT-BR local no Mac M3 Max ou Colab Pro assincrono com Checkpoints Humanos.
source: local (IA_automa-o)
---

# Video IA, Edicao V2V, Blender Headless e Clone Realista

Skill oficial do estudio para estruturar, dirigir e executar producoes de video com IA, combinando pipeline open-weight no Colab Pro, voz local no Mac M3 Max, pacote Google (Flow Omni Flash 1.2 / Veo 3.1 Lite / Nano Banana 3) e ferramentas comerciais sob demanda.

Regras estruturais obrigatorias:
- Inspecione sempre `2027/<Projeto>/Assets/` antes de planejar ou rodar qualquer script.
- Salve arquivos intermediarios em `2027/<Projeto>/Work/` e entregas finais em `2027/<Projeto>/Entregaveis/` (nunca dentro de `IA_automa-o/`).
- Respeite rigorosamente os Checkpoints Humanos antes de disparar GPU pesada ou lip-sync.
- Comunicacao honesta: nunca declare um video ou audio pronto se apenas o codigo ou workflow foi escrito.

---

## 1. Matriz de Ferramentas e Decisao por Cenario

### A. Edicao no mesmo angulo (cenario, roupa, maquiagem, luz)
- **Open-Weight (Colab Pro):** FLUX.1 Fill + SAM 2 + IC-Light (Lookdev no Frame 0) + Wan 2.2 Fun VACE via ComfyUI API.
- **Pacote Google:** Flow Omni Flash 1.2 (V2V de 3 a 15s, rascunho 360p e upscale 1080p/4K) + Nano Banana 3 no Frame 0.
- **Comercial sob demanda:** Kling 3.0 Omni (`kling-cli`/API), Runway Aleph 2, Beeble SwitchX.

### B. Video base improvisado ou mudanca de angulo / direcao de camera
- **Open-Weight (Colab Pro):** Blender headless (`bpy`) ou Depth Anything V2 + Wan 2.2 Fun VACE Multi-Ref (`ComfyUI-Tessiiiz-WanVideoToolkit`) + LTX-2.5 para prototipo rapido com audio.
- **Pacote Google:** Flow Omni Flash 1.2 (Frames/Ingredients to Video + Omni Extend de 3 a 10s) e Veo 3.1 Lite (baseline 720p I2V, sem V2V/Extend).
- **Comercial sob demanda:** Kling 3.0 Omni (motion transfer), Magejutsu.

### C. Clone realista editorial/publicitario (imagem + movimento + voz)
- **Visual Open-Weight (Colab Pro):** treino de LoRA FLUX.1 (AI-Toolkit ou Kohya, 15 a 25 fotos) + PuLID/IP-Adapter para teste previo + Wan 2.2 / HunyuanVideo 1.5 + LivePortrait + LatentSync ou MuseTalk.
- **Visual Pacote Google:** Nano Banana 3 (ate 14 referencias em 1K/2K) + Flow Omni Flash 1.2 ou Veo 3.1 Lite.
- **Voz local no M3 Max (custo zero, obrigatoriamente antes do lip-sync):**
  - **Via A (TTS zero-shot):** `Qwen3-TTS-12Hz-1.7B-Base` (Apache 2.0, comercial liberado, via `mlx-audio` ou `qwen-tts`) ou `Chatterbox Multilingual V3 PT-BR` (MIT, leve, marca d'agua inaudivel Perth, manutencao encerrada em ago/2026).
  - **Via B (Speech-to-Speech / Voice Conversion para maxima naturalidade em PT-BR):** `Seed-VC` (v1/v2) transferindo o timbre do clone sobre uma atuacao guia gravada por humano (`Assets/atuacao_guia.wav`).
  - **Fine-tuning vocal opcional no Colab Pro:** 5 a 15 min de audio limpo para personas recorrentes, com pesos salvos em `Work/voz_modelos/`.
  - **Entrega comercial rapida via API:** `IA_automa-o/scripts/narrar_elevenlabs.py` (ElevenLabs / Gradium / Cartesia).

### D. Clone realista para volume ou videos longos (>60s)
- Fatiamento em takes de 5 a 8s + LatentSync/MuseTalk + costura via `ComfyUI-Wan-VACE-Video-Joiner`, ou HeyGen Avatar IV/V guiado pela trilha pronta em -14 LUFS.

---

## 2. Alertas de Licenca e Governanca

### Video
- **Wan 2.2:** Apache 2.0, uso comercial liberado, sem audio nativo.
- **LTX-2.5:** codigo Apache 2.0; pesos sob licenca comunitaria LTX (verificar limites comerciais antes de campanhas grandes).
- **HunyuanVideo 1.5:** Tencent Hunyuan Community License com restricoes territoriais e de escala.

### Voz
- **Qwen3-TTS (`Qwen3-TTS-12Hz-1.7B-Base`):** Apache 2.0, padrao comercial aberto recomendado.
- **Chatterbox Multilingual V3 PT-BR:** MIT (atencao: inclui marca d'agua inaudivel Perth; manutencao encerrada em ago/2026).
- **Seed-VC:** conferir sempre a licenca do checkpoint especifico escolhido antes de uso comercial.
- **Fish Audio Drama 3 / S2-Pro:** Community/Research License restrita; exige licenca paga para uso comercial.
- **F5-TTS (CC BY-NC 4.0) e XTTS-v2 (CPML):** uso estritamente restrito a laboratorio/testes internos.

### Consentimento Obrigatorio
- Exija autorizacao explicita e documentada da pessoa titular da voz e da imagem para qualquer uso comercial, publicitario ou distribuicao externa.

---

## 3. Os 4 Fluxos Operacionais e Checkpoints Humanos

Nenhum fluxo pode pular checkpoints humanos. Cada checkpoint trava o avanco ate aprovacao explicita.

### Fluxo 1: Edicao no mesmo angulo (V2V)
1. Fatiar o video base em takes de 5 a 8s com `scripts/preparar_video_ia.py` (FFmpeg + `faster-whisper` opcional) gerando `Work/00_cortes/`, `Work/01_frames_base/` e `Work/00_audio/audio_base_14lufs.wav`.
2. **Checkpoint 1 (Corte e Luz):** aprovar minutagem dos takes, ritmo de corte e diagnostico de iluminacao em `Work/shotlist.json`.
3. Lookdev no Frame 0 de cada take (FLUX.1 Fill + SAM 2 + IC-Light ou Nano Banana 3), salvando candidatos em `Work/02_frames_aprovados/`.
4. **Checkpoint 2 (Frame 0 Aprovado):** validar fidelidade de rosto, roupa, luz e cenario no Frame 0 antes de gastar GPU com video.
5. Disparo V2V assincrono (Wan 2.2 Fun VACE no Colab Pro ou Flow Omni Flash 1.2).
6. **Checkpoint 3 (Realismo e Pos):** revisar artefatos, aplicar film grain sutil e mux de audio -14 LUFS com `scripts/finalizar_video_ia.py`.

### Fluxo 2: Roteiro + Blender Headless (Mudanca de Angulo / Camera)
1. Estruturar `Work/shotlist.json` com duracao, lente em mm, movimento de camera, altura do sujeito e direcao de luz.
2. **Checkpoint 1 (Direcao):** aprovar roteiro tecnico e `shotlist.json`.
3. Rodar `scripts/blender_previs_headless.py` via `/Applications/Blender.app/Contents/MacOS/Blender -b --python ...` para gerar greybox metrico, preview leve, passe Depth/Mist normalizado, Canny e folha de contato (inicio, meio e fim). Para atuacao complexa de rosto ou maos, usar video real + Depth Anything V2 em vez de manequim 3D.
4. **Checkpoint 2 (Camera e Bloqueio):** aprovar enquadramento e movimento pela folha de contato e preview antes do lookdev.
5. Lookdev do Frame 0 a partir do frame inicial/depth aprovado.
6. **Checkpoint 3 (Frame 0 Aprovado):** validar estetica antes de renderizar video.
7. Preview rapido (LTX-2.5 ou Flow Omni 360p) -> render final (Wan 2.2 VACE Multi-Ref ou Omni upscale 1080p/4K).
8. **Checkpoint 4 (Entrega Final):** pos-producao local com `scripts/finalizar_video_ia.py`.

### Fluxo 3: Clone Realista Completo (Imagem + Movimento + Voz)
1. Curadoria de dataset: 15 a 25 fotos variadas com captions limpos + amostra limpa de voz de 15 a 30s (`Assets/voz_ref.wav` + transcricao exata em `Assets/voz_ref.txt`).
2. **Checkpoint 1 (Dataset e Consentimento):** validar qualidade das fotos, limpeza do audio de referencia e consentimento.
3. Treino de LoRA visual (FLUX.1 no Colab Pro em `/content/work`) e fine-tuning vocal opcional (5 a 15 min de audio limpo -> `Work/voz_modelos/`).
4. **Checkpoint 2 (Grade Visual):** aprovar grade de 6 imagens de teste do LoRA (angulos, expressoes e luz).
5. Geracao de voz local no Mac M3 Max com `scripts/clonar_voz_local.py` em modo `--mode tts` (Qwen3-TTS / Chatterbox) ou `--mode sts` (Seed-VC sobre atuacao guia), normalizada em 48 kHz estereo -14 LUFS com room tone opcional.
6. **Checkpoint de Audio (Obrigatorio antes do Lip-Sync):** aprovar pronuncia PT-BR, prosodia, ritmo e timbre antes de qualquer renderizacao facial.
7. Animacao visual + transferencia facial/labial (LivePortrait + LatentSync ou MuseTalk) guiada pela trilha aprovada.
8. Pos-producao local (`scripts/finalizar_video_ia.py`) e revisao final.

### Fluxo 4: Teste Espelhado A/B
1. Fixar variaveis de controle: mesmo `Work/shotlist.json`, mesmo Frame 0 aprovado em `Work/02_frames_aprovados/`, mesma trilha de audio -14 LUFS e mesmo pos-processamento FFmpeg (film grain + bt709 + -14 LUFS).
2. Executar os motores candidatos (ex.: Wan 2.2 Fun VACE vs. Flow Omni Flash 1.2; LTX-2.5 Preview vs. Veo 3.1 Lite; Qwen3-TTS vs. Seed-VC vs. ElevenLabs).
3. Registrar notas de 1 a 5 e observacoes objetivas em `Work/benchmark_ab.md`.

---

## 4. Execucao Assincrona no Colab Pro (Sem Aba Aberta)

Toda execucao pesada de GPU no Colab Pro deve seguir este contrato:
- **Diretorio local rapido na VM:** trabalhar sempre em `/content/work` e copiar artefatos prontos de volta para o Google Drive (`2027/<Projeto>/Work/03_colab_out/` ou `Work/voz_modelos/`).
- **Disparo headless:** usar CLI/API (`google-colab-cli` / worker `scripts/colab_worker_video.py`), sem depender de aba aberta no navegador.
- **Contrato de estado e retomada:** ler `Work/job.json` e persistir progresso por tarefa em `Work/status.json`. Tarefas com status `done` sao puladas automaticamente (`skip_done_tasks: true`).
- **Resiliencia:** limite maximo de `3` tentativas por tarefa (`max_retries_per_task: 3`) com timeout configuravel.
- **Encerramento seguro de GPU:** executar `runtime.unassign()` obrigatoriamente dentro do bloco `finally` quando `auto_unassign_on_exit: true` para nao desperdicer unidades de computacao.
- **Segredos:** ler tokens (`HF_TOKEN`, chaves de API) apenas via Colab Secrets (`google.colab.userdata`) ou variaveis de ambiente seguras; nunca gravar chaves em `job.json` ou notebooks.
- **Uso de `agy` remoto:** permitido apenas em setups exploratorios dentro da VM; nunca ativar (`use_remote_agy: false`) para executar `workflow_api.json` ja validado.

---

## 5. Scripts Utilitarios no Hub (`IA_automa-o/scripts/`)

- `scripts/preparar_video_ia.py`: fatia video em takes de 5 a 8s, extrai Frame 0, normaliza audio -14 LUFS e gera resumo JSON para `shotlist.json`.
- `scripts/blender_previs_headless.py`: gera previsao greybox 3D, Depth/Mist pass e folha de contato em modo headless (`blender -b`).
- `scripts/clonar_voz_local.py`: clonagem de voz PT-BR local no M3 Max (`tts` ou `sts`), validacao de licenca e normalizacao -14 LUFS + room tone.
- `scripts/colab_worker_video.py`: worker headless para Colab Pro com `job.json`, `status.json`, retries, validacao `ffprobe` e `runtime.unassign()`.
- `scripts/finalizar_video_ia.py`: film grain, LUT opcional, padronizacao 24fps/yuv420p/bt709, mux -14 LUFS, relatorio `ffprobe`/`ebur128` e exportacao `.edl` opcional para Premiere Pro.
- `scripts/narrar_elevenlabs.py`: alternativa comercial rapida via API ElevenLabs.
