# VOLUMEN-REVERSION — reversión del día siguiente después de un día de volumen anormal alto, en futuros no accionarios (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. 2 pruebas. Familia nueva `VOLUMEN_REVERSION`. Etapa EF2: primera lectura del mecanismo en meses DESC de A5. REP y
HOLDOUT A5 no se tocan. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Origen: motor de hipótesis de la ronda 2 del generador (`docs/research/generador_ronda2_20261211/RONDA2.md`), tercer lote. Lecciones
  de los dos primeros: la potencia la dan los eventos por mes y los mercados, no las ventanas (SUBASTAS_TESORO, MDE80 0,85), y una señal
  semanal con rezago de publicación sobre 5 mercados no alcanza (COT_LIQUIDEZ, MDE80 0,50). Acá hay ≈ 5 eventos por mercado y mes, el
  dato es del propio mercado y no tiene rezago, y la canasta tiene 9 mercados en 4 clases.
- Fuente: Campbell, Grossman y Wang (1993), «Trading Volume and Serial Correlation in Stock Returns», QJE 108(4): los cambios de precio
  con volumen alto tienden a revertirse, porque el volumen alto marca una demanda de liquidez de operadores que no tienen información y
  quien la provee cobra con la reversión. Llorente, Michaely, Saar y Wang (2002), RFS 15(4): la reversión es fuerte donde el flujo es
  de cobertura y no de información. En futuros de materias primas, tasas y monedas buena parte del flujo grande es de cobertura y de
  rebalanceo. No traduzco la magnitud de los papers (son acciones) a desvíos: la potencia sale de la corrida.

Antecedentes: `python tools/antecedentes.py "volumen anormal reversion diaria"` y `"reversion corto plazo futuros"` → no hay familia de
volumen como señal en futuros diarios. El volumen apareció sólo como filtro: F-ATLAS-CONTEXTO-ES-FRICCION (NO_REPETIR, volumen relativo
bajo como filtro de contexto en ES), F-HFT-RUPTURA-RASGOS-SIN-EFECTO (NO_REPETIR, volumen del cluster en rupturas intradía),
F-DIA-TENDENCIA-NO-ANTICIPABLE (NO_REPETIR, predictores simples de continuación intradía). La reversión diaria sin volumen ya se midió en
oro y euro con IBS (F-IBS-ORO-EURO: ninguno nominado) y en índices es el camino de Connors, que está en forward en otro hilo; por eso
esta familia excluye los índices y controla la reversión sin condición de volumen en la pregunta 2.
Cambio respecto a falla previa: el volumen deja de ser un filtro de reglas técnicas intradía y pasa a ser la condición económica de la
señal (demanda de liquidez sin información, Campbell, Grossman y Wang); la reversión ya no es incondicional como en IBS oro y euro sino
sólo después de días con volumen anormal alto, y la reversión sin volumen y con volumen bajo quedan como controles de la pregunta 2.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§2 (sólo DESC; lector y filtro del mapa de potencia, ya calibrados en Kaggle), §4
(sin selección: 2 canastas, umbral y ventanas fijados acá, se cuentan las 2), §6 (costos canónicos de `edgelab/costos.py`, escenarios
base y adverso).
Potencia previa: mapa de potencia (`docs/research/generador_ronda2_20261211/RESULTADO_MAPA.md`, sólo DESC): Metals n efectivo 1,90,
Energy 1,96, FX 1,42, Rates 1,07. La prueba de humo con datos sintéticos da ≈ 4,4 a 6,4 eventos por mercado y mes y MDE80 ≈ 0,35
desvíos/mes en V1 y ≈ 0,32 en V2. Se publica el MDE80 mensual real. Riesgo conocido: cada evento dura una sesión y paga la fricción
completa de ida y vuelta; la corrida publica el bruto y el costo por evento para que se vea si muere por costo o por falta de efecto.
Diagnóstico de mecanismo: no aplica — no hay grilla; la regla (tercil superior del volumen anormal, una sesión, signo contrario) y las
dos canastas se fijan acá.
Frecuencia: tercil superior del volumen anormal → ≈ 1 de cada 3 sesiones válidas, ≈ 5 eventos por mercado y mes; 5 mercados en V1 y 4
en V2: ≥ 20 eventos por mes en cada canasta. Se compara en R neto por mes y meses positivos contra la exposición equivalente (largo
siempre con la misma fracción de días con posición).
K68: excluye — no usa lectores de la lista; el script excluye las sesiones con roll y la sesión que sigue a un roll (mismo filtro que el
mapa de potencia, más el volumen, que salta en el roll).
Pregunta 1: ¿gana en DESC con LECTURA-A1? Serie neta mensual de cada canasta, media > 0 con p unilateral por bootstrap de meses (10.000)
< 0,05, y BH q 0,10 sobre las 2 variantes. NO_GANA sólo si el extremo superior del IC 90 % del Sharpe anual (bootstrap estacionario de
meses, bloque 3, 5.000) queda debajo de 0,30. Sin meses de elección: DESC es el primer dato del mecanismo en el repo.
Pregunta 2: ¿de dónde? (no mata) placebo de momento = la misma señal tomada 1 y 5 sesiones válidas antes; placebo de dirección = signo
al azar por mercado y día de evento (300 sorteos); exposición equivalente = largo siempre con la misma fracción de días con posición;
reversión sin condición de volumen (si rinde igual, el volumen no agrega y es la reversión de corto plazo ya conocida); reversión después
de volumen anormal bajo (si rinde igual o más, el mecanismo no es demanda de liquidez); bruto por evento con volumen alto contra bajo,
por mercado; reparto por clase y por mercado.

