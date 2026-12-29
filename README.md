![FULL_Design_Pro — Estúdio de Design, Branding, Adobe MCP, Motion e Vídeo IA](./share/social-preview-full-design-pro.png)

# FULL_Design_Pro

**Estúdio completo de Design, Branding, Adobe MCP, Motion e Vídeo IA para agentes de terminal.**

Projetado para operar de forma unificada no **Antigravity CLI (`agy`)**, **Claude Code**, **Codex CLI** e **Aider Local (Ollama)**, reunindo regras editoriais de acabamento, automação Adobe via MCP/JSX, pipelines de vídeo e auditoria automática pré-entrega em um único repositório aberto.

`Branding` · `Adobe MCP` · `Motion & Vídeo` · `QA Automático`

---

## Visão Geral do Ecossistema

| Camada | Quantidade | O que inclui |
| :--- | :---: | :--- |
| **Skills sob demanda** | **80** | Índice enxuto em [`skills/INDEX.md`](./skills/INDEX.md) cobrindo branding, design anti-slop, microtipografia PT-BR, HTML standalone, Photoshop/Illustrator/Premiere/After Effects MCP, Blender 3D, GSAP, Remotion, Kling AI e edição de vídeo |
| **Agentes especializados** | **14** | Catálogo em [`agents/README.md`](./agents/README.md): arquitetura, prompts prontos para terminal, brand designer, estrategista de marca, naming, direção de arte/vídeo, clone boutique, acabamento fino, revisão editorial e auditoria Pre-Mortem |
| **Scripts de produção e QA** | **19** | Exportação tripla HTML/PDF, auditoria automática de brandbooks/assets/mobile (Playwright WebKit/Chromium), pipeline Blender/Colab/Kling, clonagem de voz local, compressão de mídia e roteador LLM |
| **Regras sincronizadas** | **2** | [`AGENTS.md`](./AGENTS.md) e [`GEMINI.md`](./GEMINI.md) espelhados para manter o mesmo padrão em qualquer agente de terminal |

---

## Os 4 Pilares

### 1. Branding & Identidade Editorial
- Leitura fiel de apresentações para geração de `brand.json`, **Brandbook completo** e **Guide Visual técnico**.
- Empacotamento **100% offline** em HTML standalone compatível com Safari (macOS/iOS) e exportação tripla (`*-standalone.html`, `*-alta.pdf` e `*-low.pdf`) com links clicáveis preservados via [`scripts/exportar_branding.py`](./scripts/exportar_branding.py).
- Motor editorial de apresentações e carrossel 3D em `templates/curvo-functional-signature/` com blindagem `@media print`, microtipografia PT-BR e downloads universais.

### 2. Adobe MCP & Produção Publicitária
- Automação de **Adobe Photoshop 2027**, **Adobe Illustrator**, **Adobe Premiere Pro** e **Adobe After Effects** via MCP e fallback ExtendScript (`.jsx`).
- Fluxo de produção social com trava de KV-mãe, lotes de pranchetas organizados, pastas coloridas padronizadas, importação incorporada e vetorização local em Apple Silicon (`unlimited-svg-mlx`).

### 3. Motion, 3D & Vídeo IA
- Direção de motion com **GSAP**, **Remotion**, **After Effects** e **Blender headless (`bpy`)**.
- Pipeline híbrido de vídeo IA, clone fotorrealista (`kling-clone-boutique`), legendas dinâmicas com reflow (`scripts/gerar_legenda_reflow_geist.py`), tratamento 1080p 35mm (`scripts/tratar_lote_kling_1080p.py`), clonagem de voz local (`scripts/clonar_voz_local.py`) e worker assíncrono para Google Colab (`scripts/colab_worker_video.py`).

### 4. QA Automático & Governança
- Auditoria técnica e visual antes de declarar qualquer entrega pronta via [`agents/auditor-premortem.md`](./agents/auditor-premortem.md).
- Varredura automatizada de links, contraste WCAG 2.1, DPI, `viewBox`, overflow horizontal, sobreposição de topbar e capturas em múltiplos viewports mobile/desktop (`scripts/auditar_brandbook.py`, `scripts/auditar_assets_tecnicos.py`, `scripts/capturar_qa_mobile.py`).

---

## Estrutura do Repositório

