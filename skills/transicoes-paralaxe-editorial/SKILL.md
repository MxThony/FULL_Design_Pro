---
name: transicoes-paralaxe-editorial
description: >-
  Ativada ESTRITAMENTE SOB DEMANDA: aplica transições suaves entre páginas/seções (empilhamento
  em cortina sticky, reveals mascarados e traços SVG), paralaxe em camadas (fundo, formas
  gráficas, imagens/chips e tipografia em velocidades distintas), smooth scroll nativo com
  topbar adaptativa e motor leve 60 fps 100% offline para arquivos standalone.html ou sites
  completos. Inclui acessibilidade (prefers-reduced-motion) e trava obrigatória de impressão
  (@media print) para alta.pdf e low.pdf. Use SOMENTE quando o usuário pedir transições suaves,
  paralaxe ou motion cinematográfico em apresentações HTML ou sites.
author: Anthony Cândido Studio
---

# Transições Suaves e Paralaxe Editorial

Padrão técnico genérico e reutilizável para construir **transições editoriais suaves entre seções/slides**, **paralaxe em camadas** e **coreografia de entrada a 60 fps** — funcionando tanto em **arquivos `standalone.html` 100% offline** (zero CDN) quanto em **sites completos**.

> **Nota sobre paralaxe e arquitetura de cena:** na referência base, a transição principal usa empilhamento em cortina (`position: sticky`), reveals mascarados e drift contínuo em 3 camadas vetoriais (`back`/`mid`/`front`), mantendo os gatilhos de entrada limpos. Quando o usuário solicitar paralaxe ligada ao scroll ou ao ponteiro, esta skill combina o mesmo empilhamento editorial com deslocamento proporcional `[data-parallax]` em camadas leves (apenas `transform`), respeitando a estabilidade tipográfica e o desempenho de 60 fps.

---

## 1. Regra de Ativação (Sob Demanda)

- **ATIVAR SOMENTE quando o usuário pedir explicitamente:**
  - Transições suaves entre páginas, slides ou seções (cortina, fade, clip, deslocamento editorial).
  - Efeito de paralaxe em camadas (fundo, formas gráficas, imagens/chips ou tipografia em velocidades distintas).
  - Motion cinematográfico, scrollytelling ou micro-coreografia em apresentações HTML ou sites.
- **NÃO ativar automaticamente em:**
  - Apresentações estáticas, brandbooks ou guides visuais quando o usuário não pedir animação/paralaxe.
  - Tarefas focadas apenas em conteúdo, copy, tipografia estática ou layout/PDF.
  - Ajustes pontuais de peças gráficas (Photoshop, Illustrator, etc.).

---

## 2. Arquitetura de Transição Suave entre Páginas/Seções

### 2.1 Empilhamento em Cortina (Curtain Stack)
Cada seção (`.scene`) e a abertura (`.hero`) ocupam a viewport com `position: sticky; top: 0; height: 100svh;`, bordas superiores arredondadas (`border-radius: 38px 38px 0 0`), `overflow: hidden` e `isolation: isolate`. A próxima dobra desliza por cima da anterior com `z-index` progressivo e sombra superior suave (`box-shadow: 0 -34px 90px rgba(0, 0, 0, 0.16)` em fundos claros; `0.42` em fundos escuros).

### 2.2 Ritmo e Tempo de Permanência (Dwell Time)
- **Respiro padrão entre cenas:** `margin-bottom: clamp(12vh, 16vh, 170px)` — cria um intervalo de leitura antes da próxima dobra cobrir a atual.
- **Cena com coreografia longa (gráficos, linha do tempo, diagramas):** `margin-bottom: clamp(28vh, 38vh, 360px)`.
- **Última cena:** `margin-bottom: 0`.

### 2.3 Curva de Easing e Tabela de Durações

Curva mestra editorial (desaceleração firme e pouso sedoso, sem rebote artificial):

```css
--ease-editorial: cubic-bezier(0.22, 1, 0.36, 1);
```

