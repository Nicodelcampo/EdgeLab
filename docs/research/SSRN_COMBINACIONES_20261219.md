# Papers SSRN × lo que ya tenemos: combinaciones para edges nuevos (2026-12-19)

Estado: PROPUESTA — lectura de literatura y del libro de EdgeLab; no mide ganancias ni gasta pruebas.
Fuente: `corpus/ssrn` (401 papers, 771 hallazgos; `cerebro/hallazgos_por_mercado.md`, `LEDGER_EXPERIMENTOS.md`). Todo lo que viene de
ahí es `AUTHOR_REPORTED_RESULT`, no evidencia de EdgeLab.

## 1. Lo que ya está agotado
Lo que ya se probó y no hay que repetir:

| Idea del corpus | Antecedente en EdgeLab | Estado |
|---|---|---|
| Fade de micro-estructura en ticks ES (sweep, impulso, microprice/OBI, doc 17) | EXP-029/030/044: la cinta ES está envenenada en semanas de roll | REFUTADO |
| Zonas e imanes de gaps close-open (doc 96, 118) | EXP-002/004/004b | REFUTADO |
| Reacción en minutos a datos macro (doc 169) | F-RESCATE-MACRO-M5-M15, F-ZGAP-MACRO-M15-NQ, ESPEJO_MACRO (≈ 62 mil pruebas), ANUNCIOS_MACRO | NO_REPETIR |
| Momentum intradía 1ª → última media hora | F-EOD-MOM-M1-FRICCION | NO_REPETIR |
| Valor relativo intradía (plata/oro, euro/libra) | valor_relativo_intradia_20261217 | NO_PASA_DESC |
| TSMOM en futuros (doc 18) | F-SQX-TSMOM-SP-D1 | NO_REPETIR |
| BTC lidera alts por retornos, funding por hora, reversión de alts (doc 100) | F-CRIPTO-INTRADIA-SIN-BRUTO, F-CRIPTO-INTERDIA-SIN-BRUTO, F-CRIPTO-MN-4H1D-DESC-NO | NO_REPETIR |
| Lead-lag S&P → FTSE/DAX (doc 367) | — | Fuera de alcance: dura menos de 300 ms |
| Pares cointegrados de acciones (docs 7, 61, 146, 217, 275) | — | Sin datos de acciones y la cointegración no persiste (doc 7) |
| Spreads de energía, crack y localización (docs 267, 283) | — | Sin RB/HO/Gasoil en `data/m1nt8`; además es swing |
| Órdenes post-only rechazadas en Hyperliquid (doc 343), filtro LLM de noticias (doc 64) | — | Datos que no tenemos |

## 2. Combinaciones nuevas, ordenadas por valor esperado para props

### C1. Flujo de cierre de los ETF apalancados con el costo de hoy (FF1 × estructura de costos)
- **Qué ya sabemos:**
  - `F-FF1-LETF-CIERRE-B` (PISTA_VIVA): la última media hora continúa el día con dosis-respuesta (t 3,0–3,5 en NQ y ES). En días grandes el bruto es +3–4 pb.
  - Se descartó porque el viaje costaba ≈ 4,2 pb.
- **Lo nuevo:**
  - El costo en pb baja cuando sube el nivel del índice, porque el tick y la comisión son fijos.
  - Con `movimiento_costo.costo_pb` a precios de hoy, el viaje cuesta 0,74 pb en NQ (0,97 adverso), 0,94 en MNQ, 1,48 en ES y 1,93 en MES.
  - El 4,2 pb era el promedio de 2010–2026, con índices mucho más bajos.
- **Literatura:**
  - Doc 95: en el EURO STOXX el error de precio decae linealmente hasta cero al final de la sesión, y el value trader paciente aprende durante el día.
  - Coincide con un empuje mecánico al cierre.
- **Encaje en props:**
  - Entra a las 15:30 y sale a las 16:00 NY, dentro del cierre de Lucid (16:40).
  - Días grandes: unas 7 operaciones por mes por índice, 14 entre ES y NQ.
- **Riesgo:** que el bruto en pb también haya bajado en los años recientes.
  - El preregistro debe medir el bruto y el costo en el mismo tramo reciente (DESC 2019–2025, precios altos) y después REP.
  - Así no aplica el costo de hoy a un bruto viejo.
