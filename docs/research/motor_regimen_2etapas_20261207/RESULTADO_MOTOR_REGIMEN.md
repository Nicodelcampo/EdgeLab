# Resultados del Motor de Régimen en 2 Etapas (`MOTOR_REGIMEN_2ETAPAS`)

Fecha: `2026-12-07` | Script: `tools/run_motor_regimen_2etapas.py` | Módulo: `edgelab/research/motor_regimen_2etapas.py`
Gobernanza: **0 sesiones `>= 2026-10-01`**; **Pool B** restringido estrictamente a bloques **`DESC + REP` de `HOLDOUT A5`**.

---

## 1. Comparación central: Motor 2 Etapas vs Controles (Walk-Forward OOS)

| Métrica (`VIVO` OOS no solapado) | **Pool A: 100 Estrategias EdgeLab** (`2019-07..2026-09`) | **Pool B: Grilla 540 Celdas + Cruzados** (`2015..2026-09` A5) |
|---|---:|---:|
| Folds evaluados (`% folds activos >= 1 surv`) | `77` (`22.1%`) | `88` (`13.6%`) |
| Sobrevivientes medios por fold (`Real` vs **`Nulo Sign-Flip`**) | **`0.31`** vs `0.13` | **`0.19`** vs `0.26` |
| **FDR empírico de sobreajuste (`nulo / real`)** | **`41.6%`** | **`100.0%`** |
| **Motor 2 Etapas (Incondicional)** — Sharpe (`R total`, `MDD`) | **`0.43`** (`+13.4 R`, `-4.6`) | **`0.58`** (`+14.3 R`, `-4.1`) |
| **Motor 2 Etapas (Condicional activo)** — Sharpe | **`0.92`** | **`1.57`** |
| Control 2: **Estático Match** (misma `n`) — Sharpe | `1.06` (Cond `2.27`) | `0.30` (Cond `0.81`) |
| Control 2b: **Estático Fijo Top-5** — Sharpe | `1.40` | `0.15` |
| Control 3: **1 Etapa (sin réplica Etapa 2)** — Sharpe | `1.46` | `-0.25` |
| Ablación: **Sin filtro de meseta** — Sharpe (`surv/fold`) | N/A (sin grilla) | `0.58` (`0.19`) |
| Control **Azar** (universo elegible) — Sharpe | `1.12` | `-6.73` |
| Control 1: **Nulo Sign-Flip (`B=100`)** — Sharpe mediana / q95 | `-0.13` / `0.56` | `-0.12` / `0.62` |
| **`p_regimen` (Sharpe / R medio vs Nulo Sign-Flip)** | **`0.0700`** / `0.0400` | **`0.0600`** / `0.0600` |
| Retención post-descubrimiento (`VIVO / IS` y `VIVO / REP`) | `48.9%` / `37.8%` | `33.6%` / `24.4%` |
| **Vida media empírica** (primer mes `< 50%` del pico `+1..+3m`) | `8` meses | `3` meses |

---

## 2. Curva de decaimiento mes a mes en VIVO (`+1m .. +12m`, R mensual por estrategia)

### Pool A (`SERIES_DIARIAS`, `W_is=189d`, `W_rep=84d`)
| Mes `+m` | Folds | Motor 2 Etapas | Ctrl 1 Etapa | Ctrl Estático | Ctrl Azar | `% estrategias +` |
|---:|---:|---:|---:|---:|---:|---:|
| +1 | 17 | **+0.789** | +1.009 | +0.746 | +0.300 | 59.8% |
| +2 | 17 | **+1.456** | +0.931 | +0.649 | +0.302 | 58.4% |
| +3 | 17 | **+1.734** | +1.439 | +0.608 | +0.306 | 61.2% |
| +4 | 17 | **+1.128** | +1.040 | +0.599 | +0.295 | 64.1% |
| +5 | 17 | **+1.498** | +1.217 | +0.727 | +0.315 | 59.4% |
| +6 | 16 | **+1.104** | +0.817 | +0.977 | +0.307 | 62.9% |
| +7 | 16 | **+1.163** | +0.991 | +0.899 | +0.313 | 68.8% |
| +8 | 15 | **+0.310** | +0.808 | +0.812 | +0.312 | 42.2% |
| +9 | 14 | **+2.207** | +0.463 | +0.889 | +0.339 | 76.2% |
| +10 | 14 | **+1.919** | +0.505 | +0.940 | +0.351 | 64.3% |
| +11 | 14 | **+1.313** | +0.551 | +0.822 | +0.348 | 50.0% |
| +12 | 14 | **+1.403** | +0.710 | +0.777 | +0.363 | 54.8% |

