# Cripto intradía: 9 estrategias sobre los mecanismos que ya midieron bruto en nuestros datos — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 9 pruebas nuevas, familia nueva `CRIPTO_INTRADIA`. Etapa EF2 (sólo DESC). REP no se abre en este trabajo: se
pide aparte y sólo para las que pasen la compuerta de costo y la regla de abajo.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cripto-intradia-20261212`, sobre la rama del PR 224 (para no romper la cadena del registro global).
Pedido: Nico, 2026-12-12 03:40–03:56 — «probá estrategias seleccionando la mejor materia prima», «Basate en lo que ya funciona bien» y
«También otras que no sean ibs, intradia en lo posible. También profundiza en cripto que es lo más sólido. Quizás encontrás nuevas
estrategias». Las decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11).
Definición congelada: `tools/kaggle_cripto_intradia.py` (VERSION `cripto_intradia_20261212_v1`), committeado con este pre-registro.
Declarado sin haber visto ningún resultado de estas nueve en DESC. Las 3 pruebas cripto de la tanda 3 (hueco de CME y listados
nuevos, `PREREGISTRO_T3.md`) ya están contadas y no se repiten acá.
No toca el bloque final de cripto (`ACTA_TERMINAL.md`): CRIPTO_COMBO sigue igual, con sus pesos, perfiles, universo y costos.

## Justificación económica
En cripto lo que funciona en nuestros datos es el flujo: el flujo agresor taker (OFI1, DESC Sharpe 0,96, REP 0,77) y la eficiencia de
flujo con actividad creciente (CM4, DESC 1,40, t 2,52), los dos transversales y diarios, y su versión a 4 h (H4_ENS). Lo que no
funcionó: el carry de funding (bruto medido 0,05 contra 0,35 publicado), la reversión residual a 5 días, Amihud, OI y el Donchian
literal en BTC/ETH (muere por costo). Por eso las nueve estrategias se apoyan en flujo y en presión de liquidez de corto plazo, que es
donde el costo intradía puede quedar chico frente al bruto, y cada una declara el bruto que espera ya achicado.
1. Mismo mecanismo medido, horizonte intradía: S1 y S2 llevan OFI1 y CM4 a 8 h y 4 h. Si el flujo informa a 21 días, una parte debería
   verse en el día; el riesgo es que el giro coma el bruto.
2. Liquidez forzada (Brunnermeier y Pedersen 2009; en cripto, cascadas de liquidaciones de perpetuos): S3 compra caídas horarias de
   más de 4 desvíos con volumen 3 veces el normal, S4 vende el espejo. Las ventas forzadas pagan un premio que revierte en horas.
3. Presión de la liquidación de funding (sin carry de días): S5 toma el lado que cobra en las 3 h alrededor de la liquidación cuando la
   tasa previa es extrema. No es el carry refutado: no sostiene la posición días ni ordena por tasa, mide si el precio se mueve contra
   los que pagan antes de cobrar.
4. Difusión lenta de información de BTC a las alts (lead-lag documentado en cripto): S6 compra las alts más atrasadas tras una hora de
   BTC de más de 1,5 %, cubiertas con beta.
5. Ruptura de rango con participación: S7 (rango asiático de BTC/ETH), S8 (compresión de 14 días en alts) y S9 (flujo agresor de 4 h
   extremo en BTC/ETH, la versión temporal de OFI).

## Las nueve estrategias (fijadas en `kaggle_cripto_intradia.py`)
Mercado: perpetuos USDT-M de Binance. Datos: velas de 1 h (precio, volumen en USDT, cantidad de operaciones, volumen taker comprador) y
tasas de funding liquidadas, del archivo público. Universo U(m): `UNIVERSO_PIT.csv` con rango ≤ 20 (sólo volumen de los 30 días previos
al mes y fecha de cotización, nunca retornos), sin activos tradicionales, estables ni símbolos no ASCII. BTC y ETH siempre disponibles
para S6, S7 y S9. Entrada al cierre de la vela que da la señal, salida al cierre de la vela indicada; nada mira ni queda abierto a
través de un día que no sea DESC (bloques contiguos). Una posición por moneda y estrategia a la vez.
1. S1_XS_FLUJO_TAKER_8H: a las 00, 08 y 16 UTC, señal = volumen taker comprador / volumen total de las últimas 24 h − 0,5. Largo en las
   4 más altas y corto en las 4 más bajas de U(m) (pesos ±0,25), 8 h. Costo por cambio de peso.
2. S2_XS_EFICIENCIA_4H: cada 4 h, señal = (C − C₋₂₄)/Σ|ΔC| de 24 h × log(operaciones de 24 h / promedio diario de 7 días). Largo 4 más
   altas, corto 4 más bajas, 4 h.
3. S3_LIQUIDACION_REBOTE: moneda de U(m) cuya vela de 1 h cae más de 4 desvíos (desvío de las 72 h previas) con volumen > 3 × la media
   de 72 h previas → compra, sale a las 6 h. Sin stop.
4. S4_EUFORIA_FADE: el espejo (sube > 4 desvíos con el mismo volumen) → vende, 6 h. Sin stop.
5. S5_FUNDING_HORA: en cada liquidación T de una moneda de U(m), si la tasa liquidada anterior es > +0,05 % → corto de T−2 h a T+1 h;
   si es < −0,05 % → largo. Cobra la tasa de T.
6. S6_BTC_LIDERA_ALTS: vela de BTC con |retorno| > 1,5 % → en las 4 alts de U(m) con residuo (r − β·r_BTC, β de 72 h previas) más
   atrasado en la dirección de BTC, posición en esa dirección con β de BTC en contra, 2 h. Costo y funding de las dos patas.
7. S7_RUPTURA_ASIA_MAYORES: BTC y ETH; rango = máximo y mínimo de 00:00–07:59 UTC. Primera vela entre 08 y 16 UTC que cierra fuera →
   entra en esa dirección; sale al cierre de las 24:00 UTC o en la primera vela que cierre del otro lado del medio del rango (stop).
   Una por moneda y día.
8. S8_COMPRESION_RUPTURA: moneda de U(m) cuyo rango de 24 h (relativo al precio) estaba en su decil bajo de los 14 días previos y cierra
   sobre el máximo (bajo el mínimo) de las 24 h previas → largo (corto), 12 h.
9. S9_OFI_TS_MAYORES: BTC y ETH; proporción taker compradora de 4 h con z > 2 contra los 7 días previos → largo 4 h; z < −2 → corto.

Costo real: perfil `binance_taker` de `edgelab/cripto_simulador.py` por moneda y momento: 5 pb de taker por lado + medio spread
3 × clip(√(5e7/ADV), 0,5, 4) + impacto 1e4 × 0,15 × σ_diaria × √(nocional/ADV), con ADV y σ de los días DESC previos del bloque;
nocional 10.000 USD por operación de evento y 2.500 por pata en S1/S2 (≈ 13–16 pb ida y vuelta en las líquidas). Deslizamiento: está en
el medio spread y el impacto. Funding: el real liquidado mientras la posición está abierta. Sensibilidad informada: 20 y 40 pb ida y
vuelta planos.

## Datos y frontera
- Sólo días DESC de `edgelab.holdout.a5_bloque` (39 meses, 1.147 días, 2021-01 a 2026-09). Los archivos mensuales se bajan dentro de
  Kaggle (cuenta nicobuttaro, la única con internet) y cada fila se filtra por la lista de días DESC antes de usarse; un assert corta si
  queda una fila de otro bloque. Nunca se piden meses sin días DESC, nunca se lee el dataset reservado de cripto ni filas del bloque
  final, y nada con meses reservados llega a la nube de Duet: la salida es un resumen impreso en el log.
- K68: no aplica — perpetuos sin vencimiento.

## Cómo podría refutarse
Regla de decisión por estrategia, en este orden:
1. Compuerta de costo (`ENMIENDA_PUERTA_BRUTO_DESC.md`): bruto medio por operación (precio + funding cobrado) ≥ 2 × costo medio real.
   Si no pasa → DESCARTADA_COSTO, sin gastar REP.
2. Si pasa: GANA_DESC si el neto medio > 0 con t ≥ 2,0 sobre la serie diaria neta, ≥ 50 % de meses positivos y los 2 mejores meses
   < 60 % de la ganancia de los meses positivos. PISTA si 1,0 ≤ t < 2,0 con lo demás igual. Si no, NO_GANA.
3. Familia de 9 con BH q 0,10 sobre los p de una cola (descriptiva) y número efectivo de pruebas por la correlación de las series
   diarias netas.
Lo que sigue a una GANA_DESC (no se hace en este trabajo): congelar con horizonte forward de 24 meses y confirmar una sola vez con REP +
forward a BH q 0,08 (PR 225); con REP leído, entra a la cartera débil del PR 221 si `elegibles` la acepta.
El conjunto queda refutado si ninguna pasa la compuerta: el intradía cripto con costo taker no tiene bruto suficiente en estos
mecanismos y el flujo queda sólo en los horizontes diario y 4 h que ya existen.

Antecedentes: `python tools/antecedentes.py` con «cripto intradia liquidacion rebote flujo taker horario funding» y «bitcoin adelanta
alts lead lag ruptura rango asia». Resultado: CRIPTO_BUILDER_FLUJO (EN_SEGUIMIENTO, casi CM4), F-CRIPTO-OFI-TAKER-PIT y
F-CRIPTO-XSMOM-STAG5D-EX-TRADFI (PISTA_VIVA), F-CRIPTO-FUNDING-CARRY-PIT (NO_REPETIR), F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA
(SIN_FACTOR), F-ASIA-NQ-NOCHE-MOVIDA y F-REELS-20261108 (NO_REPETIR: ORB directo y filtros de noche en NQ/oro), F-HFT-RUPTURA-RASGOS-
SIN-EFECTO (NO_REPETIR) y F-DONCH-CRIPTO-M1 (EN_SEGUIMIENTO: Donchian literal en BTC/ETH muere por costo).
Cambio respecto a falla previa: el carry de funding refutado sostenía posiciones días ordenadas por tasa; S5 sólo mira 3 h alrededor de
la liquidación con tasa extrema y se decide por la compuerta con el bruto medido. La ruptura de S7 no es el ORB de NQ ni de oro de
F-REELS: es BTC/ETH en un mercado de 24 h, con stop en el medio del rango y salida el mismo día; el Donchian de F-DONCH-CRIPTO-M1 era
de 20 barras sin rango horario. Los rasgos de F-HFT-RUPTURA-RASGOS-SIN-EFECTO no se usan. El builder de flujo diario no se repite:
S1/S2 cambian el horizonte a 8 h y 4 h.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, (bruto − costo)/desvío, sd=1, competidoras=9, publicado=None)` con el bruto
ya achicado: S1 (2,5 pb contra 5; 3.100 períodos) β 0,00; S2 (2 contra 8) 0,00; S3 (40 contra 25, desvío 450, 400 operaciones) 0,02;
S4 (25 contra 25) 0,01; S5 (6 contra 15) 0,00; S6 (15 contra 30) 0,00; S7 (15 contra 13) 0,01; S8 (30 contra 22) 0,01; S9 (10 contra 13)
0,00. Ninguna confirmable con lo que espero; esta corrida es la compuerta barata: si el bruto medido es mayor que el esperado, se
recalcula la potencia con el bruto medido antes de pedir REP.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (fricción propia: perfil binance_taker por
moneda), §4 (valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no hay grilla; cada estrategia tiene un solo umbral fijado acá. Se lee con
`edgelab.research.diagnostico_grilla` en espíritu: operaciones por mes, número efectivo de pruebas por la correlación de las series
diarias y si el resultado depende de uno o dos meses (top-2).
Frecuencia: S1 ≈ 80 rebalanceos por mes, S2 ≈ 160, S3 y S4 ≈ 10 operaciones por mes, S5 ≈ 20, S6 ≈ 15, S7 ≈ 30, S8 ≈ 20, S9 ≈ 10.
No más porque cada umbral es el del mecanismo y bajarlo sube el costo por unidad de bruto. Se comparan en neto por mes y meses
positivos contra S2, la más frecuente, y contra CRIPTO_COMBO como referencia diaria.
Pregunta 1: ¿gana? neto por operación y por mes de cada estrategia en DESC contra cero, con la compuerta de costo primero; familia
CRIPTO_INTRADIA de 9 con BH q 0,10 descriptiva; REP y forward son los meses no usados para elegir.
Pregunta 2: ¿de dónde? placebo de dirección (el signo invertido es el mismo número negado), placebo de momento (misma moneda, misma hora
del día, mismo bloque, horas sin señal, mismo lado y tenencia, 20 sorteos) y, en S1/S2, orden al azar con el mismo universo y hora.
Reportado por estrategia; no mata.
