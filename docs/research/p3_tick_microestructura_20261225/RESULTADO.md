# P3 — Microestructura en Ticks Reales (`bid`/`ask`, OFI y Calibración de Límites `K40/K43`)

Estado: RESULTADO EXPLORATORIO (estrictamente `DESC` en partición `HOLDOUT-A5`, `2020–2026-07`, `< 2026-10-01`).
Kernel Kaggle ejecutado: `nicolasbuttaro/edgelab-p3-tick-microestructura-20261225` (versión 1, `COMPLETE` en `347s`, `PUERTA_ERRS: []`, `A5 PARITY OK`).
Datos: `nicolasbuttaro/edgelab-liquid-ticks-20261014` (`263,0 M` de ticks reales válidos con `bid_ticks`/`ask_ticks` en `MGC, 6J, ZB, GC, ES, NQ`).
Datos crudos JSON: [P3_RESULTADO.json](P3_RESULTADO.json) | Script: [run.py](../../../tools/kaggle_tick_microestructura_p3_20261225/run.py)

## 1. Verificación independiente de spreads reales en ticks (`ask - bid`, por hora NY)

| Instrumento | Días `DESC` | Ticks válidos | `18:00` (media / med. / p90) | `19:00` | `20:00` | `02:00` | `08:00` | `09:00` | `13:00` | `15:00` |
| :--- | ---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`MGC`** | 85 | 27,9 M | **4.99** / 4 / 9 | **3.37** / 3 / 6 | 3.27 / 3 / 6 | **2.70** / 2 / 4 | 3.05 | 2.96 | 2.61 | 2.54 |
| **`6J`** | 115 | 6,9 M | 1.22 / 1 / 2 | **1.07** / 1 / 1 (`94%`) | **1.07** / 1 / 1 (`94%`) | **1.06** / 1 / 1 (`94%`) | 1.10 | 1.06 | 1.05 | 1.06 |
| **`ZB`** | 106 | 12,8 M | 1.01 / 1 / 1 | 1.01 / 1 / 1 | 1.01 / 1 / 1 | **1.00** / 1 / 1 (`99.9%`) | 1.01 | 1.00 | 1.01 | 1.00 |
| **`GC`** | 102 | 12,1 M | 7.33 / 5 / 14 | 5.24 / 4 / 10 | 4.77 / 4 / 9 | 3.69 / 3 / 6 | 3.93 | 3.93 | 2.95 | 3.30 |
| **`ES`** | 130 | 142,3 M | 1.34 / 1 / 2 | 1.19 / 1 / 2 | 1.15 / 1 / 2 | 1.13 / 1 / 1 | 1.24 | 1.11 | 1.07 | 1.08 |
| **`NQ`** | 118 | 61,0 M | 6.78 / 6 / 12 | 5.39 / 5 / 9 | 4.86 / 4 / 8 | 4.39 / 4 / 7 | 4.37 | 3.73 | 2.86 | 2.82 |

**Impacto directo sobre `P1`:**
- **`MGC` (`18:05–20:00 → 02:00 NY`):** el spread nocturno real (**`3.27–4.99` ticks** en entrada y **`2.70`** en salida → promedio `~3.44 ticks`, **½ spread RT `~1.72 ticks` vs `6.92` canónicos**) reduce la fricción real a menos de la mitad de lo que penalizaba `P1` con el fallback canónico!
- **`6J` (`09:55 JST → 02:00 NY`):** **`1.06–1.07` ticks** (`94%` del tiempo a `1 tick`), confirmando de forma independiente los `1.09–1.15 ticks` de `RESULTADO_LOTE2.json`.

## 2. Calibración real de órdenes límite pasivas (`K40/K43`, ruptura ORB `09:30–09:45 NY`)

| Mercado | Timeout | `Fill rate` | `Market` (pts) | `Limit + FB` (pts) | `Delta` | **`Mkt` si llenó** | **`Mkt` si NO llenó** | Lectura |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`NQ`** | `5m` | 94.1% | -3.26 | -4.43 | -1.17 | **-14.92** | **+181.75** | **Selección adversa extrema** |
| **`NQ`** | `15m` | 94.9% | -3.26 | -5.30 | -2.04 | **-12.49** | **+169.17** | **Selección adversa extrema** |
| **`ES`** | `5m` | 91.5% | -3.80 | -3.85 | -0.05 | -3.97 | -2.02 | Neutro/leve desventaja |
| **`ES`** | `15m` | 93.8% | -3.80 | -4.08 | -0.28 | -4.17 | +1.75 | Leve selección adversa |

**Confirmación empírica directa sobre `61 M` ticks reales de `NQ`:** el `5–6%` de rupturas que **no llenan** la orden límite pasiva producen **`+169 a +182 pts`** en promedio frente a **`-12 a -15 pts`** cuando sí llenan. **Respalda definitivamente ejecutar `T_V2`, `V_V2` y `ORB` a mercado (o con fallback corto), jamás con límite pasivo sin fallback.**

