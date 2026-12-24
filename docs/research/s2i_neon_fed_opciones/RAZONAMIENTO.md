# Razonamiento Cuantitativo Profundo: Optimización Swing-to-Intraday Prop (`Fed Calendar` + `SPY/QQQ Options` + `CBOE Public Proxies`)

Estado: **EXPLORACION — SOLO A5 `DESC` (`< 2026-10-01`)**. `REP`, `HOLDOUT` y `TERMINAL >= 2026-10-01` permanecen **100% intocados**.

---

## 1. Diagnóstico del Estado Actual y Oportunidad Prop

La auditoría forense en `DESC` (`auditoria_hallazgos_desc_20261221`, `spy_gex_local_20261221`, `descubrimiento_flujos_oro_volsurface_20261221`, `prima_nasdaq_canasta_20261221`) reveló un cambio de régimen claro frente a la cartera histórica:

- **`IBS10_SES_S15`** (`2,22 d/m`, `Sh 0,62`) se estancó en `2022–2026` (`−0,003 R/op`, `Sh −0,03`). Además, su mecanismo subyacente está fuertemente concentrado en días de **gamma local negativa** (`IBS10_GEX_NEG_RTH` `+0,106 R, Sh 0,61` vs `GEX > 0` `−0,020 R, Sh −0,12`).
- **`PRE_FOMC`** (ya `PROBABLE P=0,90` tras gastar su `REP`, corregido por **K73**) sigue fuerte en `2022–2026` (`+0,124 R/op`), pero por sí solo opera apenas `0,59 d/m`.
- **Tres frentes 100% vírgenes en `REP` y `HOLDOUT`** muestran señal genuina en `DESC` con baja correlación mensual contra `IBS10` (`−0,02` a `+0,17`):
  1. **Calendario Fed sin explotar (`FOMC_MINUTES` `0,60 d/m`, `FED_CHAIR_TESTIMONY` `0,31 d/m`, `FED_CHAIR_JACKSON_HOLE`)**: 0% de solapamiento con `PRE_FOMC`, mismo mecanismo económico de resolución de incertidumbre de política monetaria, y gran fuerza en `2022–2026` (`+0,120` y `+0,110 R/op`; `FED_UNIFICADA` llega a `Sh 0,71`, `2022+ Sh 1,04`).
  2. **Opciones SPY (`SPY_SKEW25` `2,91 d/m, Sh 0,79` y `SPY_PCR30` `3,44 d/m, Sh 0,66`)**: prima de cobertura institucional pagada durante la sesión CME entera (`18:30–16:35`), con `p_placebo 0,007 / 0,037`, sobreviviendo el spread real `18:30 ET`, mesetas `p75/p80/p85`, eliminación de top-3 meses (`no3 0,59 / 0,46`) y eliminación de días `IBS10`.
  3. **Prima de volatilidad del Nasdaq (`PRIMA_QQQ` `4,4 d/m, Sh 0,73`, `p_placebo 0,003`)**: prima `IV30² − RV20` en su quintil superior, con candidato público diario `VXN² − RV20(QQQ)` (donde el control anterior en `prima_iv_sesion_20261221` sufrió saltos por calcular `RV20` sobre bloques `DESC` discontinuos).

Sin embargo, existen **5 problemas críticos** que debemos resolver en `DESC` antes de proponer ninguna canasta congelada para `REP`:

---

## 2. Hallazgo Crítico Previo: ¿Qué mide realmente `SPY_SKEW25` y puede `CBOE SKEW` reemplazarlo?

Antes de lanzar el barrido, realizamos la verificación de feed en vivo en `DESC` (`n = 2.480` días hábiles comunes entre `spy_local_gex_daily.parquet` y `vol_surface_daily_pre20261001.parquet` — fuente CBOE pública gratuita hasta `2026-09-30`):

| Comparación (sólo `DESC`) | Correlación (nivel / pct 252d) | Solapamiento P80 con `SPY_SKEW25` |
|---|---:|---:|
| `SPY_SKEW25` vs **`CBOE SKEW`** | **`−0,106`** / **`−0,096`** | **18,2%** (menos que azar 20%) |
| `SPY_SKEW25 / IV30` vs **`CBOE SKEW`** | `−0,055` / `+0,225` | — |
| `SPY_SKEW25` vs **`(CBOE SKEW − 100) × VIX`** | — / **`+0,334`** | **46,8%** |
| `SPY_SKEW25` vs **`CBOE VVIX`** | — / **`+0,443`** | **56,6%** |
| `SPY_SKEW25` vs **`CBOE VIX`** | — / **`+0,560`** | **55,5%** |
| `SPY_SKEW25` vs **`SPY_SKEW25 / IV30`** | — / **`+0,678`** | **49,5%** |