```text
FULL_Design_Pro/
├── README.md                  # Vitrine oficial e guia de instalação
├── AGENTS.md                  # Regras permanentes para agentes (espelha GEMINI.md)
├── GEMINI.md                  # Regras permanentes do workspace (espelha AGENTS.md)
├── CONTEXT.md                 # Convenções de workspace, fluxo de projetos e infraestrutura
├── skills/
│   ├── INDEX.md               # Índice de 80 skills com carregamento sob demanda
│   └── <nome-da-skill>/       # Skills modulares (SKILL.md + scripts/referências)
├── agents/
│   ├── README.md              # Catálogo completo dos 14 agentes especializados
│   ├── arquiteto-prompts.md   # Gerador de prompts prontos para agy, Aider, Claude e Codex
│   └── ...                    # Brand designer, diretor de arte/vídeo, auditor pre-mortem, etc.
├── scripts/                   # 19 scripts Python/Bash de exportação, vídeo IA, áudio e QA
├── templates/                 # Motores HTML editoriais, Coverflow 3D e auditor DOM
├── repertorio/                # Referências leves, direção de vídeo e memória de acabamento
└── share/                     # Assets compartilháveis e Social Preview
```

---

## Instalação Rápida (macOS / Linux)

Clone o repositório em `<SEU_CAMINHO>/FULL_Design_Pro` e prepare o ambiente Python e as ferramentas de exportação:

```bash
git clone https://github.com/MxThony/FULL_Design_Pro.git
cd FULL_Design_Pro

# Ferramentas de sistema para PDF Low e empacotamento standalone (macOS)
brew install ghostscript monolith

# Ambiente virtual Python e dependências
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 -m playwright install chromium

# Variáveis de ambiente locais (nunca commite o arquivo .env)
cp .env.example .env
```

---

## Conectando as Skills aos Agentes de Terminal

Substitua `<SEU_CAMINHO>/FULL_Design_Pro` pelo caminho real do clone na sua máquina.

### Antigravity CLI (`agy`)

```bash
mkdir -p ~/.gemini ~/.gemini/config
ln -sfn "<SEU_CAMINHO>/FULL_Design_Pro/skills" ~/.gemini/skills
ln -sfn "<SEU_CAMINHO>/FULL_Design_Pro/skills" ~/.gemini/config/skills

agy plugin install https://github.com/obra/superpowers
```

### Claude Code

```bash
mkdir -p ~/.claude
ln -sfn "<SEU_CAMINHO>/FULL_Design_Pro/skills" ~/.claude/skills
```

### Codex CLI

```bash
mkdir -p ~/.codex
ln -sfn "<SEU_CAMINHO>/FULL_Design_Pro/skills" ~/.codex/skills
```

### Aider Local (Ollama)

Adicione o atalho abaixo ao seu `~/.zshrc` ou `~/.bashrc` para abrir o Aider local em qualquer projeto com `GEMINI.md` + `skills/INDEX.md` já anexados e skills opcionais sob demanda:

```bash
export FULL_DESIGN_PRO_DIR="<SEU_CAMINHO>/FULL_Design_Pro"
aider-local() { "$FULL_DESIGN_PRO_DIR/scripts/aider_local.sh" "$@"; }
```

Exemplo de uso na pasta de um projeto:

```bash
aider-local anti-ai-design
```

---

## Fluxo Recomendado com o Arquiteto de Prompts

1. Use [`agents/arquiteto-prompts.md`](./agents/arquiteto-prompts.md) (ou a versão portátil [`agents/arquiteto-prompts-universal.md`](./agents/arquiteto-prompts-universal.md)) como instrução de sistema em um Gem, Claude Project ou GPT.
2. Descreva a entrega desejada (ex.: criar um Brandbook, montar um lote de social no Photoshop, produzir um vídeo com Remotion/Kling ou auditar um site).
3. Ele roteia o executor ideal (`Aider Local`, `agy`, `OpenCode/Grok` ou `Colab Pro`) e gera um prompt pronto para colar no terminal.

> **Regra de economia de contexto:** todo agente deve ler primeiro apenas [`skills/INDEX.md`](./skills/INDEX.md) e carregar um `SKILL.md` completo somente quando o pedido ativar o gatilho daquela skill.

---

## Regras de Higiene e Privacidade

- Nunca salve entregáveis de clientes dentro de `FULL_Design_Pro/`; mantenha projetos reais em pastas separadas (`<SEU_CAMINHO>/2027/<Nome_do_Projeto>/`).
- Nunca commite `.env`, chaves de API, tokens ou mídias pesadas (`.mp4`, `.mov`, `.mkv`, `.wav`, `.mp3`).
- Antes de publicar qualquer entrega HTML/PDF, execute os scripts de auditoria em `scripts/` para validar links, contraste, tipografia e responsividade.
