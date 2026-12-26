# Diagnóstico y Hoja de Ruta: Hacia Más Edge Intradía Real (2026-12-25)

Estado: PROPUESTA — síntesis estratégica basada únicamente en el historial `DESC` y el libro de evidencia del repositorio. No abre `REP`/`HOLDOUT`/`TERMINAL`, no agrega pruebas al contador global ni promueve estrategias.

## 1. Diagnóstico honesto del estado actual

- Más de **5.000 commits**, **997 campañas** y **538,7 M de pruebas** registradas, con **0 estrategias promovidas** y **0 auditorías completas de ejecución real** ([ESTADO_VIVO.md](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/ESTADO_VIVO.md), [panorama_20261224/EXPLORACION.md](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/panorama_20261224/EXPLORACION.md)).
- **Asimetría comprobada por horizonte:** en *swing*/multi-día y cripto neutral el Sharpe fuera de muestra suele conservarse (`CARRIL2 0,86→1,06`, `IBS YM/RTY 0,85→1,10`, `TEMPORADA 0,95→1,75`, `CRIPTO_COMBO 1,62→1,47`, `OFI 0,60→1,13`), mientras que **en intradía pierde la mitad o más** (`RQ5 1,04→0,33`, `ORB_NQ 0,127→0,057 R`, `banda NQ` falló).
- **Cuello de botella estructural:** casi toda la exploración reciente usó **barras M1 de precio medio** con fricción taker/spread de micro o CFD (`0,02–0,12 R` por operación). Donde ya hay evidencia de edge bruto (`+0,02 a +0,07 ATR` o `15–17 pb`), **la ejecución y la fricción se comen la ventaja**.

---

## 2. Mapa de lo que YA está cerrado en intradía (NO repetir)

Para evitar quemar cómputo y múltiples pruebas en los mismos callejones sin salida:

| Frente cerrado / refutado | Fuente exacta | Por qué no volver sobre lo mismo |
| :--- | :--- | :--- |
| 40 ideas OHLCV/spread/bid-ask en 41 CFD Dukascopy (`2.612` celdas, `205` rasgos ML, límites `0,03–0,08 ATR`) | [datos_nuevos_intradia_20261223](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/datos_nuevos_intradia_20261223/EXPLORACION.md) | Bruto real agregado, pero neto negativo (`-1,89 a -0,20` real; `-1,83 a -0,74` con límite pasivo). |
| Rupturas de precio puro en `14` mercados / `20` horas + `58.014` pares *lead-lag* cada `30m` | [ruptura_previa_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/ruptura_previa_20261225/EXPLORACION.md) | Solo `NQ` (y débil `ES`) cubren costo desde `2020`; *lead-lag* dio `corr 0,015` (ruido puro). |
| `RUPTURA_PREVIA` (`delay +5m`) transferida a `14` futuros (incl. `GC, CL, NG, SI, HG, 6E, 6B, ZB, ZN`) | [exploracion_derivada_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/exploracion_derivada_20261225/EXPLORACION.md) | Negativa en `Cont` **y** en `Fade` fuera de equity US (`NQ +0,64 R/m`, `RTY +0,34 R/m`; resto ≤ 0). |
| Amplitud interna de `~870` acciones para operar `ES/NQ/YM/RTY` (`5.200` variantes) | [amplitud_intradia_futuros_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/amplitud_intradia_futuros_20261225/EXPLORACION.md) | 3/3 congeladas perdieron en reserva (`-0,017`, `-0,043`, `-0,104 ATR`). |
| Acciones «en juego» (OHLCV `1m` `2010–2026`, `507` variantes) | [acciones_en_juego_intradia_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/acciones_en_juego_intradia_20261225/EXPLORACION.md) | Bruto real (`15–17 pb` ruptura `5m`), pero con `10–15 pb` de costo y `+1 min` de atraso cae a `−4,6 / −0,5 pb`. |
| Perpetuos cripto intradía (`829` pares, `939` variantes taker `20 pb`) | [criptos_en_juego_intradia_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/criptos_en_juego_intradia_20261225/EXPLORACION.md) | 6/6 cayeron afuera bajo taker `20 pb`; las colas (`+259%`) destruyen reversión de madrugada. |
| Reversión en otras horas flacas (`N1`/`N2`) y flujos sin peso | [reversion_horas_flacas_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/reversion_horas_flacas_20261225/EXPLORACION.md) | `N1` neto cero en pares; `N2` era artefacto del bug de rango cruzando huecos `DESC`. |
| `7.030` disparos aleatorios de la forja en días con contexto `NQ` | [disparos_en_dias_con_contexto_20261223](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/disparos_en_dias_con_contexto_20261223/EXPLORACION.md) | Descontado `ORB`, `t = −1,24`. Cambiar el disparo en el mismo día no crea edge nuevo. |
| Transferencia de factores automáticos (`2.700` variantes, `33` factores) | [factores_transferibles_20261223](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/factores_transferibles_20261223/EXPLORACION.md) | Iterar sin examen aparte retiene `< 23%`; la ganancia de `+0,011 ATR` bruto no paga `0,03` de costo. |
| Devolución de cierre fuera de EE. UU. / `TEMPORADA` tras caída / `RUPTURA_NY` antes de `2020` | [pistas_datos_no_vistos_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/pistas_datos_no_vistos_20261225/EXPLORACION.md) | 0/4 pasaron datos nunca vistos con claridad (`DEVUELVE` cayó: `−0,041 ATR`). |
| Módulos FundedSync `A1, P, Q, A20, E, S_eod` | [fundedsync_post_il_20261122](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/fundedsync_post_il_20261122/RESULTADO.md) | `A1, P, Q` pierden incluso `2020+`; `A20_eod`, `E_sl40_tp80` y `S_eod` colapsaron en `NQ REP`. |
| `V` fuera de `NQ` y `Franklin` | [mecanismos_trz_20261212](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/mecanismos_trz_20261212/RESULTADO.md) | `V` es estrictamente local de `NQ`; en `Franklin` la fricción come el bruto (`−0,008 R`). |