### Interpretación económica clave (descubrimiento de primera línea)
- `CBOE SKEW` está **estandarizado por volatilidad** (mide curtosis/asimetría normalizada de 3er momento): tiende a subir en mercados calmos de `VIX` bajo (`corr(p_cboe_skew, p_vix) = −0,309`), por lo que **NO replica** a `SPY_SKEW25` en forma directa.
- `SPY_SKEW25 = IV(put 25Δ) − IV(call 25Δ)` es un **spread absoluto de volatilidad implícita** (en puntos de vol), equivalente a `skew_normalizado × IV30`. Por eso captura el **costo absoluto de cobertura bajista** (cuando tanto la asimetría como el nivel de volatilidad implícita exigen prima alta).
- **Hipótesis directas a medir en Kaggle:**
  1. Descomponer `SPY_SKEW25` en sus dos motores: **asimetría pura normalizada** (`skew25 / iv30` en SPY y `asimetria` en QQQ) vs **spread absoluto de vol** (`skew25` en SPY y `p25 − c25` en QQQ).
  2. Probar **proxies 100% públicos y gratuitos de CBOE** (disponibles hasta `2026-09-30` y operables en vivo sin feed caro de cadena de opciones):
     - `CBOE_SKEW` (control directo)
     - `CBOE_SKEW_X_VIX = (SKEW − 100) × VIX` (proxy directo de skew absoluto en puntos de vol)
     - `CBOE_SKEW_X_VIX9D = (SKEW − 100) × VIX9D`
     - `CBOE_VVIX` (demanda de convexidad/vol-of-vol)
     - `CBOE_VIX` y `CBOE_VXN` (controles puros de nivel de IV)
     - Compuesto público `COMP_CBOE = 0,5·pct(VVIX) + 0,5·pct((SKEW−100)·VIX)` y `PRIMA_VXN_PUB = (VXN/100)² − RV20(QQQ)` (usando serie continua de cierres `QQQ` sin huecos de bloque A5).

---

## 3. Arquitectura de Optimización Swing-to-Intraday para Prop Firms (5 Ejes)

### Eje A — Horarios y Asimetría Real de Spreads (`MEDICION.md`)
Los spreads medidos sobre `E:\DatosNT8\tick_history` revelan una asimetría brutal a las `18:30 ET` y también a las `16:00–16:35 ET`:
- **`ES`**: `1,182t` (`18:30–20:00`), `1,140t` (`03:00–08:20`), `1,086t` (`09:30–15:55`), `1,242t` (`16:00–16:35`). El sobrecosto nocturno es despreciable (`+0,09t`).
- **`NQ`**: **`6,695t`** (`18:30–20:00`, `+3,67t` sobre canónico), `5,281t` (`03:00–08:20`, `+2,25t`), `3,560t` (`09:30–15:55`), **`5,528t`** (`16:00–16:35`, `+2,50t`).
- **`MYM (YM)`**: `3,269t` (`18:30–20:00`, `+1,58t`), `2,667t` (`03:00–08:20`), `1,727t` (`09:30–15:55`), `2,384t` (`16:00–16:35`).
- **`RTY (M2K)`**: además del sobrecosto nocturno (`+1,80t` conservador), `RTY` fue el peor mercado en `SKEW25` (`−0,005 R`), `C2_VZ` (`−0,018 R`) e `IBS10` (`+0,024 R`).

**Preguntas exactas del barrido:**
1. ¿Conviene **eliminar `RTY`** y operar el núcleo de 3 índices grandes (`ES, NQ, YM`) o `ES+NQ` o `ES+YM` o `ES` solo? ¿Aporta `EMD` algo o sufre por spread?
2. **Entrada escalonada consciente de spread (`SPLIT_EXEC`):** ¿Entrar `ES` (y opcionalmente `YM`) a las `18:30 ET` y sumar `NQ` recién a las `09:30 ET` (o `03:00 ET`) mejora el neto real y el Sharpe frente a entrar todo a las `18:30 ET`?
3. **Ventana de salida (`15:55` vs `16:35`, y `13:55` para Fed):** ¿Salir a las `15:55 ET` (antes de que el spread de `NQ` salte a `5,53t` a las `16:00–16:35`) conserva el bruto ahorrando fricción y riesgo de cierre?
4. **Barrido de horas de entrada:** `18:30`, `20:00`, `03:00`, `08:30`, `09:30` → `13:55` (Fed), `15:55`, `16:35`.

