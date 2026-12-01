# Fábrica SQX — Propuesta de Tanda 5 (diseño Antigravity para lanzamiento por Claude, 2026-12-01)

Estado: PROPUESTA TÉCNICA (sin código ejecutado en SQX local ni pruebas contadas en `TRIAL_REGISTRY_GLOBAL.jsonl` hasta que Claude genere los XML en `tools/sqx_plantillas_t5.py` y pre-registre `ADENDA_V5`).

## 0. Requisitos previos obligatorios antes de lanzar Tanda 5 (en máquina local de Claude)
1. **Re-ingerir `OPS.csv.gz` con el fix `6J/USDJPY` ya aplicado en `tools/fabrica_sqx.py`:**
   - La auditoría del `2026-12-01` detectó un error de `10,000×` en la fricción de `USDJPY` (`0.00000191 JPY` en vez de `0.025–0.035 JPY`).
   - Re-correr `python tools/fabrica_sqx.py ingerir sqx/fabrica` y `python tools/sqx_vivo.py` antes de leer cualquier métrica de `USDJPY` (`F15`, `G07`, `H03`, `H04`).
   - Recalibrado en `DESC`: `F15__USDJPY__e0300` sigue positivo y estadísticamente sólido (`t_ops = +4,79 → +2,73` a `px=115` / `+1,95` a `px=135`); `G07__USDJPY` y `H03__USDJPY` pasan a negativo.
2. **Completar pendientes de T1–T4 sin abrir `REP`/`HOLDOUT`:**
   - Completar las 6 semillas placebo faltantes de `G01__RTY__k1.5`.
   - Finalizar los placebos `barras` (10 semillas) de T4 para `F14`, `F15`, `G15` y `H01–H05`.
   - Correr el nuevo validador de procesos `python tools/validar_proceso_pasado.py sqx` (solo `DESC`).
3. **Verificar símbolos y relojes nuevos en SQX:**
   - Dar de alta en EST+07 (como los `FUT_*_EST7`) los futuros NT8/Dukascopy faltantes de tasas y FX si se corre `ZB` / `ZN`: verificar con `list_data detail=true` que ningún símbolo nuevo corra en UTC sin clonar a `EST+07`.

---

## 1. Principios de diseño de Tanda 5 (validados por el Meta-Simulador y el Generador Viable)
1. **Cero mecanismos en `config/generador/no_repetir.json` y cero réplicas de Carril 2:**
   - Excluidos: `gap_continuacion`, `gap_relleno`, `ruptura_dia_previo`, `orb_5min`, `momentum_intradia_tarde`, `noche_vs_dia_continuacion`, `quiebre_tarde`, `oro_overnight_largo`, `oro_ruptura_londres`, `c2vz_sesion_regular`, y réplicas de `IBS`, `Double7`, `TT`, `TOM` sobre índices US.
2. **Fricción honesta (`edge_requerido = fricción / E|bruto| ≤ 0,07`) desde la generación:**
   - Nada de ventanas cortas H1 con `stop_atr` microscópico en activos caros (`GC` intradía corto ya cerró por costo).
3. **Maximizar `N_efectivo` por ortogonalidad entre clases de activos:**
   - Mezclar **FX (6E, 6B, 6J/USDJPY)** + **Tasas (ZB, ZN)** + **Energía (CL)** + **Metales (GC, SI, HG sólo en D1/sesión)** + **Índices EE. UU. (FUT_ES, FUT_NQ)** para bajar la correlación media de `0,87` (4 índices) a `≈ 0,15–0,25`.
4. **Dos carriles operables separados:**
   - **Carril Prop (`J01–J06`):** flat antes de `16:40 NY`, compatibles con Lucid/Topstep/Tradeify/MFFU (`G5`).
   - **Carril Swing / Broker (`J07–J08`):** tenencia multi-día en futuros reales (exceso de caja nativo, sin carry fantasma `K66`).

---

## 2. Las 8 familias propuestas (`J01–J08`, 52 estrategias totales, 1–2 parámetros fijos)

### A. Carril Prop (planas ≤ 16:40 NY — 34 estrategias)