| Elemento | Estado inicial | Estado final | Duração | Atraso / Stagger | Gatilho / Observação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Títulos mascarados (`.word-inner`)** | `translateY(105%)`, `opacity: 0` | `translateY(0)`, `opacity: 1` | `0.85s` | delay `0.35s` · stagger `0.05s` | ~`top 65%` (máscara por palavra preservando `<br>` e descendentes) |
| **Leads, cards, pills e CTAs** | `translateY(28px)`, `opacity: 0` | `translateY(0)`, `opacity: 1` | `0.85s` | delay `0.40s` · stagger `0.08s–0.12s` | ~`top 55%` |
| **Traços vetoriais SVG (draw-on)** | `stroke-dashoffset: L` | `stroke-dashoffset: 0` | `1.1s–1.8s` | stagger `0.02s–0.14s` | Comprimento real via `getTotalLength()` |
| **Módulos e nós geométricos** | `scale(0.3–0.55)`, `opacity: 0` | `scale(1)`, `opacity: 1` | `0.55s–0.85s` | stagger `0.10s–0.35s` | Leve overshoot opcional (`cubic-bezier(0.34, 1.56, 0.64, 1)`) |
| **Topbar adaptativa (`.is-dark`)** | tema claro | tema escuro (e vice-versa) | `0.45s` | `0s` | `var(--ease-editorial)` em `background`, `border-color`, `box-shadow`, `color` |

### 2.4 Máscara de Tipografia Preservando Descendentes
Para que letras com descendentes (`g`, `p`, `j`, `q`, `y`, vírgulas) não sejam cortadas pela máscara durante o deslize vertical:

```css
.line-mask {
  display: block;
  overflow: hidden;
  padding-bottom: 0.08em;
  margin-bottom: -0.08em;
}
.word {
  display: inline-block;
  overflow: hidden;
  vertical-align: top;
  padding-bottom: 0.16em;
  margin-bottom: -0.16em;
}
```

### 2.5 Anti-FOUC e Isolamento de Hover
- **Anti-FOUC:** injetar um script mínimo no `<head>` que adiciona `html.has-motion` somente quando `prefers-reduced-motion` não estiver ativo, com timeout fail-safe (ex.: `4000ms`) para remover `.has-motion` caso o JS falhe ou seja bloqueado.
- **Hover sem conflito com `transform` JS:** usar propriedades individuais CSS (`translate`, `scale`) em `:hover`/`:active` em botões e cartões animados via JS, evitando disputa com `transform` inline. Em motores como GSAP, limpar `translate`, `rotate` e `scale` inline no `onComplete`.

---

## 3. Paralaxe em Camadas (4 Planos)

Organize o movimento de profundidade em quatro planos com velocidades proporcionais à distância percebida. O fator `data-parallax` multiplica o deslocamento vertical relativo da cena em relação ao centro da viewport (`deltaY = progress * factor * maxPx`).

| Plano | Atributo sugerido | Velocidade relativa (`data-parallax`) | Drift / Flutuação complementar | Regra de legibilidade |
| :--- | :--- | :--- | :--- | :--- |
| **Fundo / atmosfera** | `data-parallax="-0.14"` | Oposto lento (`-0.12` a `-0.16`) | CSS `19s` (`translate3d(-18px, 10px, 0) rotate(-1.1deg)`) | Sem bordas bruscas; expandir container em `-4% -2%` para evitar frestas |
| **Formas gráficas / SVGs** | `data-parallax="-0.06"` a `+0.08` | Moderado (varia por subcamada) | 3 subcamadas assíncronas (`19s`, `16s`, `13s` — períodos não-múltiplos) | Apenas `transform` e `opacity`; evitar `filter` animado |
| **Imagens / mockups / chips flutuantes** | `data-parallax="0.06"` a `0.10` | Primeiro plano sutil | Flutuação curta em eixo separado (`yPercent` ou wrapper dedicado, `3.2s–3.8s`) | Wrapper externo recebe paralaxe; elemento interno recebe reveal/flutuação |
| **Tipografia principal** | `data-parallax="0"` (ou `0.02–0.03`) | Fixa ou micro-deslocamento | Nenhuma flutuação contínua | Garante leitura limpa e alinhamento editorial |

**Amortecimento suave frame-rate independent (ponteiro ou lerp de scroll):**

```js
// dt em segundos, limitado a 0.05s para evitar saltos ao voltar de outra aba
var follow = 1 - Math.exp(-dt * 6.5);
smooth.x += (target.x - smooth.x) * follow;
smooth.y += (target.y - smooth.y) * follow;
```

