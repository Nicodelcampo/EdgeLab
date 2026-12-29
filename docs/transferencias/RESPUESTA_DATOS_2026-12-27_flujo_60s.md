# Respuesta de datos: dataset `edgelab-flujo-60s-20261226` v2 completo (14 activos, 2026-12-27)

Estado: RESPUESTA COMPLETA (complementa `tools/kaggle_flujo_60s_20261226/run.py`).
Rama: `transferencias/datos-vix-flujo60s-20261227` (base `claude/vibrant-clarke-s9z6e2`).

## 1. Dataset privado publicado en Kaggle
- **Ref:** `nicolasbuttaro/edgelab-flujo-60s-20261226` **v2** (**privado**, estado `ready`).
- **Corte estricto:** `< 2026-09-30 17:00 America/Chicago` (`< 2026-10-01`, cero datos de holdout).
- **14 activos completos** agregados desde `nicolasbuttaro/edgelab-liquid-ticks-20261014` con exactamente el mismo esquema (`aggregate_frame` / `combine_partials`, filtro `outside_regular`, mapeo `aggressor int8(1,-1,0) -> (buy,sell,unknown)` y verificación de conservación `trades`/`volume`/`buy+sell+unknown`):
  - **v1 (8 originales de Kaggle):** `6B`, `6E`, `6J`, `GC`, `MBT`, `RTY`, `YM`, `ZB`
  - **v2 (6 pesados agregados en Colab CPU High-RAM):** `NQ` (`397,297` filas), `ES` (`405,400` filas), `MYM` (`285,257` filas), `MGC` (`293,640` filas), `MES` (`393,313` filas), `MNQ` (`373,071` filas, `449M` ticks procesados).
- **Metadatos incluidos:** `MANIFIESTO.json` (actualizado con los 14 activos, hashes sha256 y conteos), `AUDIT_6J_M1.json`, `INVENTARIO_LIQUID_TICKS.json`.

## 2. Sondeo exploratorio rápido en DESC (`< 2026-10-01`, `104–135` sesiones, no confirmado)
Continuación siguiendo `signed_volume / volume` en 10 futuros (`2025-07..2026-09`, solo `a5_bloque == "DESC"`):
- **Apertura `09:30–09:45 → 15:55 NY`:** `6B` `+0.725` (`t=2.38`, `n=122`), `NQ` `+0.305` (`t=1.77`, `n=123`), `RTY` `-0.305` (`t=-1.81`, `n=104`), `YM` top-30% `-0.834` (`t=-2.72`).
- **MOC `15:00–15:30 → 15:59 NY`:** `ZB` `+0.156` (`t=2.92`, `n=107`), `ES` `+0.118` (`t=1.74`, `n=131`), `6B` top-30% `-0.335` (`t=-2.80`).
- Nota: son 20 pruebas exploratorias con `n ≈ 104–135`; no constituyen hallazgos confirmados.