### Eje B — Gestión de Riesgo Intradía: Stop, Re-entrada Ciega y Disparadores Causales
Para cuentas prop con drawdown trailing comprobado **intradía** (`LucidFlex`: `saldo + min_intradia <= piso`), operar sin stop (`SIN_STOP`) expone a un día de cola de `−3` a `−5 R` que quema la cuenta en una sola sesión.
En Kaggle probaremos sistemáticamente:
1. **Sin stop (`SIN`)** (referencia teórica + medición real de peor MAE intradía).
2. **Stop fijo 1 tiro:** `S0.75`, `S1.0`, `S1.5`, `S2.0` ATR20.
3. **Stop + Re-entrada ciega (`inmediata`):** `S1.0` y `S0.75` con enfriamiento `0m`, `15m`, `30m`, tope `2` o `3` tiros por sesión (rastreando el **MAE acumulado real intradía** de todos los tiros!).
4. **Disparadores causales (`edgelab/sdk/disparadores.py`):**
   - `barrida` (memoria 120m, espera 15m)
   - `falla_de_rango` (rango 30m, espera 60m)
   - `vwap_reclamo` (30m debajo, `atr=0.0` y `0.15`)
   - `vwap_toque` (`atr=0.25`)
   - `retroceso` (`atr=0.25` desde máximo)
   - `giro` (`atr=0.25` y `0.50`, memoria 60/120m)
   Tanto con `stop_atr = 1.0` como con stop estructural acotado `[0.15, 1.5] ATR`.

### Eje C — Calendario Fed Extendido + Cross-Asset (`ZN, ZB, GC`)
- `PRE_FOMC` (K73 exacto: excluye los 18 no-programados y respeta hora de anuncio `12:30/14:00/14:15` — si `salida >= anuncio`, cierra `anuncio − 5m` o excluye como `sesiones_pre_fomc`).
- `FOMC_MINUTES` (88 días `DESC`, todos a las `14:00 ET`): ventanas `18:30→13:55`, `03:00→13:55`, `08:30→13:55`, `09:30→13:55`, `18:30→16:35`, `09:30→15:55`.
- `FED_CHAIR_TESTIMONY` (47 días `DESC`, `10:00` y `08:30 ET`): ventanas `18:30→09:55` (pre-testimonio), `18:30→16:35`, `03:00→16:35`, `08:30→16:35`, `09:30→15:55`, `10:05→16:35`.
- `FED_NUEVAS` (`FOMC_MINUTES + FED_CHAIR_TESTIMONY`, 100% virgen en `REP`) y `FED_UNIFICADA` (`PRE_FOMC + FOMC_MINUTES + FED_CHAIR_TESTIMONY` + test con `JACKSON_HOLE`).
- Control cross-asset: ¿las señales Fed o de opciones SPY pagan también en `ZN`, `ZB` o `GC` (activos con baja correlación equity)?

### Eje D — Rasgos No Explotados de `spy_local_gex_daily.parquet` y Confluencias
- **Confluencia `GEX`:** `SKEW25 & GEX_2_30 < 0` vs `GEX_2_30 > 0`; `PCR30 & GEX_2_30 < 0`; `PRIMA_QQQ & GEX_2_30 < 0`.
- **Compuestos de opciones:**
  - `SPY_COMP_SKEW_PCR`: promedio de percentiles 252d de `skew25` y `pcr_30` (P75/P80/P85) — reduce ruido de una sola métrica.
  - `SPY_IV_INV`: `iv7 / iv30 >= P80` (inversión de estructura temporal) y confluencia con `SKEW25`.
  - `SPY_GEX_1_7`: gamma ultra-local `±1%, DTE<=7` como filtro de régimen.
  - `SPY_SKEW_OR_PCR`: unión con tope estricto `1 R/día`.
- **Control `IBS10`:** para cada variante, mediremos el rendimiento **excluyendo todos los días de `IBS10`**, verificando que el alpha sea genuinamente incremental.