---

## 4. Smooth Scroll, Controle de Navegação e Responsividade

### 4.1 Smooth Scroll Nativo
- Use `html { scroll-behavior: smooth; }` (nativo do navegador, zero scroll-jacking, acessibilidade preservada).
- Sempre desative em movimento reduzido: `html { scroll-behavior: auto; }` dentro de `@media (prefers-reduced-motion: reduce)`.

### 4.2 Topbar Adaptativa e Scroll-Spy Leve
- Escute `scroll` com `{ passive: true }` e trave a execução em um único `requestAnimationFrame` por frame (`ticking` flag).
- Avalie qual `.scene` ocupa uma linha de sonda logo abaixo da barra fixa (ex.: `probe = 76px`: `rect.top <= probe && rect.bottom > probe`).
- Alterne `.is-dark` no `<header>` conforme `current.classList.contains("scene--dark")` e marque o link correspondente com `.is-active` e `aria-current="true"`.

### 4.3 Comportamento Responsivo Obrigatório
- **Tablet (`max-width: 1020px`):**
  - Converta composições rígidas de duas colunas em pilha vertical legível.
  - Transforme chips/pills flutuantes absolutos (`position: absolute`) em lista fluida no fluxo normal (`position: static; display: flex; flex-wrap: wrap; gap: 8px;`).
- **Mobile (`max-width: 860px`):**
  - **Desative `position: sticky` e `height: 100vh` fixo nas cenas** (evita cortes de conteúdo em telas curtas):
    - `position: relative; height: auto; min-height: 100svh; margin-bottom: 0; border-radius: 30px 30px 0 0;`
    - Mantenha sobreposição sutil com `.scene + .scene { margin-top: -22px; }`.
  - Oculte subcamadas gráficas decorativas secundárias (ex.: camada frontal do hero) para preservar nitidez e bateria.
  - Colapse timelines horizontais/SVG largos em lista vertical em 1 coluna.
- **Dispositivos de toque (`(pointer: coarse)`):**
  - Desligue paralaxe de ponteiro e reduza ou desative paralaxe de scroll para evitar engasgos e consumo excessivo de energia.

---

## 5. Receitas Técnicas Prontas (Offline-First 60 fps)

### Receita 1 — Script Anti-FOUC para `<head>` (Zero CDN)

```html
<script>
  (function () {
    var mq = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
    if (!mq || !mq.matches) {
      document.documentElement.classList.add("has-motion");
      window.setTimeout(function () {
        if (!document.documentElement.hasAttribute("data-motion-ready")) {
          document.documentElement.classList.remove("has-motion");
        }
      }, 2500);
    }
  })();
</script>
```

### Receita 2 — CSS Completo (Tokens, Cortina Sticky, Drift, Responsivo, Acessibilidade e Print)

