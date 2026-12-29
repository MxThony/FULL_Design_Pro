---
name: mon-3d-labgens
description: >-
  Regra permanente obrigatória: sempre que o Món aparecer em qualquer site, seção #labgens ou página
  da Curvo Branding / Lab.Gens, é OBRIGATÓRIO portar o componente 3D tridimensional real e animado
  (Three.js / WebGL) do site oficial da Lab.Gens. Proibido usar PNG/WebP 2D estático, recortado ou hover 2D.
author: Anthony Cândido Studio
---

# Regra Permanente: Món 3D Real Obrigatório (Curvo Branding & Lab.Gens)

## 1. Regra Inviolável

SEMPRE que o **Món** aparecer em qualquer site, landing page, seção `#labgens` ou página institucional da **Curvo Branding** ou da **Lab.Gens**:

- É **OBRIGATÓRIO** portar e renderizar o **componente 3D tridimensional real e animado** do site oficial da Lab.Gens (`labgens.pages.dev`, motor `initMon()` em Three.js / WebGL).
- **Tudo precisa estar vivo e em movimento real:**
  - Corpo 3D em cerâmica mineral (`#FAFAF8`) com geometria `ExtrudeGeometry` squircle chanfrada (`MeshPhysicalMaterial` com `clearcoat` e `sheen`);
  - Anel orbital toroidal translúcido (`TorusGeometry` dupla: vidro + frost) girando continuamente em órbita 3D diagonal ao redor do corpo;
  - Flutuação vertical orgânica contínua (`Math.sin(now * 1.25)`);
  - Olhos verdes (`#1E3A2F`) **sem boca** que acompanham suavemente o cursor (`pointermove`), piscam periodicamente em intervalo natural e reagem ao clique (pulo + squash/stretch + impulso no anel orbital);
  - Sombra de piso suave em plano 3D sem bordas duras nem recorte artificial.

## 2. Proibições Absolutas

- É **ESTRITAMENTE PROIBIDO** usar PNG, WebP, JPG ou SVG 2D estático como peça principal do Món (SVG só existe como fallback oculto caso WebGL não esteja disponível no dispositivo).
- É **ESTRITAMENTE PROIBIDO** simular 3D com `rotateX`/`rotateY` CSS sobre imagem 2D (hover 2D antigo), aplicar `drop-shadow` tosco ou deixar qualquer borda recortada.
- Nunca adicionar boca ao Món. O rosto do Món possui **exclusivamente** os dois olhos verticais arredondados em verde floresta (`#1E3A2F`).

## 3. Fonte Oficial do Motor 3D

- **Repositório / código-fonte oficial:** `site_labgens` (`labgens.pages.dev` — função `initMon()` em `app.js`, usando `three@0.164.1/build/three.module.js`, ou bundle local equivalente quando offline).
- **Performance e acessibilidade obrigatórias:**
  - Pausar `requestAnimationFrame` quando fora da viewport (`IntersectionObserver`) ou com aba oculta (`document.hidden`).
  - Respeitar `prefers-reduced-motion: reduce` renderizando um frame estático limpo (`renderStill()`).
  - Fallback gracioso em `webglcontextlost`.

## 4. Validação Obrigatória Pré-Entrega (Playwright)

Antes de considerar qualquer página com o Món pronta:
1. Confirmar presença do `<canvas>` WebGL ativo sem classe de fallback (`!stage.classList.contains('is-fallback')`).
2. Confirmar ausência de qualquer `<img>` estática de Món no DOM.
3. Capturar **2 screenshots do palco do Món com 1 segundo de diferença** e provar diferença real de pixels entre os frames (movimento contínuo real do anel orbital e da flutuação).
