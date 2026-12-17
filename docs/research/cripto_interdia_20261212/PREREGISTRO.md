# Cripto interdía: 7 estrategias de varios días sobre presión de liquidez, continuación y fin de semana — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 7 pruebas nuevas, familia nueva `CRIPTO_INTERDIA`. Etapa EF2 (sólo DESC). REP no se abre en este trabajo salvo
que una estrategia gane DESC con claridad (GANA_DESC de abajo), y entonces sólo para esa.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cripto-interdia-20261212`, desde `foundation/f0b-compatibility-probe` (767f6e04).
Pedido: Nico, 2026-12-12 04:49 — «Seguí cripto interdia», después de CRIPTO_INTRADIA_20261212 (PR 229, sin GANA_DESC). Las
decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11).
Definición congelada: `tools/kaggle_cripto_interdia.py` (VERSION `cripto_interdia_20261212_v1`), committeado con este pre-registro.
Declarado sin haber visto ningún resultado de estas siete en DESC.
No toca el bloque final de cripto (`ACTA_TERMINAL.md`): CRIPTO_COMBO sigue igual.

## Justificación económica
Lo que ya funciona en cripto diario es transversal y de flujo (XSMOM 21 días, CM4, OFI1: el combo CRIPTO_COMBO). Lo que no funcionó a
varios días: carry de funding y reversión por shock de funding (`F-CRIPTO-FUNDING-CARRY-PIT`, NO_REPETIR: no se repite acá), OI y
posicionamiento (SIN_FACTOR). Este lote busca mecanismos por moneda y por evento, ortogonales al combo, donde el bruto de varios días
sea grande frente a ~15 pb de costo:
1. Liquidez forzada a escala diaria (cascadas de liquidaciones; Brunnermeier y Pedersen 2009): D1 compra caídas diarias de más de 2,5
   desvíos. Es la versión diaria de S3 de CRIPTO_INTRADIA, la única que pasó la compuerta de costo a 1 h (bruto 44 contra 14 pb).
2. Continuación tras euforia: en CRIPTO_INTRADIA vender subidas horarias extremas perdió 35 pb bruto (la euforia sigue). D2 lo mide
   como hipótesis nueva, a escala diaria y del lado comprador; no relee S4.
3. Liquidez de fin de semana: sin mesas institucionales, los movimientos de sábado y domingo tienen menos información y revierten
   cuando vuelve el flujo del lunes (D3). Distinto del hueco de CME de la tanda 3 (ya contado): acá se mira el perpetuo mismo.
4. Compresión y ruptura diaria (D4): S8 intradía tuvo bruto real (16 pb) pero corto contra el costo; a 5 días el movimiento debería
   crecer más que el costo.
5. Difusión lenta de BTC a las alts a escala diaria (D5): S6 horaria murió por costo (bruto −7 contra 35); un día fuerte de BTC deja
   alts atrasadas que se ponen al día en 1–2 días, con cobertura de β.
6. Atención y volumen (D6): un día con volumen 3 veces el normal que cierra en su extremo muestra demanda nueva que sigue 3 días.
7. Momentum temporal semanal por moneda (D7): tres semanas seguidas en la misma dirección → sigue una semana. TSMOM es una prima
   documentada en cripto (Liu y Tsyvinski 2021); no es XSMOM (transversal) ni el Donchian 1D de BTC/ETH.

## Las siete estrategias (fijadas en `kaggle_cripto_interdia.py`)
Mercado: perpetuos USDT-M de Binance. Datos: velas diarias UTC (apertura, máximo, mínimo, cierre, volumen en USDT) y tasas de
funding liquidadas, del archivo público. Universo U(m): `UNIVERSO_PIT.csv` con rango ≤ 20 (sólo volumen de los 30 días previos al mes
y fecha de cotización), sin activos tradicionales, estables ni símbolos no ASCII; BTC siempre disponible para D5. σ20 = desvío de los
retornos logarítmicos diarios de los 20 días previos; todo lo que usa una señal se conoce al cierre del día de la señal. Entrada al
cierre del día de la señal (00:00 UTC del día siguiente), salida al cierre del día e+k. Nada mira ni queda abierto a través de un día
que no sea DESC (bloques contiguos). Una posición por moneda y estrategia a la vez. Nocional 10.000 USD por moneda.
1. D1_CAIDA_DIARIA_REV: moneda de U(m) cuyo retorno del día < −2,5 σ20 → largo 3 días.
2. D2_SUBIDA_DIARIA_CONT: retorno del día > +2,5 σ20 → largo 3 días.
3. D3_FINDE_REV: al cierre del domingo, retorno de sábado + domingo / (σ20·√2) < −1,5 → largo; > +1,5 → corto; 2 días.
4. D4_COMPRESION_RUPTURA_D: rango de los 5 días previos / cierre previo en su decil bajo de 60 días, y el cierre del día supera el
   máximo (perfora el mínimo) de esos 5 días → largo (corto) 5 días.
5. D5_ALT_REZAGO_BTC: día de BTC con |retorno| > 2 σ20 de BTC → en las 4 alts de U(m) con residuo (r − β·r_BTC, β de 60 días previos)
   más atrasado en la dirección de BTC, posición en esa dirección con β de BTC en contra, 2 días. Costo y funding de las dos patas.
6. D6_VOLUMEN_EXTREMO_CONT: volumen del día > 3 × media de 20 días previa y cierre en el 10 % alto (bajo) del rango del día → largo
   (corto) 3 días.
7. D7_RACHA_SEMANAL: al cierre del domingo, las tres últimas semanas UTC (cierre de domingo a cierre de domingo) al alza (a la baja)
   → largo (corto) 7 días.

Costo real: perfil `binance_taker` de `edgelab/cripto_simulador.py` por moneda y día: 5 pb de taker por lado + medio spread
3 × clip(√(5e7/ADV), 0,5, 4) + impacto 1e4 × 0,15 × σ20 × √(nocional/ADV), con ADV de 20 días previos (≈ 13–17 pb ida y vuelta en las
líquidas). Deslizamiento: en el medio spread y el impacto. Funding: el real liquidado mientras la posición está abierta (bruto =
precio − funding pagado). Sensibilidad informada: 20 y 40 pb ida y vuelta planos.

## Datos y frontera
- Sólo días DESC de `edgelab.holdout.a5_bloque` (39 meses, 1.147 días, 2021-01 a 2026-09). Los archivos mensuales se bajan dentro de
  Kaggle (cuenta nicobuttaro, la única con internet) y cada fila se filtra por la lista de días DESC antes de usarse; un assert corta si
  queda una fila de otro bloque. Nunca se piden meses sin días DESC, nunca se lee el dataset reservado de cripto ni filas del bloque
  final, y nada llega a la nube de Duet salvo el resumen impreso en el log.
- K68: no aplica — perpetuos sin vencimiento.

## Cómo podría refutarse
Regla de decisión por estrategia, en este orden:
1. Compuerta de costo (`ENMIENDA_PUERTA_BRUTO_DESC.md`): bruto medio por operación ≥ 2 × costo medio real. Si no → DESCARTADA_COSTO.
2. E0 por clase de activo (clase CRIPTO, como `edgelab/discovery/e0_canastas.py` y `banco_tenencia.e0`): suma mensual neta en los 39
   meses DESC (meses sin operación = 0). Económico: t de la suma mensual > 0, p de una cola ≤ 0,05. Información: placebo por corrimiento
   circular de todas las fechas de entrada (mismo k, mismas patas y pesos, corrimiento al azar entre 20 y N−20 días; 2.000 sorteos;
   las ventanas que cruzan un hueco se descartan), p = (1 + #placebo ≥ observado)/(1 + 2.000) ≤ 0,05. GANA_E0 = las dos.
3. BH q 0,10 sobre la familia de 7 con p_e0 = máx(p_info, p_neto) (las que no pasan la compuerta cuentan con p = 1).
4. GANA_DESC = compuerta ∧ GANA_E0 ∧ BH ∧ ≥ 50 % de meses activos positivos ∧ los 2 mejores meses < 60 % de la ganancia de los meses
   positivos. PISTA = pasa la compuerta y p_neto ≤ 0,20 sin llegar a GANA_DESC. Si no, NO_GANA.
Lo que sigue a una GANA_DESC: congelar con horizonte forward de 24 meses y confirmar una sola vez con REP + forward a BH q 0,08 (PR 225);
con REP leído, entra a la cartera débil del PR 221 si `elegibles` la acepta.
El conjunto queda refutado si ninguna pasa la compuerta y E0: la cripto por moneda a varios días con costo taker no agrega a lo
transversal que ya existe.

Antecedentes: `python tools/antecedentes.py` con «cripto caida diaria rebote subida continuacion fin de semana» y «cripto compresion
ruptura volumen extremo racha semanal alts rezago bitcoin». Resultado: CRIPTO_BUILDER_FLUJO (EN_SEGUIMIENTO), CRIPTO_BUILDER_FLUJO_V2
y _4H, CRIPTO_COMBO (PISTA_VIVA), F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA (SIN_FACTOR), F-LIT-MACRO-CFD (NO_REPETIR: TSMOM semanal
en CFD de Dukascopy sin fin de semana), F-GAP-Y-RUPTURA-PREVIO-M1 y F-REELS-20261108 (NO_REPETIR: rupturas intradía en índices y oro),
F-HFT-RUPTURA-RASGOS-SIN-EFECTO (NO_REPETIR). Además F-CRIPTO-FUNDING-CARRY-PIT (NO_REPETIR), por eso no hay estrategia de funding.
Cambio respecto a falla previa: el TSMOM de F-LIT-MACRO-CFD era en CFD macro sin fin de semana; D7 es en cripto, que cotiza los 7 días,
con semanas completas. Las rupturas de F-GAP-Y-RUPTURA-PREVIO-M1 y F-REELS eran intradía en índices y oro; D4 es de varios días en
cripto y exige compresión previa. Ninguna usa funding como señal (el carry quedó refutado). D1, D2 y D5 cambian de horizonte (diario)
respecto de S3, S4 y S6 de CRIPTO_INTRADIA.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, 0, (bruto − costo)/desvío, sd=1, competidoras=7, publicado=None)` con el bruto
ya achicado y sin REP: D1 (40 contra 16 pb, desvío 900, 400 operaciones) potencia 0,00, p_sel 0,70; D2 (30/16/900/400) 0,00, 0,62;
D3 (25/16/700/300) 0,00, 0,59; D4 (40/16/1.200/150) 0,00, 0,60; D5 (40/25/800/250) 0,00, 0,62; D6 (35/16/1.000/300) 0,00, 0,63;
D7 (80/16/2.000/300) 0,00, 0,71. Ninguna confirmable con lo que espero; esta corrida es la compuerta barata: si el bruto medido es
mayor, se recalcula la potencia con el bruto medido antes de pedir REP.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (fricción propia: binance_taker por moneda),
§4 (valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no hay grilla; cada estrategia tiene un umbral y una tenencia fijados acá. Se lee en espíritu de
`edgelab.research.diagnostico_grilla`: operaciones por mes, número efectivo de pruebas por la correlación de las series mensuales
netas y top-2 meses.
Frecuencia: D1 y D2 ≈ 10 operaciones por mes, D3 ≈ 8, D4 ≈ 4, D5 ≈ 6, D6 ≈ 8, D7 ≈ 8. No más porque cada umbral es el del mecanismo;
bajarlo agrega operaciones de bruto chico. Se comparan en neto por mes y meses positivos contra CRIPTO_COMBO como referencia diaria.
Pregunta 1: ¿gana? neto por operación y por mes en DESC contra cero, con la compuerta de costo primero y E0; familia CRIPTO_INTERDIA
de 7 con BH q 0,10; REP y forward son los meses no usados para elegir.
Pregunta 2: ¿de dónde? placebo de E0 (mismo patrón corrido en el tiempo: separa la señal de la exposición), placebo de dirección (el
signo invertido es el mismo número negado) y la sensibilidad a 20 y 40 pb. Reportado por estrategia.