```css
/* Tokens genéricos — adapte às cores e fontes do projeto */
:root {
  --bg: #F6F6F4;
  --surface: #FFFFFF;
  --ink: #0D0D0D;
  --muted: #5C5C57;
  --accent: #1E3A2F;
  --accent-soft: #8FB8A5;
  --ease-editorial: cubic-bezier(0.22, 1, 0.36, 1);
}

html {
  scroll-behavior: smooth;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  overflow-x: clip;
}

/* Barra superior adaptativa */
.site-header {
  position: fixed;
  inset: 14px 0 auto 0;
  z-index: 120;
  display: flex;
  justify-content: center;
  padding: 0 12px;
  pointer-events: none;
}

.topbar {
  pointer-events: auto;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 999px;
  color: var(--ink);
  background: rgba(255, 255, 255, 0.58);
  border: 1px solid rgba(255, 255, 255, 0.8);
  -webkit-backdrop-filter: blur(20px) saturate(170%);
  backdrop-filter: blur(20px) saturate(170%);
  transition: background 0.45s var(--ease-editorial),
              border-color 0.45s var(--ease-editorial),
              color 0.45s var(--ease-editorial),
              box-shadow 0.45s var(--ease-editorial);
}

.site-header.is-dark .topbar {
  color: #FFFFFF;
  background: rgba(20, 22, 20, 0.56);
  border-color: rgba(255, 255, 255, 0.14);
}

/* Palco em cortina sticky */
.hero,
.scene {
  position: sticky;
  top: 0;
  height: 100vh;
  height: 100svh;
  overflow: hidden;
  isolation: isolate;
}

.hero {
  z-index: 1;
  background: var(--bg);
}

.scenes {
  position: relative;
  z-index: 2;
}

.scene {
  margin-bottom: clamp(12vh, 16vh, 170px);
  border-radius: 38px 38px 0 0;
  background: var(--bg);
  color: var(--ink);
  box-shadow: 0 -34px 90px rgba(0, 0, 0, 0.16);
}

.scene--dark {
  background: var(--ink);
  color: #FFFFFF;
  box-shadow: 0 -34px 90px rgba(0, 0, 0, 0.42);
}

.scene--dwell {
  margin-bottom: clamp(28vh, 38vh, 360px);
}

.scene:last-child {
  margin-bottom: 0;
}

/* Máscaras tipográficas */
.line-mask {
  display: block;
  overflow: hidden;
  padding-bottom: 0.08em;
  margin-bottom: -0.08em;
}

.word {
  display: inline-block;
  overflow: hidden;
  vertical-align: top;
  padding-bottom: 0.16em;
  margin-bottom: -0.16em;
}

.word-inner {
  display: inline-block;
}

/* Estados de reveal (ativos somente com html.has-motion) */
.has-motion [data-reveal] {
  opacity: 0;
  transform: translate3d(0, 28px, 0);
  transition: opacity 0.85s var(--ease-editorial),
              transform 0.85s var(--ease-editorial);
}

.has-motion [data-reveal].is-visible {
  opacity: 1;
  transform: translate3d(0, 0, 0);
}

.has-motion .scene-title .word-inner {
  opacity: 0;
  transform: translate3d(0, 105%, 0);
  transition: opacity 0.85s var(--ease-editorial),
              transform 0.85s var(--ease-editorial);
  transition-delay: var(--word-delay, 0s);
}

.has-motion .scene-title.is-visible .word-inner {
  opacity: 1;
  transform: translate3d(0, 0, 0);
}

/* Paralaxe GPU-only */
[data-parallax] {
  transform: translate3d(0, var(--py, 0px), 0);
}

/* Camadas de drift assíncrono (períodos primos/não-múltiplos) */
.parallax-bg {
  position: absolute;
  inset: -4% -2%;
  pointer-events: none;
}

.drift-layer {
  transform-box: fill-box;
  transform-origin: center;
}

.drift-layer--back {
  animation: driftBack 19s ease-in-out infinite alternate;
}

.drift-layer--mid {
  animation: driftMid 16s ease-in-out infinite alternate;
}

.drift-layer--front {
  animation: driftFront 13s ease-in-out infinite alternate;
}

@keyframes driftBack {
  from { transform: translate3d(0, 0, 0) rotate(0deg); }
  to   { transform: translate3d(-18px, 10px, 0) rotate(-1.1deg); }
}

@keyframes driftMid {
  from { transform: translate3d(0, 0, 0) scale(1); }
  to   { transform: translate3d(22px, -12px, 0) scale(1.018); }
}

@keyframes driftFront {
  from { transform: translate3d(0, 0, 0) rotate(0deg); }
  to   { transform: translate3d(-24px, -8px, 0) rotate(0.9deg); }
}

/* Micro-hover usando propriedades individuais (não briga com transform JS) */
.btn-motion {
  transition: translate 0.35s var(--ease-editorial),
              scale 0.25s var(--ease-editorial),
              background-color 0.35s var(--ease-editorial);
}

.btn-motion:hover  { translate: 0 -2px; }
.btn-motion:active { translate: 0 0; scale: 0.985; }

/* Responsivo: tablet */
@media screen and (max-width: 1020px) {
  .floating-badges {
    position: static;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .floating-badge {
    position: static;
  }
}

/* Responsivo: mobile — libera sticky e altura fixa */
@media screen and (max-width: 860px) {
  .scene {
    position: relative;
    height: auto;
    min-height: 100svh;
    margin-bottom: 0;
    border-radius: 30px 30px 0 0;
    box-shadow: 0 -20px 60px rgba(0, 0, 0, 0.18);
  }

  .scene + .scene {
    margin-top: -22px;
  }

  .drift-layer--front {
    display: none;
  }
}

/* Acessibilidade: movimento reduzido */
@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  *,
  *::before,
  *::after {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
  }

  .has-motion [data-reveal],
  .has-motion .scene-title .word-inner {
    opacity: 1 !important;
    transform: none !important;
  }

  [data-parallax] {
    transform: none !important;
  }

  .drift-layer {
    animation: none !important;
  }
}

/* ==========================================================================
   Trava obrigatória de impressão (alta.pdf / low.pdf)
   Garante cada slide/página no estado final limpo, sem cortes ou transforms
   ========================================================================== */
@media print {
  html {
    scroll-behavior: auto !important;
  }

  *,
  *::before,
  *::after {
    animation: none !important;
    transition: none !important;
    will-change: auto !important;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }

  /* Oculta elementos exclusivos de navegação/tela */
  .site-header,
  .scroll-cue,
  .skip-link,
  [data-print-hide] {
    display: none !important;
  }

  /* Desativa empilhamento sticky e trava 1 slide/cena por página */
  .hero,
  .scene {
    position: static !important;
    height: auto !important;
    min-height: 0 !important;
    margin: 0 !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    overflow: visible !important;
    break-inside: avoid !important;
    page-break-inside: avoid !important;
    break-after: page !important;
    page-break-after: always !important;
  }

  .scene:last-child {
    break-after: auto !important;
    page-break-after: auto !important;
  }

  /* Zera transforms de paralaxe e força estado final limpo */
  [data-parallax],
  [data-reveal],
  .drift-layer,
  .word,
  .word-inner,
  .line,
  .line-mask,
  .draw-line {
    transform: none !important;
    translate: none !important;
    scale: none !important;
    rotate: none !important;
    opacity: 1 !important;
    visibility: visible !important;
    clip-path: none !important;
  }

  /* Garante traços SVG totalmente desenhados */
  .draw-line,
  svg [stroke-dashoffset] {
    stroke-dashoffset: 0 !important;
  }

  /* Substitui backdrop-filter (instável em alguns engines de PDF) */
  .topbar,
  .glass-surface {
    -webkit-backdrop-filter: none !important;
    backdrop-filter: none !important;
  }
}
```