### Eje E — Simulación Real Intradía de `LucidFlex 50K` y `150K` (Fiel a `prop_trayectoria.py` + `lucid_guia.py`)
Para las mejores canastas emergentes del barrido en `DESC` (siempre flat `< 16:40 ET`, tope estricto `1 R/día`):
- Simularemos trayectorias completas evaluación → fondeada → 5 retiros → live en **LucidFlex 50K** (`obj $3.000, MLL $2.000, DLL $1.200 opcional, cons 50%, 5 días >= $150, tope $2.000, 90% split, fee $136×0,70=$95,20` o lista `$192` — reportamos ambos!) y **LucidFlex 150K** (`obj $9.000, MLL $4.500, DLL $2.700 opcional, cons 50%, 5 días >= $250, tope $3.000, 90% split, fee $372×0,70=$260,40` o lista `$410`).
- **Comprobación intradía real:** cada día usa el par `(neto_dia_R, min_intradia_R)` construido desde las barras M1 reales de los mercados en canasta (peor punto simultáneo de la curva intradía del día!), de modo que un dip intradía que rompa `piso` liquida la cuenta aunque el cierre del día recupere (`primer_limite` de `prop_trayectoria.py`).
- **Controles obligatorios (Hall 2026 §2.4):**
  1. Media `DESC` medida (`1.0×`).
  2. Media contraída a la mitad (`0.5×` — criterio de selección real por incertidumbre de estimación).
  3. **Ventaja cero (`0.0×`)** — para separar el valor de opción de la regla prop del aporte real de la estrategia!

---

## 4. Plan de Ejecución en Kaggle (Fase 2) y Filtros Brutales (Fase 3)

1. **Empaquetado causal compacto (`< 150 KB`):** construir un archivo JSON comprimido (gzip+base64 embebido en el kernel) con la tabla diaria estrictamente `< 2026-10-01` conteniendo:
   - Columnas de `spy_local_gex_daily.parquet` (`skew25`, `pcr_30`, `gex_2_30`, `gex_1_7`, `iv30`, `iv7`)
   - Columnas de `derivado_iv_qqq_diario.parquet` (`qqq_prima`, `qqq_skew25`, `qqq_asim`, `qqq_pend`)
   - Columnas de `vol_surface_daily_pre20261001.parquet` (`SKEW`, `VVIX`, `VIX`, `VIX9D`, `VIX3M`, `VIX6M`)
   - `RV20` continua de `SPY` y `QQQ` (pre-calculada causalmente sobre cierres continuos `< 2026-10-01` para evitar saltos entre bloques A5)
   - Fechas exactas K73 de `PRE_FOMC` (con minuto de anuncio), `FOMC_MINUTES`, `FED_CHAIR_TESTIMONY` (con hora) y `FED_CHAIR_JACKSON_HOLE`.
2. **Validación de puerta de salida:** verificar `edgelab.research.puerta_kernel.validar_script_kernel(code) == []`, con `HOLDOUT_PRIMERA_SESION = 20261001`, copia exacta de `a5_bloque` de `edgelab/holdout.py` y `FAMILIA = "S2I_NEON_FED_OPCIONES"`, filtrando **100% a `A5 == "DESC"`** apenas se cargan las barras M1.
3. **Barrido masivo Numba/vectorizado en Kaggle (`350–500` combinaciones estructuradas):**
   - Réplica exacta de K68 (`roll_nt8` + exclusión de sesión de empalme y siguiente) y `ATR20` RTH (`09:30–15:55`).
   - Cálculo de **TODAS** las métricas de Fase 3 para cada combinación: `neto_base`, `neto_real` (spread horario real entrada+salida), `R/mes`, `Sharpe`, `no3`, `2022–2026`, valor incremental sin `IBS10`, `p_placebo` (500 permutaciones circulares), `p_boot`, **BH FDR `q` sobre el total de `N_trials`**, `worst_mae_R`, `worst_day_R`, `worst_month_R`, `mdd_R`, y estabilidad de mesetas.
   - Ensamblaje de canastas candidatas (tope estricto `1 R/día`, planas `< 16:40 ET`, separando explícitamente patas **100% vírgenes en `REP`** de las que ya gastaron `REP`) + simulación **LucidFlex 50K & 150K** con MAE intradía real (media 1.0x, 0.5x y 0.0x).