**Conclusión de este mapa:** no falta «otra idea de velas M1 en el Nasdaq». Ya se probaron > 70.000 variantes M1. **Para obtener más edge intradía real hay que cambiar de capa de datos, de mecanismo institucional, o de ejecución/vehículo.**

---

## 3. Los 5 vectores con mayor valor esperado para avanzar en intradía

### Vector 1 — Cerrar la brecha de ejecución + Stack Anti-Copy V2 (prioridad máxima)
- **Por qué primero:** hoy la mayor pérdida esperada no es no tener señal, sino tener `0` operaciones auditadas en demo/live (`panorama_20261224`). En [plan_cuentas_conjunto_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/plan_cuentas_conjunto_20261225/EXPLORACION.md), **Lucid Flex 50K (`T+R+Z`, 1 micro)** + **HyroTrader 1 paso (`CRIPTO_COMBO`, 12% vol)** ya genera una mediana positiva con pérdida acotada si la ventaja real es la mitad de la medida.
- **Acción concreta:**
  1. Validar el **Stack Anti-Copy V2** (rediseño estructural sin perder `R` y con baja correlación diaria vs original, en curso en `fundedsync_anticopy_r2_*`).
  2. Correr paridad Python ↔ NT8/MT5 sobre 20 ruedas en demo (`≥ 95%` de coincidencia en entradas, costo extra `≤ 1 pb`) **con el reloj único de minuto** (`RELOJ_M1_NT8_INICIO_2026-12-25.md`).
  3. Confirmar por escrito la política de robots en Lucid/FTMO antes de comprar evaluaciones.

### Vector 2 — Microestructura en TICKS con libro y agresor (`libro=True`) — el dato que todavía NO se explotó
- **Por qué importa:** `edgelab/research/fuentes_ticks.py` ya soporta `bid_ticks` y `ask_ticks` reales (`bloques_futuro(..., libro=True)`), pero las exploraciones recientes corrieron sobre M1 OHLCV de precio medio. Es la única fuente de información de alta frecuencia genuinely nueva disponible en el ecosistema.
- **Acciones concretas (pre-registradas, pocas hipótesis):**
  1. **Auditar spread real nocturno en ticks** de `MGC`, `SIL`, `MHG` (`18:05–20:00` y `02:00 NY`) y de `6J/MJY` (`19:55–20:55` y `02:00 NY`). **Ese número solo decide** si los dos únicos flujos nuevos que sobrevivieron datos externos siguen vivos en neto.
  2. **OFI / desbalance de agresor y absorción en ventanas de subasta real:** `08:30 ET` (macro), `09:30 ET` (apertura NYSE), `10:30 ET` (EIA `CL`/`NG`), `13:00 ET` (subastas `ZB`/`ZN`) y `15:50 ET` (MOC). Menos operaciones, mayor recorrido, medido directamente contra fill real de `bid`/`ask` (sin proxy Roll ni OHLCV).
  3. **Calibración de límites/fills reales (`K40/K43`):** medir en ticks cuándo una orden pasiva/cola en `T_V2`, `V_V2` y `ORB` llena sin selección adversa (en M1 el límite pegado ya fue descartado en `F-EJECUCION-LIMITE-PEGADA-NO`).