- **Primer paso:** preregistrar `FF1_COSTO_ACTUAL`.
  - Regla congelada de FF1 E2 (días grandes), NQ y ES.
  - Costo canónico al precio de cada día, que en 2019+ ya es el bajo.
  - Pregunta 1 en DESC 2019+, después REP.

### C2. Rezago de los índices chicos en horas finas (doc 221 + doc 206 × Globex nocturno)
- **Literatura:**
  - Doc 221: el índice grande lidera al chico, y entre el 45 % y el 66 % del lead-lag se explica por negociación fina (thin trading). El chico además sobrerreacciona.
  - Doc 206: el lead-lag entre instrumentos de Eurex existe en ventanas de 1 a 60 segundos y no siempre lo lidera el más líquido.
- **Lo nuevo respecto de lo que falló:**
  - Astra buscó desacoples ES–NQ en RTH, dos mercados muy líquidos en su hora más líquida, y encontró 0–2 eventos.
  - La literatura dice que el rezago está donde la negociación es fina: RTY y EMD contra ES en la sesión nocturna (18:00–09:30), cuando RTY casi no opera.
- **Regla candidata:**
  - Impulso de ES de 5 minutos de al menos k desvíos, con RTY (o EMD) sin acompañar en la proporción de su beta.
  - Entrar en RTY a favor del faltante y salir a los 15–30 minutos o a las 09:30.
- **Encaje en props:** Lucid cuenta el día desde las 18:00, así que la sesión nocturna es intradía para la cuenta; C2VZ_GLOBEX ya opera así.
- **Primer paso, sin mirar ganancias:**
  - Contar cuántos impulsos de ES hay por mes en la sesión nocturna y cuántos dejan a RTY sin acompañar.
  - Correr `python -m edgelab movimiento RTY --ventana 18:00-09:30` para el costo.
  - Solo si hay más de 4 por mes, preregistrar.

### C3. Ejecución pasiva sobre mecanismos con bruto positivo (docs 118, 163/384, 96 × `fill_pasivo` × libro)
- **Literatura:**
  - Doc 118: las órdenes agresivas de HFT logran impacto temporal negativo.
  - Docs 163 y 384: el que provee liquidez cobra frente al flujo institucional.
  - Doc 96: el racimo de ejecución en el borde del segundo lo originan los no-HFT.
- **Lo nuevo:**
  - En `ibs_retroceso_ejecucion_20261219` ya medimos con el criterio «atraviesa» (llenado solo si el precio pasa un tick más allá del límite) que entrar con límite pasivo conserva la ventaja de una reversión y paga menos costo (0,215 R neto en REP).
  - Para señales de reversión, la selección adversa del llenado pasivo juega a favor: se llena cuando el precio va en contra, que es justo cuando la reversión ofrece mejor precio.
  - Para señales de continuación juega en contra, por eso C1 no va por acá.
- **Primer paso:**
  - Listar en `FACTORES.jsonl` y en el inventario de aperturas los factores MEDIDO o PISTA_VIVA de reversión con bruto > 0 y neto ≤ 0, medidos con ejecución agresiva.
  - Volver a correr cada uno con su regla congelada y entrada pasiva «atraviesa», como prueba preregistrada propia.
  - Multiplica lo que ya existe sin inventar señales.

### C4. Toxicidad de BTC como estado para las alts (doc 234 × panel PIT cripto × Lighter maker)
- **Literatura:**
  - Doc 234: el Roll y el VPIN de BTC y ETH predicen la dinámica de otras criptos (AUC 0,55–0,61).
  - Se mantuvo estable durante el crypto winter.
- **Lo nuevo:**
  - Lo descartado en EdgeLab es «BTC lidera alts» por retornos con costo taker.
  - Esto usa el estado de liquidez y toxicidad de BTC, no su retorno, y se ejecuta con órdenes maker (0 pb en Lighter).
  - El VPIN se puede aproximar por clasificación de volumen en barras (bulk volume) con el panel PIT de 4h que ya está.
- **Uso:** primero como interruptor de CRIPTO_COMBO (reducir cuando la toxicidad de BTC es alta) y, si separa, como señal propia para cuentas cripto (HyroTrader).

