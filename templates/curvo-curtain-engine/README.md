# Curvo Curtain Engine (`templates/curvo-curtain-engine/`)

Assinatura interativa oficial da **Curvo, Branding** e **Lab.Gens** (Edição 2027).

## Regra Obrigatória
Todo HTML novo (Brandbook, Guide Visual, Proposta Comercial, Site Editorial ou capas divisórias de Manual) **DEVE** injetar diretamente:
- `curvo-curtain.css` + `curvo-curtain.js` (topbar flutuante em pílula + transição cortina uma lâmina por cima da outra com `scale(0.945)` e véu sutil na lâmina anterior + `.rail-nav` à direita + blindagem anti-corte em `max-height: 780px/660px` + mobile `<= 860px` + `@media print` 16:9).
- `curvo-mockups-showcase.css` + `curvo-mockups-showcase.js` (vitrine 3×2 de mockups com lightbox ao clique no HTML e grade 3×2 limpa no `@media print`).

**Proibido:** reescrever motor de rolagem ou barra de navegação do zero, ou usar transição que empurra uma dobra com a outra.
