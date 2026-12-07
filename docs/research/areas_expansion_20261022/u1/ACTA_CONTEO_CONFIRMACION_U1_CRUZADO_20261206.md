# Acta — conteo SIN P&L de señales de U1-CRUZADO posteriores al 2026-10-22 (2026-12-06)

Estado: VIGENTE. Pedido de Nico: «correlo en el holdout ahora que se le agregaron días». Registrada antes de contar.
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Familia AREAS-EXP-1, etapa EF5 (confirmación).

- **Qué se hace:** sólo se CUENTAN las señales U1 en el CFD (`u1_cruzado.senales`, regla congelada de
  `ACTA_HOLDOUT_EXPLORATORIO_U1_CRUZADO.md`) en sesiones ≥ 2026-10-23. No se carga NQ, no se calcula P&L, no se mira dirección de resultado.
  Las zonas se arman desde la sesión 2026-10-01 (calentamiento); sólo se cuentan las señales con sesión ≥ 20261023.
- **Por qué no P&L:** el acta exploratoria y `REVISION_ERRORES_Y_PLAN_U1_CRUZADO.md` fijan la confirmación a N fijo (≈ 95) con una
  sola mirada. Mirar el P&L con n chico gastaría la única mirada sin potencia.
- **N de confirmación fijado acá: 95 operaciones ejecutadas en NQ** (E1A/T3/S3, tope 3×). Cuando el conteo llegue a 95 señales
  operables, se abre una sola vez, con prueba unilateral a la media neta > 0 (fricción 1,5455) y nivel LORD++ vigente de la familia.
- **Datos:** USATECH `E:\dukascopy_HOLDOUT_SELLADO\USATECHIDXUSD\ticks\*.bin` vía `fuentes_ticks.bloques_spot_sellado`.
- **Contexto que no cambia:** el OOS USATECH 2023-01 → 2025-07 dio media −4,55 pts/op (p 0,76) con esta regla. El candidato está debilitado.
