# Estructura temporal y diferenciales de los 11 índices CBOE de volatilidad — `DESC` `2006–2026-09`

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: swing diario/semanal (`~3–18` ops/año por señal, `swing_prop` / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿el estrés relativo `VXN − VIX` o la curva `VIX9D / VIX / VIX3M` generan señal `t >= 2,5` decorrelacionada de `IBS`?):** **UNA pista pasa `t >= 2,5` (`VXN_MINUS_VIX_REL NQ-ES h=5d`, `t = +2,68`, `WR 65,1 %`, `PF 2,20`, `+32,9 pb`, `ea/la +45,9 / +11,1`, `ev/od +43,4 / +23,8`).** Además, `corr_ibs` de `VXN_MINUS_VIX_LONG_NQ` es **`-0,035`** (ortogonal a `IBS`). **Advertencia metodológica obligatoria:** `NQ − ES` tiene deriva secular positiva en `2006–2026`; antes de gastar `REP`, hay que contrastar `VXN_MINUS_VIX_REL` y `VIX3M_CONTANGO_LONG NQ` contra el **retorno incondicional** de `NQ − ES` y `NQ` en días `DESC` sin señal (Ronda D).
- **Pregunta 2 (¿sirven los cortos de `ES` en backwardation, `USTBOND` en estrés, `VIX3M/VIX6M` o `OVX Z>2` en `WTI`?):** **NO.** `VIX9D_BACK_SHORT_ES` queda plano/negativo (`ex5 -14 a -56 pb`); `VIX3M_STRESS_LONG_UST` pierde en `5d` (`-56,3 pb, t=-1,27`); `VIX3M6M_Z15_LONG_ES` es negativo en `3/5/10d`; y **`OVX_Z2_LONG_WTI`** colapsa (`-59,1 pb` en `1d`, **`-323,3 pb`** en `5d`, `late -1.074,6 pb`).

Variantes miradas: `32` celdas con `n >= 20` (`VIX3M_FLIP` y `RVX_MINUS_VIX` quedaron bajo el piso de `20` eventos no solapados). Colab CPU estándar: `32,0 s`, `0` sesiones activas.

---

## 1. Mejores celdas (top 10 por `t_net`, sobre `32`)

| Señal | Activo | `h` | `n` (`ops/y`) | `WR` | `PF` | `net_bps` | `t_net` | `ex5_bps` | `early / late` | `pares / impares` | `corr_ibs` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|
| **`VXN_MINUS_VIX_REL`** | `NQ-ES` | `5d` | `86` (`4,1`) | **`65,1 %`** | **`2,20`** | **`+32,9`** | **`+2,68`** | `+17,2` | `+45,9 / +11,1` | `+43,4 / +23,8` | *(n/a)* |
| `VIX3M_CONTANGO_LONG` | `NQ` | `5d` | `208` (`9,9`) | `59,1 %` | `1,54` | `+33,8` | `+2,38` | `+20,5` | `+35,0 / +33,1` | `+34,8 / +33,1` | `-0,152` |
| `VIX9D_BACK_LONG_XAU` | `XAUUSD` | `1d` | `199` (`18,1`) | `54,3 %` | `1,56` | `+29,2` | `+2,18` | `+14,1` | `+16,9 / +46,6` | `+10,6 / +42,1` | `+0,166` |
| `VIX3M_CONTANGO_LONG` | `NQ` | `10d` | `132` (`6,3`) | `59,9 %` | `1,57` | `+58,2` | `+2,05` | `+29,9` | `+57,8 / +58,5` | `+38,9 / +72,0` | `-0,152` |
| `VXN_MINUS_VIX_REL` | `NQ-ES` | `10d` | `65` (`3,1`) | `58,5 %` | `1,88` | `+35,6` | `+1,97` | `+13,4` | `+36,7 / +33,4` | `+36,7 / +34,7` | *(n/a)* |
| `VIX3M_STRESS_LONG_XAU` | `XAUUSD` | `10d` | `28` (`2,5`) | `60,7 %` | `2,50` | `+127,3` | `+1,83` | `+11,6` | `+117,5 / +142,5` | `+184,3 / +70,3` | `+0,115` |
| `VIX9D_BACK_LONG_XAU` | `XAUUSD` | `3d` | `98` (`8,9`) | `56,1 %` | `1,59` | `+46,5` | `+1,64` | `+11,6` | `+47,9 / +44,6` | `+77,1 / +29,5` | `+0,166` |
| `VXN_MINUS_VIX_LONG_NQ` | `NQ` | `10d` | `66` (`3,1`) | `66,7 %` | `1,64` | `+70,7` | `+1,55` | `+15,1` | `+71,0 / +69,9` | `+77,0 / +65,1` | `-0,035` |
| `VIX9D_CONTANGO_REC` | `ES` | `5d` | `66` (`4,1`) | `59,1 %` | `1,65` | `+44,1` | `+1,54` | `+13,6` | `+24,1 / +64,0` | `+39,5 / +48,1` | `-0,030` |
| `GVZ_Z2_LONG_XAU` | `XAUUSD` | `5d` | `28` (`4,0`) | `67,9 %` | `2,28` | `+94,9` | `+1,54` | `-2,2` | `+78,4 / +232,9` | `+90,5 / +102,8` | `+0,078` |

## 2. Descartes claros (`NO_REPETIR`)

| Señal | Activo | `h` | `n` | `net_bps` | `t_net` | `ex5_bps` | Lectura |
|---|---|---:|---:|---:|---:|---:|---|
| `VIX9D_BACK_SHORT_ES` | `ES` | `1/3/5d` | `116–311` | `+0,4 / +3,3 / -15,4` | `-0,48 a +0,13` | `-14 a -56` | No paga vender `ES` en backwardation. |
| `VIX3M_STRESS_LONG_UST` | `USTBOND` | `3/5d` | `27–38` | `+24,4 / -56,3` | `+0,74 / -1,27` | `-28 / -127` | Inestable y pierde en `5d` (`2022–2026`). |
| `VIX3M6M_Z15_LONG_ES` | `ES` | `3/5/10d` | `58–123` | `-45,5 / -5,6 / -9,5` | `-1,41 a -0,12` | `-57 a -76` | Todo negativo. |
| `OVX_Z2_LONG_WTI` | `WTI` | `1/5d` | `25–73` | `-59,1 / -323,3` | `-0,65 / -1,53` | `-173 / -631` | Catching falling knives en crudo (`late -1.075 pb`). |

## 3. Paso siguiente (Ronda D)
Antes de promover `VXN_MINUS_VIX_REL (NQ-ES 5d)` o `VIX3M_CONTANGO_LONG (NQ 5d)` / `VIX9D_BACK_LONG_XAU (1d)` como candidatas a `REP`, correr **control incondicional** (días `DESC` sin señal) en Ronda D junto con la simulación de cartera swing decorrelacionada (`SCHERMAN_S3 + SCHERMAN_S1 + VT20` vs `IBS_US2`).