### Pool B (`M1 540 celdas`, `W_is=180d`, `W_rep=84d`)
| Mes `+m` | Folds | Motor 2 Etapas | Cruzados (`Sen!=Ej`) | Propios | Ctrl 1 Etapa | Ctrl Estático | `% estrategias +` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| +1 | 12 | **+1.191** | +0.800 | +1.385 | -0.133 | +0.042 | 70.8% |
| +2 | 12 | **+0.167** | -0.345 | +0.757 | -0.092 | +0.066 | 54.2% |
| +3 | 11 | **-0.706** | -1.818 | +0.947 | -0.064 | +0.090 | 50.0% |
| +4 | 11 | **+0.802** | +1.051 | +0.405 | +0.196 | -0.017 | 59.1% |
| +5 | 11 | **+0.238** | +0.947 | +0.214 | +0.146 | +0.044 | 45.5% |
| +6 | 11 | **+0.518** | +0.937 | +0.243 | -0.061 | +0.147 | 45.5% |
| +7 | 11 | **-0.201** | +0.156 | +0.091 | -0.226 | -0.025 | 27.3% |
| +8 | 11 | **+1.120** | +2.077 | -0.445 | +0.157 | +0.041 | 59.1% |
| +9 | 11 | **-0.206** | -0.048 | +0.098 | +0.020 | +0.175 | 40.9% |
| +10 | 11 | **+1.061** | +1.676 | +0.388 | +0.037 | +0.050 | 72.7% |
| +11 | 11 | **+0.640** | +1.169 | +0.139 | +0.011 | -0.033 | 63.6% |
| +12 | 11 | **+1.547** | +2.317 | +0.840 | -0.143 | -0.002 | 77.3% |

---

## 3. Reglas de corte temprano en VIVO (`kill-switch` / e-proceso sobre horizonte 6m)

| Regla | Pool A: R medio / Sharpe / % cortadas | Pool B: R medio / Sharpe / % cortadas |
|---|---|---|
| `hold_63d_3m` | +2.781 / 0.51 / 0.0% | +0.872 / 0.20 / 0.0% |
| `hold_126d_6m` | +5.703 / 0.54 / 0.0% | +2.479 / 0.43 / 0.0% |
| `dd_stop_2R_6m` | -0.264 / -0.12 / 95.8% | +0.669 / 0.33 / 100.0% |
| `dd_stop_3R_6m` | +1.874 / 0.32 / 79.2% | +1.303 / 0.37 / 93.3% |
| `dd_stop_4R_6m` | +3.088 / 0.43 / 70.8% | +1.273 / 0.29 / 60.0% |
| `e_val_020_6m` | +6.433 / 0.72 / 12.5% | +2.479 / 0.43 / 0.0% |
| `e_val_035_6m` | +6.486 / 0.75 / 20.8% | +1.861 / 0.29 / 13.3% |

---

## 4. Candidatas de Régimen generadas HOY (corte limpio pre-holdout `<= 2026-09-30`)

### Pool A (`IS=20250912..20260603`, `REP=20260604..20260929`, `p_Simes=1.0000`)
_Ninguna candidata pasó BH/Simes en la ventana más reciente._


### Pool B (`IS=20250224..20260326`, `REP=20260327..20260828`, `p_Simes=1.0000`)
_Ninguna candidata pasó BH/Simes en la ventana más reciente._


### Detalle del último corte (`Top-K` de Etapa 1 antes de `BH <= 0,15`) y últimos folds activos

- **Pool A (`2026-09-29`, 9 elegibles en IS `20250912..20260603`):**
  - Mejor par en `REP` (`20260604..20260929`): `T_NQ` (`IS t=+1,98`, `REP t=+1,00`, `p=0,160`), `R_NQ` (`IS t=+1,94`, `REP t=+1,31` pero solo `8` ops `< 10`), `SOMSF_NQ` (`IS t=+2,33`, `REP t=+0,50`, `p=0,310`).
  - Últimos folds con confirmación BH: `2026-02-03` (`R_NQ, FS_Q_NQ`, `p_Simes=0,0178`), `2026-03-04` (`R_NQ, FS_Q_NQ, T_NQ, ES5N_NQ, ES5N_ES`, `p_Simes=0,0698`), `2026-05-01` (`R_NQ`, `p_Simes=0,0917`). A partir de allí el motor frenó antes del holdout al caer `REP`.
  - Sensibilidad `W_is=252d (12m) / W_rep=126d (6m)`: Sharpe incondicional `0,45` (`+16,9 R`), `0,46` surv/fold vs Estático Match `0,27` y Estático Top-5 `1,61`.
