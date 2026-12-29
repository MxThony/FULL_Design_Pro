# Curvo Functional Signature (`curvo-functional-signature`)

Pacote oficial obrigatório da **Assinatura de Funcionalidade da Marca** e do **Gate de QA Automático** para 100% dos Brandbooks, Guides Visuais, Manuais, Propostas e Sites da **Curvo Branding** e **Lab.Gens** (2027).

## Arquivos do Pacote

1. `curvo-curtain.css` + `curvo-curtain.js`
   - Rolagem cortina-sobre-cortina (`.slide.is-past`, `.is-active`, `.is-future`).
   - Símbolo F9 3D Orbital Fibonacci real em `<canvas>` (`window.F9` / `window.CurvoF9`).
   - Split de títulos palavra por palavra (`wrapTextNodes`) + entrada escalonada (`[data-anim]`).
   - Topbar flutuante em pílula com símbolo nítido (`20–22px`), barra de progresso verde (`.topbar-progress`) e contador `01 / XX`.
   - **Dynamic Pagination Dots (`window.CurvoDynamicRail` / `.rail-nav`):** pílula compacta com janela deslizante de 7 a 9 bolinhas visíveis, deslocamento suave via `translateY` e encolhimento progressivo nas pontas (`scale(0.65)` na penúltima, `scale(0.42)` na última da borda).
   - Cards compactos de Iconografia em 3 faixas (`.ico-card-compact`: `[01. + ícone 20px + título 12.5px]`).
   - Trava anti-overflow horizontal em tabelas (`minmax(0, 1fr)`, `min-width: 0`) e blindagem anti-clipping abaixo da topbar (`1440×900`, `1366×650`, `1280×620`, mobile `<= 860px` e `@media print` 16:9).

2. `curvo-mockups-showcase.css` + `curvo-mockups-showcase.js`
   - Carrossel em camadas no HTML (`data-pos="0"`, `±1` e `±2` desfocados clicáveis, swipe horizontal e lightbox `×`/`‹`/`›`/`Esc`).
   - Desmonta automaticamente em **Grade Estática 3×2 Grande e Nítida** no `@media print`/PDF.

3. `curvo-qa-audit.mjs`
   - Auditor DOM automático via Chrome Headless (`1440×900` e `1366×650`) em 100% das páginas/lâminas, validando `horizontalOverflow === 0`, `topbarOverlap === 0`, `verticalClip === 0`, `brokenImages === 0`, `brokenLogos === 0`, `backstageCopy === 0`, `emDashes === 0` e `missingAccents === 0`, além de captura de screenshots (`--screenshots`) e exportação de PDF (`--export-pdf`).