### Vector 3 — Flujos institucionales obligados **fuera** del Nasdaq (con datos reales del flujo)
- **Por qué importa:** la correlación de casi todas las patas intradía actuales con `NQ` es alta. Las dos pistas vivas independientes de `NQ` nacen de **obligaciones institucionales a hora fija**:
  1. **`F-YEN-TRAS-FIX-TOKIO-25-Y-ULTIMO` (`6J`):** comprar tras fix de Tokio (`09:55 JST`) días 25 y último hábil, salir `02:00 NY` (`+0,081 ATR` neto, `t = 4,0`, `22/26` años, `1,6 ops/mes`; [futuros_flujos_hora_fija_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/futuros_flujos_hora_fija_20261225/EXPLORACION.md)). **Siguiente paso:** medir spread real de `6J`/`MJY` a esa hora y vigilar concentración (`2021–25` depende de días top).
  2. **`F-METALES-DEVUELVEN-REAPERTURA-V2` (`MGC/SIL/MHG` + platino/paladio):** pasó prueba en datos nunca vistos (`+0,048 ATR` bruto, `t = 3,3` tras corrección de rango). **Siguiente paso:** verificar spread nocturno real en ticks (`metales_reapertura_afuera_20261225` vive o muere en ese costo).
  3. **Datos externos del evento (no solo precio):**
     - **Subastas del Tesoro (`ZB`/`ZN`):** agregar *tail* / *bid-to-cover* / *indirect bidders* reales (`13:00 ET`), no solo la vela post-subasta.
     - **Inventarios EIA (`CL`/`NG`):** sorpresa real vs consenso (`10:30 ET` miércoles/jueves) en ticks.
     - **Desequilibrio MOC real de NYSE (`15:50 ET`):** sustituir proxies de precio de `15:30–15:50` por el dato real de imbalance cuando haya fuente histórica limpia.

### Vector 4 — Núcleo propio complementario en índices con riesgo acotado tipo prop `50K`
- **Lección clave de [canasta_propia_intradia_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/canasta_propia_intradia_20261225/EXPLORACION.md):** en una Lucid Flex `50K` (`−2.000 USD` trailing), no gana quien tiene más `R/mes`, sino quien mantiene el **desvío diario `≤ 450 USD` por micro**. Por eso `DEVUELVE` (`desvío 1.585 USD` en 4 micros) quemó cuentas pese a baja correlación (`0,09`) con `ORB`.
- **Piezas propias ya medidas con potencial para paper / `REP` limpio:**
  1. **`H1_NQ_delay0935_Conv2x`** ([exploracion_derivada_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/exploracion_derivada_20261225/EXPLORACION.md)): `ALL DESC +0,89 R/mes (t_m=3,11, Sh=0,95, MaxDD=-15,2 R, C3)`, meseta `09:32–09:40`, `corr ORB_NQ = +0,37`. Va a papel primero para medir slippage real de apertura.
  2. **`W_eod_maeATR25` en `NQ` y `ES`** ([fundedsync_post_il_20261122](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/fundedsync_post_il_20261122/RESULTADO.md)): validada en `NQ REP` (`+0,163 R`) y positiva en `ES REP` (`+0,138 R`) con correlación `0,185` frente a `T+Z+R`.
  3. **`V` con filtro causal `ayer` (`F-TOQUES-AYER-CONTINUACION-V-A20`)** + **`SOM` sin trailing** (pendiente de pre-registro propio en `REP` según [mecanismos_trz_20261212](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/mecanismos_trz_20261212/RESULTADO.md)).
  4. **`F-REVERSION-DE-DIA-EXIGE-CAIDA-AL-CIERRE` solo con stop duro + 1 micro:** nunca sin stop ni en 4 micros simultáneos dentro de una prop de `50K`.