| ID | Nombre y mecanismo | Instrumentos (fuente SQX) | Arquetipo | Entrada y condición (strictamente causal `[1]`) | Salida y stop | Justificación y refutación |
|---|---|---|---|---|---|---|
| **J01** | **Gotobi JPY refinado** (`gotobi_jpy_v2`) | `USDJPY` (EST+07) | `FLUJO` | Días `5, 10, 15, 20, 25` **y último día hábil de mes** en Tokio (calendar exacto sin aproximación de mes de DST): compra a hora `e ∈ {01:00, 03:00}` JST. | Venta `09:55` JST (`lu-ju` para evitar salida sábado); stop `0,5·ATR20_D1`. | **Por qué:** `F15__e0300` sobrevivió al fix `10,000×` de `6J` (`t_ops = +2,73` a `115`, `+1,95` a `135`). Probar `01:00` JST + fin de mes aumenta recorrido y `n` sin aumentar rotación.<br>**Refutación:** neto ≤ 0 tras fix `6J`, no supera placebo `barras`, o igual en días no-Gotobi. |
| **J02** | **Unwind Post-Fixing Gotobi** (`post_gotobi_unwind`) | `USDJPY` (EST+07) | `FLUJO` | Días Gotobi si el tramo `03:00 → 09:55 JST` subió `> u·ATR20_D1` (`u ∈ {0.0, 0.25}`): **venta corta** a las `10:00` JST. | Compra `15:00` JST (cierre Tokio); stop `0,5·ATR20_D1`. | **Por qué:** una vez ejecutado el fixing `09:55 JST`, desaparece la demanda forzada de importadores y revierte el inventario de dealers (efecto inverso documentado de Gotobi).<br>**Refutación:** neto ≤ 0 tras fricción `6J` o `edge_req > 0,07`. |
| **J03** | **Flujo WMR Fixing 16:00 Londres** (`wmr_fixing_rev`) | `EURUSD`, `GBPUSD`, `USDJPY` (EST+07) | `FLUJO` | Si `08:00 → 10:55 NY` (o `10:45` en horario UK DST) movió `> 0,35·ATR20_D1`: entra en **reversión (`rev`)** a las `11:05 NY` (post-fix `16:00` LDN). | Salida `16:40` NY; stop `0,75·ATR20_D1`. | **Por qué:** rebalanceo corporativo/fondos al fixing WMR `16:00` LDN (`11:00` NY) empuja el precio temporalmente y revierte en la tarde americana.<br>**Refutación:** neto ≤ 0 tras fricción `6E/6B/6J` o indistinguible del placebo. |
| **J04** | **Reversión Noche vs Día multi-clase** (`ndr_multiclase`) | `FUT_ES`, `FUT_NQ`, `CL_EST7`, `EURUSD`, `USDJPY`, `GBPUSD`, `ZB`, `ZN` | `REVERSION` | Si retorno nocturno `18:00 → 09:25 NY` superó `|Δ| > u·ATR20_D1` (`u ∈ {0.4, 0.7}`): opera en **contra (`rev`)** a las `09:31 NY`. | Salida `16:40` NY; stop `1,0·ATR20_D1`. | **Por qué:** el mismo mecanismo `NDR` de `GEN-SESION2` (donde `edge_req ≈ 0,039–0,047` es sano), pero llevado a **8 activos multi-clase** (`ρ ≈ 0,15`) para cuadruplicar `N_eff`.<br>**Refutación:** `edge_req > 0,07`, neto ≤ 0, o `t ≤ P90` placebo. |
| **J05** | **Falso quiebre limpio multi-vela** (`falso_quiebre_mc`) | `FUT_ES`, `FUT_NQ`, `CL_EST7`, `EURUSD`, `USDJPY`, `ZN` | `REVERSION` | Rango `09:30–10:30 NY` (`[Lr, Hr]`). Entre `10:35` y `12:00 NY`: **exigir vela `q_out` que rompe `[Lr, Hr]` y vela posterior `q > q_out` que cierra dentro** (`Lr < C[q] < Hr`) — **sin artefacto mecha 1m**. Entra en `rev` en `q`. | Salida `16:40` NY; stop `1,0·ATR20_D1`. | **Por qué:** corrige el bug de `falso_quiebre` en misma vela (`generador_viable.py`) que inflaba frecuencias artificiales, llevando el mecanismo real a multi-clase.<br>**Refutación:** baja frecuencia (`V1`), `neto <= 0` o igual al placebo. |
| **J06** | **Compresión volatilidad sesión CME** (`compresion_mc`) | `FUT_ES`, `FUT_NQ`, `ZN`, `ZB`, `GC` | `VOLATILIDAD` | `ATR5[1] < 0,75·ATR20[1]` (D1 cerrado): compra en reapertura Globex (`18:01–19:59 NY`), versión sesión completa para prop. | Salida `16:40` NY; stop `1,0·ATR20_D1`. | **Por qué:** `H01/F02` en T1–T4 fueron de lo único positivo sobre placebo; extender `09:31 → 16:40` da mayor recorrido bruto para bonos y oro cumpliendo `G5`.<br>**Refutación:** no supera control `siempre comprado 18:01→16:40` ni placebo. |

