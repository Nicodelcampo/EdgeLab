# Flujo de rebalanceo 60/40 por bandas (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar rebalanceo_60_40_20261221`; tabla en `TABLA.md`.

- **Qué se miró:** 28 variantes (índices, bonos, compras, ventas y dos controles de reversión simple).
- **La idea no paga:** en índices +0,006 R neto; en bonos −0,109 R. La señal completa separa días buenos de malos (placebo 0,005), pero no cubre el costo.
- **Vender no sirve:** −0,046 R. Sólo pagan las compras (+0,161 R), y eso lo explica la caída de la víspera: sin ella dan −0,028 R (`rebalanceo_compras_20261221`).
- **Qué sigue:** nada con el flujo. El control quedó como pista en `caida_fuerte_20261221`.
