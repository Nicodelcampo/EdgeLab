# Mapa de hipótesis: activos × temporalidades × fundamentos (2026-12-08)

Estado: VIGENTE — mapa del universo completo de hipótesis con razón económica. Dice qué está en el catálogo v5, qué sub-universo
queda pendiente (con su bloqueo concreto) y qué se excluye (con su motivo). Sin retornos.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Pedido de Nico: «aumentar cantidad de hipótesis válidas y viables que tengan posibilidad de brindar estrategias que cumplan con mis
objetivos y el referente. Cubrir el universo completo de activos, de temporalidades/escalas, y de fundamentos/bloques con razón económica».

**Criterio de entrada.** Una hipótesis entra sólo si cumple las cinco condiciones:
1. Tiene fundamento declarado: literatura o prima con mecanismo.
2. Hay datos locales sin TERMINAL.
3. Tiene costo canónico (`edgelab/costos.py`).
4. Su fricción en R es ≤ 0,08: es viable.
5. Junta ≥ 30 operaciones en DESC, por instrumento o como cartera.

Más hipótesis sin estas condiciones sólo agregan multiplicidad.

## 1. Fundamentos (familias económicas) y qué los cubre

| Familia | Mecanismo económico | Mecanismos v5 | Falta |
|---|---|---|---|
| Provisión de liquidez / reversión de corto plazo | Quien provee liquidez tras ventas forzadas cobra una prima (Nagel 2012; Connors) | IBS_L/S, RSI2_L/S, RSI5_L/S, D7_L/S, Z3_MR_L/S, FADE_ATR_L/S, MR_A, MR_B, BUY_DIPS, PRICE_DIP, PB_SMA20_L, VOL_PANIC_L, HIGHVOL_MR_L, C2_IBS, C2_D7, C2_VBB, C2_P80 | — |
| Tendencia / subreacción | Difusión lenta de información y cobertura de productores (Moskowitz, Ooi y Pedersen 2012) | TSMOM21/63/126, **TSMOM252_LS**, DONCH20/50, DONCH20_C_L, DONCH50_C_LS, EMA10_40, EMA20_100, KELT20, TURTLE_20_10/55_20, NR_BO_LS, LOWVOL_MOM_L, C2_DBO | — |
| Momentum de corte transversal | Lo que más subió sigue ganando relativo al resto (Asness, Moskowitz y Pedersen 2013) | **XSMOM_12_1** (16 activos; largo 4 mejores, corto 4 peores) | — |
| Flujos de calendario / institucionales | Pagos de sueldos, rebalanceos de fin de mes, flujos de fondos | TOM_L, C2_TOM, C2_TT, TURN_TUE_L/S, MON_EFF_L, TESOROS_FIN_MES, **PRE_FERIADO**, **OPEX_SEMANA** | — |
| Prima de anuncio macro | Prima de riesgo antes y durante el FOMC (Lucca y Moench 2015) | **PRE_FOMC_D1** | CPI y empleo: el calendario local no los tiene |
| Prima de volatilidad / estrés | La volatilidad implícita paga una prima; el estrés encarece la liquidez | C2_EVRP, C2_VZ, VOL_SPIKE_S; contextos VIX_ALTO y **VIX_INVERTIDO** (VIX > VIX3M), sólo en índices de EE. UU. (K61) | Contexto con insumo local para oro (GVZ, en el archivo de CBOE) |
| Valor relativo / rotación | Reversión de la razón entre clases de activos | C2_ROT (ES/GC) | Otras razones (bonos/acciones): pendiente |
| Carry | Rendimiento por roll de la curva (Koijen y otros 2018) | — | Necesita la pendiente de la curva. Ver §4 |
| Reversión de largo plazo (valor) | Sobrerreacción de 3 a 5 años | — | Con 20 años hay pocos episodios independientes: baja potencia. No entra |
| Flujo de órdenes / microestructura | Desequilibrio de órdenes (OFI) | — (cripto: OFI, CM4 PROBABLES en su builder) | Datos L2 de futuros: sin flujo validado (P-28) |