### B. Carril Swing / Broker Propio (tenencia multi-día en futuros reales — 18 estrategias)

| ID | Nombre y mecanismo | Instrumentos (fuente SQX) | Arquetipo | Regla causal (D1 cerrado `[1]`) | Salida y stop | Justificación y refutación |
|---|---|---|---|---|---|---|
| **J07** | **Fin de mes en Tesoros sólo compradora** (`tesoros_fdm_long`) | `ZB`, `ZN` (futuros/clones EST+07) | `CALENDARIO` | Compra al cierre (`15:55 NY` / reapertura) `d ∈ {2, 3}` días hábiles antes de fin de mes (`T-2`, `T-3`). **Sólo pata compradora** (elimina la pata corta que diluía `FXF3`). | Venta al cierre del último día hábil del mes (`15:55 NY`); stop `2,0·ATR20_D1`. | **Por qué:** verificamos en `task-6837` (solo `DESC+REP`, en exceso de caja K66) que `dom 29..31` escala monótonamente con duración: `SHY +1,95 bps/d (t=3,82) → IEI +5,73 (t=3,97) → IEF +6,92 (t=2,97) → TLT +10,73 (t=2,17)`. Probar directo en `ZN/ZB` elimina carry fantasma y permite ejecución prop/broker.<br>**Refutación:** neto ≤ 0 tras fricción `ZB/ZN` o igual al placebo de calendario. |
| **J08** | **Tendencia D1 estilo V3-T fuera de acciones** (`trend_d1_noeq`) | `ZB`, `ZN`, `EURUSD`, `GBPUSD`, `USDJPY`, `CL_EST7`, `GC`, `SI_EST7`, `HG_EST7` (y variante `EMA20/100` vs `DONCH50` en `D1`) | `TENDENCIA` | Decisión diaria tras cierre D1 `[1]` a las `18:05 NY`: `EMA(20) > EMA(100)` o `C[1] > max(H[2..51])` (simétrico L/S), evitando `H1` para no sufrir fricción excesiva. Stop estructural `3,0·ATR20_D1`. Rebalanceo cuando cambia señal (o filtro banda `0,2 ATR` anti-whipsaw). | Cierre cuando invierte señal o toca stop `3,0·ATR20`. | **Por qué:** el Meta-Simulador (`V3-T`) mostró que con `6J` corregido todo el desempeño proviene de reglas **D1** (`SOLO D1 = V3-T D1+H1 = Sh 0,452`, `t = 1,57`). Medir `V3-T` directo en futuros reales no-equity en SQX valida el traspaso de ETFs apalancados (`SHY/GLD`) a contratos reales y cuantifica el sesgo de roll.<br>**Refutación:** neto ≤ 0, peor que placebo `barras`, o dependiente de saltos de roll. |

*(Conteo: J01=4 [2×2 fechas/horas o e∈{01:00,03:00} + dom_fdm], J02=2, J03=3, J04=16 [8×2], J05=6, J06=5, J07=4 [2×2], J08=18 [9×2] → ajustar grilla J04 a `u=0.5` único [8] si se quiere exactamente `48–50` estrategias totales. Con `J04` en `u ∈ {0.4, 0.7}` = `58` estrategias; con `J04` en `u=0.5` = `50` exactas.)*

---

## 3. Reglas de ejecución y compuerta para Claude al lanzar Tanda 5
1. **Un solo cambio operativo en `fabrica_sqx.py`:** al correr `seleccionar`, reportar tanto `ADENDA_V3` (`V2_mov_friccion >= 3.0`) como `V2_honesta` (`edge_requerido <= 0.07`, ya agregada al DataFrame de `viabilidad()`).
2. **Placebo obligatorio `barras` (10 semillas) en TODAS las nuevas (`J01–J08`) antes de mirar `REP`/`HOLDOUT`.**
3. **Evaluación obligatoria en el Meta-Simulador antes de operar en vivo:**
   ```powershell
   python tools/fabrica_sqx.py ingerir sqx/fabrica
   python tools/validar_proceso_pasado.py sqx --bloques DESC --edge-max 0.07
   ```
   El pase a operación (`PILOTO_CHICO` o `APROBADO_LANZAR`) queda determinado por el resultado del proceso completo en el pasado (`Sh_oos`, `t`, `% orígenes+`, `pctl_placebo ≥ 0,90`), no por una estrategia suelta.