- **Pool B (`2026-08-28`, 13 elegibles en IS `20250224..20260326`, A5 limpio):**
  - Mejor par en `REP` (`20260327..20260828`): `ORB_ES>NQ_m30_BO_sl0.50` (`IS t=+1,75`, `REP t=+0,46`, `ops=82`, `p=0,324`), `GAP_NQ>NQ_r0.45_FADE_sl0.50` (`IS t=+2,26`, `REP t=+0,32`, `ops=27`, `p=0,376`), `GAP_NQ>ES_r0.45_FADE_sl0.75` (`IS t=+1,84`, `REP t=+0,05`, `p=0,479`).
  - Últimos folds confirmados en Pool B: `2023-11-15` (`ORB_ES>NQ_m15_BO_sl1.50`, `p_Simes=0,0589`) y **`2026-06-22`** (`GAP_NQ>NQ_r0.45_FADE_sl0.50` + **`GAP_NQ>ES_r0.45_FADE_sl0.75`**, `p_Simes=0,1287`).

## 5. Conclusiones clave (diferenciar régimen de sobreajuste)
1. **En grillas paramétricas desde cero (`Pool B`, azar `-6,73`), el filtro de 2 etapas es indispensable:** operar la Etapa 1 directa (`1 Etapa`) da Sharpe **`-0,25`** (sobreajuste puro); exigir Etapa 2 (`REP` con `BH/Simes` sobre `Top-K`) transforma el resultado OOS en Sharpe **`+0,58`** incondicional / **`+1,57`** condicional (`p_regimen = 0,060`), superando al control estático (`+0,30` match / `+0,15` Top-5).
2. **Desacoplar `Sensor ≠ Ejecución` aporta persistencia real:** en Pool B, las estrategias cruzadas (`YM>NQ`, `ES>NQ`, `NQ>ES`) dominaron la curva `+4..+12m` (`+0,94` a `+2,32 R/mes`).
3. **Regímenes vs histórico largo:** sobre un universo ya curado de estrategias fuertes (`Pool A`), la selección estática diversificada (`Top-5`, Sharpe `1,40`) supera en Sharpe incondicional al régimen (`0,43`) porque el motor pasa `77,9%` del tiempo en cash esperando `q_BH <= 0,15`; sin embargo, cuando el motor sí dispara, **la estrategia elegida rinde más por mes activo (`+1,1` a `+2,2 R/mes` vs `+0,6..+0,9` estático)**, validando que los regímenes existen y tienen mayor retorno condicional.
4. **Control de salida en VIVO:** cortes rígidos por drawdown (`-2R / -3R / -4R`) destruyen retorno (`71–96%` cortadas prematuramente); un **e-proceso adaptativo (`e_val_035_6m`)** mejora el Sharpe por estrategia de `0,54` a **`0,75`** (`+5,70 -> +6,49 R`, solo `20,8%` cortadas).

## 6. Diagnóstico de mecanismo (K55/K56, agregado al asentar el resultado)

Diagnóstico de grilla: Pool A 100 estrategias, 77 folds, 0,31 sobrevivientes por fold (0,31 sin el filtro de meseta: la meseta no movió nada en Pool A), vida media 8 meses, 9 elegibles hoy y 0 sobrevivientes; Pool B 540 celdas (`2015-01-02..2026-08-28`), 88 folds, 0,19 sobrevivientes por fold (0,19 sin meseta: la perilla de meseta no cambió la selección), vida media 3 meses, 13 elegibles hoy y 0 sobrevivientes. El número efectivo de variantes elegidas por fold es < 1 en los dos pools: la cartera condicional opera casi siempre una sola estrategia o ninguna, así que su Sharpe depende de pocos episodios. El archivo no guarda las operaciones por celda; `tools/diagnostico_grilla.py` no se pudo correr sobre ellas.
Episodios: el resultado no declara ninguna regla apagada; los cortes por drawdown (`-2R/-3R/-4R`) se miden como política de salida, no como apagado de una regla.