### Receita 3 — Motor Vanilla JS Inline 100% Offline (`standalone.html`, Zero CDN)

```html
<script>
  (function () {
    "use strict";

    var doc = document;
    var root = doc.documentElement;
    var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var coarsePointer = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    var header = doc.getElementById("site-header");
    var scenes = Array.prototype.slice.call(doc.querySelectorAll(".scene"));
    var navLinks = Array.prototype.slice.call(doc.querySelectorAll(".topnav a[data-nav]"));
    var parallaxItems = Array.prototype.slice.call(doc.querySelectorAll("[data-parallax]"));

    /* Sinaliza inicialização para o fail-safe anti-FOUC */
    root.setAttribute("data-motion-ready", "true");

    /* 1. Scroll-spy e topbar adaptativa (passive + rAF) */
    var headerTicking = false;
    function updateHeader() {
      headerTicking = false;
      if (!header || !scenes.length) return;
      var probe = 76;
      var current = null;
      for (var i = 0; i < scenes.length; i += 1) {
        var r = scenes[i].getBoundingClientRect();
        if (r.top <= probe && r.bottom > probe) current = scenes[i];
      }
      header.classList.toggle("is-dark", current ? current.classList.contains("scene--dark") : false);
      var id = current ? current.id : "";
      navLinks.forEach(function (link) {
        var active = link.getAttribute("data-nav") === id;
        link.classList.toggle("is-active", active);
        if (active) link.setAttribute("aria-current", "true");
        else link.removeAttribute("aria-current");
      });
    }
    function requestHeaderUpdate() {
      if (headerTicking) return;
      headerTicking = true;
      window.requestAnimationFrame(updateHeader);
    }
    window.addEventListener("scroll", requestHeaderUpdate, { passive: true });
    window.addEventListener("resize", requestHeaderUpdate);
    updateHeader();

    /* 2. Limpeza de emergência antes da impressão (PDF / Ctrl+P) */
    function resetForPrint() {
      parallaxItems.forEach(function (el) {
        el.style.setProperty("--py", "0px");
        el.style.transform = "none";
      });
      Array.prototype.forEach.call(doc.querySelectorAll("[data-reveal], .scene-title"), function (el) {
        el.classList.add("is-visible");
      });
      Array.prototype.forEach.call(doc.querySelectorAll(".draw-line"), function (el) {
        el.style.strokeDashoffset = "0";
      });
    }
    window.addEventListener("beforeprint", resetForPrint);

    if (reduceMotion) {
      root.classList.remove("has-motion");
      resetForPrint();
      return;
    }

    /* 3. Split de títulos por palavra preservando <br> e nós internos */
    function wrapTextNodes(node, frag, counter) {
      Array.prototype.slice.call(node.childNodes).forEach(function (child) {
        if (child.nodeType === 3) {
          (child.nodeValue || "").split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) {
              frag.appendChild(doc.createTextNode(" "));
              return;
            }
            var mask = doc.createElement("span");
            mask.className = "word";
            var inner = doc.createElement("span");
            inner.className = "word-inner";
            inner.textContent = part;
            inner.style.setProperty("--word-delay", (0.2 + counter.n * 0.05).toFixed(2) + "s");
            counter.n += 1;
            mask.appendChild(inner);
            frag.appendChild(mask);
          });
        } else if (child.nodeType === 1) {
          if (child.tagName.toLowerCase() === "br") {
            frag.appendChild(child.cloneNode(false));
          } else {
            var clone = child.cloneNode(false);
            wrapTextNodes(child, clone, counter);
            frag.appendChild(clone);
          }
        }
      });
    }

    Array.prototype.forEach.call(doc.querySelectorAll(".scene-title"), function (title) {
      if (title.getAttribute("data-split") === "true") return;
      var lines = title.querySelectorAll(".line");
      var counter = { n: 0 };
      if (lines.length) {
        Array.prototype.forEach.call(lines, function (line) {
          var f = doc.createDocumentFragment();
          wrapTextNodes(line, f, counter);
          line.textContent = "";
          line.appendChild(f);
        });
      } else {
        var f = doc.createDocumentFragment();
        wrapTextNodes(title, f, counter);
        title.textContent = "";
        title.appendChild(f);
      }
      title.setAttribute("data-split", "true");
    });

    /* 4. Draw-on SVG usando comprimento real */
    Array.prototype.forEach.call(doc.querySelectorAll(".draw-line"), function (el) {
      var len = typeof el.getTotalLength === "function" ? el.getTotalLength() : 0;
      if (!len || !isFinite(len)) return;
      el.style.strokeDasharray = String(len);
      el.style.strokeDashoffset = String(len);
      el.style.transition = "stroke-dashoffset 1.4s cubic-bezier(0.22, 1, 0.36, 1)";
    });

    /* 5. Reveals via IntersectionObserver */
    var revealTargets = Array.prototype.slice.call(
      doc.querySelectorAll("[data-reveal], .scene-title, .draw-line")
    );
    if ("IntersectionObserver" in window) {
      var revealObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var el = entry.target;
          el.classList.add("is-visible");
          if (el.classList.contains("draw-line")) {
            el.style.strokeDashoffset = "0";
          }
          revealObserver.unobserve(el);
        });
      }, { threshold: 0.15, rootMargin: "0px 0px -12% 0px" });
      revealTargets.forEach(function (el) { revealObserver.observe(el); });
    } else {
      resetForPrint();
    }

    /* 6. Paralaxe em camadas em um único loop rAF (pausa fora da viewport e aba oculta) */
    if (!parallaxItems.length || coarsePointer) return;

    var maxShift = 96; // px máximos de amplitude por fator 1.0
    var states = parallaxItems.map(function (el) {
      return {
        el: el,
        factor: parseFloat(el.getAttribute("data-parallax")) || 0,
        anchor: el.closest(".hero, .scene") || el,
        visible: true,
        current: 0
      };
    });

    if ("IntersectionObserver" in window) {
      var visObserver = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          states.forEach(function (s) {
            if (s.anchor === entry.target) s.visible = entry.isIntersecting;
          });
        });
      }, { rootMargin: "140px 0px" });

      var observed = [];
      states.forEach(function (s) {
        if (observed.indexOf(s.anchor) === -1) {
          observed.push(s.anchor);
          visObserver.observe(s.anchor);
        }
      });
    }

    var lastTime = performance.now() / 1000;
    function tick() {
      window.requestAnimationFrame(tick);
      if (doc.hidden) {
        lastTime = performance.now() / 1000 - 0.016;
        return;
      }
      var now = performance.now() / 1000;
      var dt = Math.min(now - lastTime, 0.05);
      lastTime = now;
      var vh = window.innerHeight || 1;
      var follow = 1 - Math.exp(-dt * 8);

      for (var i = 0; i < states.length; i += 1) {
        var s = states[i];
        if (!s.visible || s.factor === 0) continue;
        var rect = s.anchor.getBoundingClientRect();
        var centerOffset = (rect.top + rect.height * 0.5 - vh * 0.5) / vh;
        var clamped = Math.max(-1.2, Math.min(1.2, centerOffset));
        var target = clamped * s.factor * maxShift;
        s.current += (target - s.current) * follow;
        s.el.style.setProperty("--py", s.current.toFixed(2) + "px");
      }
    }
    window.requestAnimationFrame(tick);
  })();
</script>
```