## 3. Piloto OFI por regla de cotización (`px >= ask` / `px <= bid`, fills reales `ask`/`bid`)

| Hipótesis | `N` ops | Neto (`ATR`) | `t` día | `p_perm` (200) | Neto (`pts`) | Nota |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`H_0830_ES_CONT_120M`** | 24 | **+0.1327** | **+2.54** | **0.005** | +11.51 | Pista fuerte macro `08:30` (muestra chica) |
| **`H_0830_GC_CONT_30M`** | 22 | **+0.0603** | **+1.99** | **0.035** | +6.44 | Pista macro `08:30` en oro (muestra chica) |
| **`H_OP5_NQ_CONT_1130`** | 23 | **+0.1003** | +1.80 | 0.110 | +51.44 | Coherente con apertura `NQ` |
| `H_OP15_NQ_CONT_1555` | 17 | +0.1174 | +1.31 | 0.230 | +45.52 | Misma dirección, baja `N` |
| `H_1300_ZB_CONT_120M` | 12 | **-0.0836** | -1.77 | 0.070 | -0.078 | Posible reversión post-subasta `13:00` |
| `H_1300_GC_CONT_120M` | 21 | +0.0425 | +0.96 | 0.465 | +4.25 | Ruido |
| `H_0830_ZB_CONT_120M` | 18 | +0.0396 | +0.46 | 0.690 | +0.035 | Ruido |
| `H_0830_NQ_CONT_30M` | 26 | +0.0213 | +1.43 | 0.220 | +11.95 | Débil |
| `H_MOC_NQ_FADE_NEXTDAY` | 21 | +0.0346 | +0.40 | 0.700 | +8.80 | Sin potencia aún |
| `H_MOC_ES_FADE_NEXTDAY` | 26 | -0.0873 | -1.01 | 0.275 | -8.23 | Negativo |
| `H_OP5_ES_CONT_1130` | 29 | -0.0361 | -0.62 | 0.495 | -2.13 | Negativo |
| `H_OP15_ES_CONT_1555` | 34 | -0.0643 | -0.82 | 0.405 | -7.45 | Negativo |
| `H_MOC_ES_DRIFT_1558` | 30 | -0.0252 | -1.49 | 0.120 | -1.73 | Negativo |
| `H_MOC_NQ_DRIFT_1558` | 22 | -0.0088 | -0.55 | 0.560 | -3.38 | Ruido |
| `H_0830_ZB_CONT_30M` | 18 | -0.0189 | -0.73 | 0.505 | -0.014 | Ruido |
| `H_0830_NQ_CONT_120M` | 26 | -0.0266 | -0.34 | 0.740 | -11.66 | Ruido |
| `H_1300_ZB_CONT_30M` | 12 | -0.0072 | -0.36 | 0.745 | -0.008 | Ruido |
| `H_1300_GC_CONT_30M` | 22 | -0.0028 | -0.24 | 0.800 | +0.34 | Ruido |
| `H_1300_ES_CONT_30M` | 25 | +0.0047 | +0.28 | 0.760 | +0.51 | Ruido |
| `H_1300_ES_CONT_120M` | 25 | -0.0025 | -0.08 | 0.950 | -1.16 | Ruido |
| `H_1300_NQ_CONT_30M` | 24 | +0.0127 | +0.73 | 0.460 | +7.28 | Ruido |
| `H_1300_NQ_CONT_120M` | 24 | -0.0061 | -0.20 | 0.845 | -6.12 | Ruido |
| `H_0830_ES_CONT_30M` | 24 | +0.0173 | +0.90 | 0.355 | +1.70 | Débil |

## 4. Gobernanza (K55 / K56 / v7) y nota honesta
- Diagnóstico de grilla: no aplica — piloto pre-fijado de `23` evaluaciones de eventos sobre `6` futuros en ticks reales sin búsqueda de umbrales ni optimización.
- Frecuencia: `0.2–0.6 ops/mes` por hipótesis con filtro `|z_OFI| >= 1.0` dentro de la muestra disponible (`85–130` días `DESC` con `bid`/`ask` completos en `2020–2026`).
- Episodios: muestra todavía chica (`n = 12..34` días por hipótesis); **las 3 pistas (`H_0830_ES_CONT_120M`, `H_0830_GC_CONT_30M`, `H_OP5_NQ_CONT_1130`) NO están confirmadas** y requieren ampliar cobertura histórica de ticks con `bid`/`ask` o pre-registrar un test dedicado antes de asignar capital.
- **Lo ya accionable hoy sin esperar más datos:** (1) `MGC` nocturno cuesta `~3.44 ticks` reales (no `6.92`), (2) `6J` cuesta `~1.07 ticks` reales en el fix Tokio, y (3) `NQ` en ruptura castiga los límites pasivos (`+182 pts` perdidos en no-fills).