## Canastas (congeladas)
- **V1, materias primas:** Metals = GC, SI, HG; Energy = CL, NG. Canasta = promedio de las clases disponibles cada día, y dentro de
  cada clase, promedio de los mercados disponibles.
- **V2, tasas y monedas:** Rates = ZN, ZB; FX = 6E, 6B. Mismo promedio.
- Índices accionarios excluidos a propósito (ver antecedentes).

## Datos
- Dataset privado `nicolasbuttaro/edgelab-nt8-m1-futuros`, M1 sin ajustar de los 9 futuros, con la columna de volumen; sólo sesiones
  DESC de A5 (filtro y verificación del mapa de potencia: una vela fuera de DESC corta la corrida; si el parquet no trae volumen, la
  corrida se corta y no se cuenta un resultado). Notebook sin internet.
- Por sesión: cierre = último M1 de la sesión, volumen = suma de los M1 de la sesión (fecha operativa); retorno cierre a cierre entre
  sesiones DESC contiguas; sin sesiones con roll ni la que le sigue. Escala: desvío de 20 días previo (causal).

## Regla (congelada)
Volumen anormal del día t = log(volumen de t) − media de log(volumen) de las 20 sesiones válidas previas. Umbral = cuantil 2/3 del
volumen anormal de las 60 sesiones válidas previas (mínimo 40), sin incluir t. Si el volumen anormal de t supera el umbral, la posición
de la sesión siguiente b (cierre de t → cierre de b) es −signo(r_t); si no, sin posición. Pago en desvíos (r / vol20 previa) menos media
fricción por pata y por unidad de cambio de posición; un hueco entre sesiones cierra la posición y cobra la salida. Dos eventos seguidos
con el mismo signo no pagan costo de nuevo.

## Costos (con fuente)
`edgelab/costos.py` (`config/costos/costos_canonicos.json`), fricción ida y vuelta en puntos, escenarios base y adverso, convertida a
desvíos con el precio y el desvío de 20 días. Los spreads de SI, HG, CL, NG, ZN y ZB son ESTIMADOS (K33): se usan dentro de
`costos.estimados_permitidos` citando este pre-registro, y el resultado lo dice.

## Justificación económica
Un día de volumen muy por encima de lo normal en un futuro de materia prima, tasa o moneda suele ser un flujo grande de cobertura,
rebalanceo o liquidación (fondos índice, productores, tesorerías), no información nueva sobre el valor. Ese flujo demanda inmediatez y
mueve el precio más de lo que justifica la información; quien toma el otro lado (formadores de mercado, especuladores de corto plazo)
cobra cuando el precio vuelve. Es una prima por proveer liquidez, existe mientras la capacidad de absorber flujo grande en un día sea
limitada, y debería ser mayor donde el flujo es menos informado (Llorente y otros), que es el caso de estos mercados frente a acciones
individuales.

## Cómo podría refutarse
Pregunta 1: media mensual neta ≤ 0, o p ≥ 0,05 / no pasa BH; NO_GANA si además el IC 90 % del Sharpe anual queda debajo de 0,30. Con
menos potencia queda NO_CONCLUYENTE, no muerta. Si la reversión sin condición de volumen, o con volumen bajo, rinde igual o más, el
volumen no es la fuente (pregunta 2). Si el bruto por evento es positivo pero el costo por evento lo supera, se reporta como fricción y
no como falta de efecto.

## Qué sigue según el resultado (decidido antes)
- GANA en DESC: se congela la canasta que pasó y se pre-registra su lectura en REP de A5 aparte (otra prueba, LECTURA-A1).
- NO_GANA con potencia: `NO_REPETIR` en FACTORES con el MDE.
- NO_CONCLUYENTE: se decide con `decidir` de LECTURA-A1 (hay prior económico); si va a forward, con e-proceso desde 2027-01 y la regla
  congelada. No se rediseña con otros umbrales, ventanas ni horizontes.
- Si muere por fricción con bruto positivo: PALANCA_DE_DISENO en FACTORES (ejecución más barata o mantener más sesiones), sin volver a
  medir en DESC.

## Corrida
Script: `python tools/kaggle_volumen_reversion_20261211.py > script.py` (texto enviado y su md5 en el resultado), notebook privado de
la cuenta nicolasbuttaro, sin internet. Contador: 2 pruebas en `VOLUMEN_REVERSION` (`tools/registro_global.py preregistrado`), antes de
correr.