### Receita 4 — Opcional para Sites Completos Online (GSAP + ScrollTrigger)
Quando o projeto for um site online que já adota GSAP + ScrollTrigger (em vez de `standalone.html` offline):
- Encapsule animações dentro de `gsap.matchMedia()` com `(prefers-reduced-motion: no-preference)`.
- Chame `ScrollTrigger.refresh()` tanto em `window.addEventListener("load", ...)` quanto após `document.fonts.ready.then(...)` para que as alturas medidas após o carregamento das fontes não desalinhem os gatilhos.
- Se animar botões com `y`, remova `translate`, `rotate` e `scale` inline no `onComplete` para devolver o controle ao `:hover` CSS.
- Em SVG com `draw-on`, aplique `strokeDasharray`/`strokeDashoffset` e só alterne `visibility: visible` no SVG depois que os traços estiverem travados no comprimento inicial.
- **Nunca** remova a trava `@media print` nem o listener `beforeprint`: eles continuam obrigatórios para exportação limpa em PDF.

---

## 6. Acessibilidade (`prefers-reduced-motion: reduce`)

A acessibilidade atua em **camada dupla**:
1. **CSS:** desliga `scroll-behavior: smooth`, reduz `animation-duration` e `transition-duration` para `0.001ms`, zera transforms de paralaxe e força `opacity: 1` e `transform: none` em elementos com `[data-reveal]` e `.word-inner`.
2. **JS:** detecta `matchMedia("(prefers-reduced-motion: reduce)").matches` logo no topo, remove `html.has-motion`, executa `resetForPrint()` e retorna antes de criar splits, observers ou loop `requestAnimationFrame`.