## 2. Activos

| Universo | Activos | Estado | Motivo |
|---|---|---|---|
| Futuros CME (M1 real de NT8) | ES, NQ, YM, RTY, EMD, GC, SI, HG, CL, NG, ZN, ZB, 6E, 6B | **v5** | Operables en las prop. RTY desde 2017-07 (M1 de Kaggle del 2026-12-02); sus ticks están en el sellado (TERMINAL) |
| Proxy Dukascopy con costo del futuro | **6J** (USDJPY invertido), **NKD** (Nikkei) | **v5 (nuevo)** | Hay costo canónico. Señal en el proxy y costo del futuro, declarado |
| Micros (MES, MNQ, MYM, M2K, MGC…) | Mismo subyacente | No suma hipótesis | Es una decisión de ejecución (tamaño), no una señal nueva |
| DAX | Dukascopy | Pendiente | Sin costo canónico de FDAX: medirlo antes |
| EURUSD, crudo Dukascopy | — | Excluidos | Duplican 6E y CL |
| ETF (40, `data/macro_risk_premia`) | Sectores, países, bonos, crédito, materias primas | **Sub-universo B pendiente** | Sólo cierres (sin máximo ni mínimo) y sin costo canónico de ETF. Sirve para capital propio, no para props. Pre-registro aparte, con mecanismos de cierre |
| Cripto | BTC, ETH… | Su builder | Los datos no están en local (Kaggle). OFI y CM4 ya PROBABLES |

## 3. Temporalidades / escalas

| Escala | Qué entra | Estado | Viabilidad |
|---|---|---|---|
| Mensual / semanal | TSMOM252, XSMOM, ROT, TOM, TESOROS | **v5**, como celdas de cartera | Fricción en R ≈ 0,01 |
| Diaria (D1) | Todo el catálogo | **v5** | Fricción en R ≈ 0,005–0,03 en las 3.345 celdas: no restringe |
| H4 | ADX_TRAIL, INSIDE_BAR (SQX) y las plantillas D1 a 4 horas | **Sub-universo pendiente (v6)** | El motor ya admite H4. Falta su pre-registro; la compuerta de fricción decide |
| H1 | MetaSimu H1 (24) | Excluido | Murió por fricción (`F-METASIMU-FUTUROS-D1-SIN-H1`, `F-METODO-HOBBIECODE-H1-FRICCION`). Sólo vuelve una regla con fricción en R ≤ 0,08 |
| Intradía (M1–M15) | SOM, Franklin, RQ5, NYO, Pre-FOMC intradía, ORB | **Sub-universo C pendiente** | Necesita sus salidas fieles en el motor intradía (`ejecucion.py`); hoy están con salidas genéricas. Es el siguiente después del D1 |

## 4. Pendientes con valor esperado (en orden)

1. **Corrida D1 de v5** (`PREREGISTRO.md`): decide si combinar agrega algo sobre la canasta fija.
2. **Sub-universo intradía con salidas fieles.** SOM, Franklin y RQ5 ya mostraron señal bruta estable (`VEREDICTO_M1_20261117.md`).
   Es la escala de las props.
3. **H4 en futuros.** Más operaciones por mes que D1 con fricción todavía chica: es la palanca de frecuencia que pidió Nico
   (`FRECUENCIA_PROP_20261119.md`).
4. **Carry de futuros.** Primero hay que medir, sin retornos, si la razón de roll de `roll_nt8.detectar_rolls` da la pendiente de la
   curva en cada roll; si la da, entra como mecanismo con prior.
5. **ETF con mecanismos de cierre**, para capital propio.
6. **Costo de FDAX**: con él entra el DAX.

## 5. Lo que no se hace para «agregar hipótesis»

- **No se barren parámetros de cada mecanismo.** Una grilla multiplica N sin sumar fundamento
  (`F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO`).
- **No se combinan mecanismos con Y.** Una combinación es una cartera elegida as-of, con el nulo que repite la elección.
- **No se transfieren mecanismos a activos sin costo canónico** ni a escalas que la fricción ya mató.