### Vector 5 — Cripto ortogonal con ejecución *maker / post-only* (`0 bps`)
- **Por qué importa:** en [criptos_en_juego_intradia_20261225](file:///C:/Users/nicoc/.gemini/antigravity/scratch/EdgeLab-cartera/docs/research/criptos_en_juego_intradia_20261225/EXPLORACION.md) **dos hechos intradía sobrevivieron afuera**: el pronóstico transversal `4h` (`corr 0,035, t=11`) y la reversión controlada. Ambos murieron **solo bajo costo taker de `20 pb`**, cuando con `0–5 pb` *maker* (`Lighter` `0 bps`, `Binance Post-Only` con fallback) la economía cambia por completo.
- **Acciones concretas:**
  1. Auditar caída intrahora con velas M1 de `CRIPTO_COMBO` (`12%` vol) en HyroTrader (`plan_cuentas_conjunto_20261225` mostró que la caída dentro de la hora decide el plan).
  2. Medir en *paper* real de libro L1/L2 (fill rate vs selección adversa *post-only*) el modelo transversal `4h` (`R5`) antes de descartarlo definitivamente.

---

## 4. Tabla de priorización recomendada

| Prioridad | Vector | Independencia de `NQ` | Cuello de botella actual | Condición clara de corte |
| :---: | :--- | :---: | :--- | :--- |
| **P0** | Stack Anti-Copy V2 + demo/paper NT8/MT5 | Baja (`NQ`) | Cero ejecuciones demo auditadas | `≥ 95%` coincidencia entradas, slippage extra `≤ 1 pb` en 20 ruedas |
| **P1** | Spread real en ticks (`MGC/SIL/MHG`, `6J/MJY`) | **Muy alta** | Costo nocturno supuesto/viejo | Si costo real > `0,03 ATR` en metales o `> 0,06 ATR` en `6J`, archivar |
| **P2** | `CRIPTO_COMBO` intrahora M1 + `R5` *post-only* | **Muy alta** | Caída intrahora y fill rate *maker* | Si `fill rate` neto *maker* no supera `10 pb` de ahorro efectivo, cerrar |
| **P3** | Microestructura en ticks (`libro=True`, OFI en eventos `08:30/09:30/10:30/13:00/15:50`) | **Alta** | Sin campaña formal aún sobre `bid/ask` real | Pre-registro corto con `< 20` hipótesis y placebo de hora/fecha |
| **P4** | Flujos con dato externo (EIA sorpresa, subastas *tail*, MOC real) | **Alta** | Adquisición de serie histórica limpia | Sólo avanzar si existe fuente histórica sin *look-ahead* ni sesgo |

---

## 5. Checklist de trampas metodológicas ya detectadas (no repetir)
- **Reloj M1 NT8 (`RELOJ_M1_NT8_INICIO_2026-12-25.md`):** la etiqueta marca el **inicio** del minuto (cierre de `t` conocido en `t+1 min`).
- **Huecos `DESC` en ATR/rango (`RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`):** jamás calcular ventanas de 20 sesiones cruzando huecos entre tramos `DESC`; verificar `contigua`.
- **Ventana `ayer` en `CONTEXTO_RUPTURA`:** usar estrictamente el **RTH previo (`09:30–16:00 NY`)**, nunca el *overnight* (en `exploracion_derivada_20261225`, usar *overnight* bajó `NQ` de `+0,64 / t=2,94` a `+0,27 / t=1,23`).
- **Fricción y `K33`:** prohibido evaluar micro-edges con fricción/`R > 0,08`; `CL, NG, SI, HG, ZB, ZN, EMD` requieren `estimados_permitidos` explícito.
- **Rolls CME (`K68`):** excluir siempre sesión de cambio de contrato y la siguiente.
- **Tamaño en cuentas prop:** mirar siempre desvío diario en USD y *worst day* frente al trailing drawdown (`−2.000` en 50K), nunca solo `R/mes` ni Sharpe teórico.

Aporte al referente: concentra el esfuerzo intradía fuera de búsquedas M1 ya agotadas y ordena los cinco caminos concretos —ejecución V2, ticks `bid/ask`, flujos obligados fuera de `NQ`, patas propias de bajo desvío y ejecución *maker* cripto— que sí pueden acercar un edge neto y cobrable.