### C5. Dónde aplicar IBS: velocidad de reversión y signo de la autocorrelación (docs 300 y 210)
- **Literatura:**
  - Doc 300: elegir por velocidad de reversión da Sharpe ≈ 2 de forma sostenida, y el portafolio anti-controlado es el peor.
  - Doc 210: las reglas de reversión diaria del S&P funcionan desde 1998 porque la autocorrelación cambió de signo, no por sobreajuste.
- **Lo nuevo:**
  - IBS falló en índices internacionales (`ibs_rth_intl_motor_20261219`, NO_NOMINA).
  - Hipótesis: IBS solo paga donde la autocorrelación diaria reciente es negativa.
  - Es una combinación de dos papers que explica un nulo nuestro y da una regla para sumar índices (intl, EMD, futuros no accionarios).
- **Primer paso:** preregistrar el interruptor de autocorrelación sobre los 6 CFD internacionales y los 4 de EE. UU.
  - Regla congelada: IBS solo si la autocorrelación de 252 días es menor que 0, calculada antes del día de la señal.
  - DESC con REP.

### C6 (menor). Retirar los límites antes de los datos de las 10:00 (doc 169 × IBS retroceso)
- **Literatura:** doc 169: los rápidos pasivos cancelan el doble de órdenes en los 5 minutos previos al dato, y el ruido transitorio posterior es grande.
- **La idea:** las órdenes límite de IBS retroceso que quedan abiertas a las 10:00 en días de ISM o confianza del consumidor quedan expuestas a ese ruido.
- **Primer paso:** medir el reparto de llenados en días con dato a las 10:00 contra días sin dato. Es descriptivo.

## Actualización 2026-12-19 (tarde): C1 no se corre como operación aislada
- El 4,2 pb de FF1 está bien calculado: 1,55 puntos (NQ) o 0,89 (ES) de fricción canónica divididos por el precio de cada día; con índices
  bajos en 2010–2019 pesaba más en pb. En 2020+ el viaje cuesta ≈ 0,7–1,5 pb.
- Potencia (`python -m edgelab potencia`): con t DESC 1,6 en 46 meses DESC 2020+ → REP 34 %; con t 1,5 en 116 meses DESC 2010+ → REP 32 %.
  El bruto de días grandes (3–4 pb) es chico frente al desvío de la última media hora (≈ 31–35 pb): un nulo no diría nada y gastaría la
  apertura. **No se pre-registra.**
- Lo que queda: usarlo sin costo agregado como regla de salida de posiciones intradía de índices que ya existen (p. ej. la pata IBS
  retroceso, que sale 15:55): sostener hasta 16:00 en días grandes a favor y salir 15:30 en días grandes en contra. Pre-registro propio.

## 3. Orden recomendado
1. **C1**: lo más barato y lo más cerca de plata en props. Mecanismo ya medido, regla ya congelada y frecuencia suficiente.
2. **C2**: mecanismo nuevo con soporte teórico donde Astra no miró. Antes de gastar pruebas, contar frecuencia y costo.
3. **C3**: un proceso que vuelve a medir el libro con ejecución pasiva; multiplica lo que ya existe.
4. **C5** y **C4**: amplían el alcance de lo confirmado (IBS) y de cripto.
5. **C6**: higiene de ejecución.

## Actualización 2026-12-19 (noche): lo que se corrió de esta lista
- **C2 rezago nocturno** (`rezago_nocturno_chicos_20261219`): NO_PASA_DESC. EMD se rezaga (6,6/mes) pero se pone al día apenas
  (bruto 0,11 R contra costo 0,69 R); RTY casi no se rezaga. F-REZAGO-NOCTURNO-CHICOS-NO.
- **C5 IBS internacional con autocorrelación negativa** (`ibs_intl_autocorr_20261219`): NO_PASA_DESC, neto ≈ 0; ganaba 2015–2021 y pierde
  desde 2022. F-IBS-INTL-AUTOCORR-NO.
- **Muros de GEX (QQQ → NQ)**, herramienta `tools/gex_muros_nq_20261219.py`, sólo conteo sin ganancias: el primer toque intradía de un muro
  (desde afuera, 09:35–14:55) ocurre 0,2 veces por mes en DESC 2011–2025 (33 toques en 144 meses con vencimientos de 1–7 días; 30 con
  1–45). Sin potencia: **no se pre-registra**. Los muros por GEX máximo quedan a 2–5 % del precio y el día rara vez llega.