---

## 7. Checklist de 60 fps e Pré-Entrega

- [ ] **GPU-only:** animar exclusivamente `transform` / `translate3d`, `opacity` e `stroke-dashoffset` (nunca `top`, `left`, `width`, `height`, `margin` ou `filter: blur()` contínuo).
- [ ] **`will-change` cirúrgico:** aplicar apenas onde houver animação contínua real, e desligar (`will-change: auto`) em `@media print`.
- [ ] **`backdrop-filter` moderado:** usar somente em superfícies fixas/leves (topbar e chips pequenos), nunca em contêineres de página inteira.
- [ ] **Pausa fora da viewport e aba oculta:** todo loop `requestAnimationFrame` verifica `document.hidden` e `IntersectionObserver`.
- [ ] **Zero CDN em `standalone.html`:** validar abrindo via `file://` sem internet (0 requisições bloqueadas/quebradas).
- [ ] **Impressão / PDF validados:** testar exportação de `alta.pdf` e `low.pdf` confirmando `opacity: 1`, `transform: none`, traços SVG completos (`stroke-dashoffset: 0`), sem sobreposição de seções `sticky` e sem elementos de navegação da tela.
- [ ] **Responsivo validado:** desktop, tablet (`<= 1020px`) e mobile (`<= 860px`) sem cortes horizontais ou seções presas em `height: 100vh`.
