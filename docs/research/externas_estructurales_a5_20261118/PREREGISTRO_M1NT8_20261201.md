# Pre-registro — EXTERNAS-ESTRUCTURALES en los 8 Nuevos Futuros M1NT8 (`CL, NG, SI, HG, 6E, 6B, ZB, ZN`, 2026-12-01)

Estado: PRE-REGISTRO — commiteado antes de registrar y lanzar.
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF3` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9 (K32, K33 costos estimados declarados en `CL, NG, SI, HG, ZB, ZN`, K48 causalidad estricta, K49 potencia previa en días, K67 calibración histórica de bandas de confianza `C1..C4` V3 con objetivo `N_eff ≈ 3–6`).

Antecedentes: `tools/antecedentes.py` (`externas_estructurales_a5_20261118`, `orb_v2_multiclase_20261201`, `metasimu_confianza_v3_20261201`). `EXTERNAS-ESTRUCTURALES` (`ES1..ES8` con controles pareados `ES1N..ES8N`) demostró fricción baja (`<= 0,08 R`) en renta variable y oro al escalar stops por `ATR20_D1` y `rng4`; en `META_SIMULADOR_CONFIANZA_V3` se midió además que ampliar `N_eff` hacia `3–6` en activos ortogonales con selección `C1` + `0,6·C2` eleva `Sh_Timing` a `+1,021` (`Sh_OOS +1,135`).

Cambio respecto a falla previa:
1. Se amplía `edgelab/research/externas_estructurales_a5.py` a las sesiones nativas de 8 futuros M1 reales recién subidos a `nicolasbuttaro/edgelab-nt8-m1-futuros`: Energía NYMEX (`CL, NG` `09:00–16:30 NY`), Metales COMEX (`SI, HG` `08:20–16:30 NY`), FX CME Londres+NY (`6E, 6B` `03:00–16:30 NY`) y Bonos CBOT (`ZB, ZN` `08:20–15:00 NY`), preservando intacta la lógica RTH (`09:30–16:00 NY`) de índices US (`EQ`/`SINT`).
2. Cada regla mantiene su control pareado (`ES1N..ES8N`), stop estructural `>= 0,40 * ATR20_D1` y arquetipo declarado (`ES1/2/3/8` tendencia/ruptura, `ES4/5/6/7` reversión/flujo H1) para su evaluación posterior en la matriz de equivalencia `V3` (`M_efectivo`, `TF/arquetipo`, `fric_R <= 0,08`, `N_eff`).

Potencia previa: 8 futuros M1 reales con `13–19` años de historia A5 (`2006/2012–2025-07-31`, `4.68M–6.97M` velas por contrato). Con `8` reglas y controles pareados sin optimización de parámetros por activo, la muestra en `DESC` cubre `~1.000–2.500` sesiones por instrumento en clases no correlacionadas con renta variable US.

Diagnóstico de mecanismo: no aplica — misma arquitectura fija `ES1..ES8` ya validada estructuralmente (`pre-registro 2026-11-18`), transferida sin ajuste de parámetros a sesiones nativas de 8 futuros reales no-equity.

## Justificación económica
Las 8 arquitecturas cubren tres mecanismos complementarios fuera de renta variable US: (a) momentum y continuación intrasesión (`ES1` primera media hora vs última hora, `ES2` Dual Thrust 4d, `ES3` Pruitt adaptativo, `ES8` PMax H1 + compresión) en materias primas, divisas y tasas sin sesgo alcista secular; (b) provisión de liquidez tras agotamiento diario o base H1 (`ES4` Connors RSI2, `ES5` régimen RSI10, `ES6` QFL H1); y (c) retesteo de desequilibrios H1 (`ES7` SMC FVG). En los 8 nuevos futuros se esperan respuestas ortogonales capaces de aportar piezas `C1/C2` al objetivo `N_eff = 3–6` de Confianza V3.

## Cómo podría refutarse
- Si en `DESC` ninguna definición pasa fricción `<= 0,08 R` ni supera al nulo de búsqueda ni a su control pareado (`ESk - ESkN > 0`), o si al evaluarse con `evaluar_candidata` V3 (ajustando por `M_pruebas`) todas quedan en `C4` o `C3` sin mejora frente al control.

## Declaración K33 e instrumentos (`HASTA = 20250731`)
| Fuente | Activo costo | Sesión NY | Rango A5 (`DESC+REP`) | Spread K33 |
| --- | --- | --- | --- | --- |
| `M1NT8:CL` | `CL` | `09:00–16:30` | `20080722–20250731` | estimado (`1` tick) |
| `M1NT8:NG` | `NG` | `09:00–16:30` | `20080602–20250731` | estimado (`2` ticks) |
| `M1NT8:SI` | `SI` | `08:20–16:30` | `20080114–20250731` | estimado (`2` ticks) |
| `M1NT8:HG` | `HG` | `08:20–16:30` | `20120130–20250731` | estimado (`2` ticks) |
| `M1NT8:6E` | `6E` | `03:00–16:30` | `20060110–20250731` | medido (`1,34` ticks) |
| `M1NT8:6B` | `6B` | `03:00–16:30` | `20060110–20250731` | medido (`1,06` ticks) |
| `M1NT8:ZB` | `ZB` | `08:20–15:00` | `20110104–20250731` | estimado (`1` tick) |
| `M1NT8:ZN` | `ZN` | `08:20–15:00` | `20060110–20250731` | estimado (`1` tick) |
