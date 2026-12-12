# CARRY-FUTUROS — signo del carry de la curva de futuros, en 14 mercados y 5 clases (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. 1 prueba. Familia nueva `CARRY_FUTUROS`. Etapa EF2: primera lectura del mecanismo en meses DESC de A5. REP y
HOLDOUT A5 no se tocan. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Origen: motor de hipótesis de la ronda 2 del generador (`docs/research/generador_ronda2_20261211/RONDA2.md`), quinto lote. Lecciones
  de los lotes 1 a 4: la potencia la dan los meses con posición y los mercados (COT), y el bruto tiene que pagar con holgura el costo
  (volumen anormal). El carry tiene posición todos los días en 14 mercados y rota una vez por mes: es la candidata de más meses
  útiles y menos costo de la ronda. Cumple además el «Siguiente» de F-MACRO-CTA-VRP-20Y («1 frente ortogonal de 20 años: carry de
  commodities y bonos»).
- Fuente: Koijen, Moskowitz, Pedersen y Vrugt (2018), «Carry», Journal of Financial Economics 127(2), 197–225. Carry de un futuro =
  su retorno si el precio contado no cambia, (S − F)/F. Tabla 6, versión temporal (largo si el carry es positivo, corto si es
  negativo; referencia 0), Sharpe anual: acciones 0,41, commodities 0,40, monedas 0,78, bonos a 10 años 0,65; factor global 0,93
  (muestras hasta 2012). Se lee del texto del manuscrito aceptado (repositorio de CBS), no de memoria.

Antecedentes: `python tools/antecedentes.py "carry roll yield futuros contango backwardation"` → no hay familia de carry de futuros.
Lo más cercano: MVC3 de F-MACRO-CTA-VRP-20Y (carry de tasas por rendimiento real en ETF, DR Sh −0,30, excluido) y
CRIPTO_FUNDING_CARRY (NO_REPETIR, funding de perpetuos de Binance: otro mercado y otro dato). MVC1 (tendencia multi-horizonte sin
acciones) sobrevive; por eso la pregunta 2 controla por tendencia de 12 meses.
Cambio respecto a falla previa: MVC3 medía el carry de una sola clase con un dato externo (rendimiento real de bonos) sobre ETF; acá el
carry sale de la propia curva de cada futuro (el salto del empalme de contratos) y se suma en 5 clases, que es donde el paper encuentra
la ventaja diversificada. No hay umbral: sólo el signo.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§2 (sólo DESC; lector y filtro del mapa de potencia, ya calibrados en Kaggle), §4
(sin selección: una sola regla y una sola canasta, fijadas acá), §6 (costos canónicos de `edgelab/costos.py`, escenarios base y adverso).
Potencia previa: puertas del asignador, sin mirar desenlaces (tabla abajo). Efecto publicado = promedio de las cuatro clases de la
tabla 6, Sharpe anual 0,56 (más bajo que el factor global 0,93, porque el carry del empalme es más ruidoso que la curva entera).
Con 130 meses DESC: t esperado 0,56 × √(130/12) = 1,84, potencia 0,58 a α 0,05 y 0,31 al nivel de confirmación 0,01. Con el
encogimiento de McLean y Pontiff (−58 % tras publicarse, aviso del PR 217) el Sharpe esperado es 0,24 y la potencia 0,19: la candidata
pasa a VALOR_ESPERADO (MDE-A1: la potencia clasifica, no descarta). Costo: ≈ 0,7 idas y vueltas por mercado y mes (cambios de signo
más entradas y salidas por los cortes entre tramos DESC) × ≈ 0,03 desvíos = 0,02 desvíos/mes, contra un bruto esperado de ≈ 0,3 a
0,4 desvíos por mercado y mes: lo paga más de 10 veces. Se publica el MDE80 mensual real.
Diagnóstico de mecanismo: no aplica — no hay grilla; la señal (signo del último salto de roll), la vigencia, la canasta y el
rebalanceo se fijan acá.
Frecuencia: un rebalanceo por mes y mercado (≈ 0,2 cambios de signo por mercado y mes, declarado sin mirar), 14 mercados con posición
casi todos los días con señal vigente. Se compara en R neto por mes y meses positivos contra la exposición equivalente (largo siempre
en los mismos mercados).
K68: excluye — usa el lector del mapa de potencia y excluye del retorno las sesiones con roll y la que les sigue; el salto de roll se
usa sólo como señal (nunca entra en un retorno).
Pregunta 1: ¿gana en DESC con LECTURA-A1? Serie neta mensual de la canasta (meses DESC con posición), media > 0 con p unilateral por
bootstrap de meses (10.000) < 0,05 (una sola prueba). NO_GANA sólo si el extremo superior del IC 90 % del Sharpe anual (bootstrap
estacionario de meses, bloque 3, 5.000) queda debajo de 0,30. Sin meses de elección: DESC es el primer dato del mecanismo en el repo.
Pregunta 2: ¿de dónde? (no mata) exposición equivalente = largo siempre en los mismos mercados y días (si rinde igual, es prima de
riesgo de las clases y no carry); placebo de signo = el signo de cada roll sorteado (300); tendencia = signo de la suma de retornos
normalizados de los 250 días válidos previos, misma canasta y rebalanceo, su media, la correlación mensual con el carry y el acuerdo
de signos; dosis = sólo los mercados cuyo carry anualizado supera la mediana del mes; reparto por clase y por mercado; fracción de
meses con señal, de largos y de rolls detectados.

## Puertas del asignador (calculadas antes de correr)
| candidata | Sharpe anual esperado | β a 0,05 | π | FDR | bruto/mes por mercado | costo/mes por mercado | decisión |
|---|---|---|---|---|---|---|---|
| CARRY_FUTUROS_A1, efecto publicado | 0,56 | 0,58 | 0,100 | 0,44 | ≈ 0,35 | ≈ 0,02 | CORRER |
| la misma con el encogimiento de McLean y Pontiff | 0,24 | 0,19 | 0,100 | 0,70 | ≈ 0,15 | ≈ 0,02 | VALOR_ESPERADO |

Decisión: se corre la prueba registrada (una sola). Con el efecto encogido queda en la ruta de la cartera de ventajas débiles; con el
publicado, en la de confirmación. Lo decide el resultado, no se rediseña.

## Canasta (congelada)
Equity_US = ES, NQ, YM, RTY, EMD; FX = 6E, 6B; Rates = ZN, ZB; Metals = GC, SI, HG; Energy = CL, NG. Canasta = promedio de las
clases con posición cada día, y dentro de cada clase, promedio de los mercados con posición (como COT_LIQUIDEZ).

## Datos
- Dataset privado `nicolasbuttaro/edgelab-nt8-m1-futuros`, M1 sin ajustar de los 14 futuros; sólo sesiones DESC de A5 (filtro y
  verificación del mapa de potencia: una vela fuera de DESC corta la corrida). Notebook sin internet.
- Por sesión: cierre = último M1 de la sesión (fecha operativa); retorno cierre a cierre entre sesiones DESC contiguas; sin sesiones con
  roll ni la que les sigue. Escala: desvío de 20 días previo (causal).
- Rolls: la detección de `roll_nt8` (pausa anómala en la ventana de calendario del producto, o reapertura de fin de semana con salto
  ≥ 4 medianas), con la pausa limitada a < 96 h para que un corte entre tramos DESC nunca cuente como roll; uno por mes y mercado, el
  de mayor |salto|. Un roll que cae en un mes que no es DESC no se ve: la señal queda vieja y, pasada su vigencia, el mercado no tiene
  posición.

## Regla (congelada)
- Carry del roll = −salto / cierre previo (salto = apertura del contrato nuevo − cierre del viejo): positivo si el contrato siguiente
  es más barato (backwardation), negativo si es más caro (contango). Incluye el movimiento de la pausa del empalme (≥ 4 h, o el fin de
  semana): es ruido que juega en contra de la señal, no a favor.
- Para cada mes DESC m y mercado: señal = signo del carry del último roll detectado con fecha anterior a la primera sesión DESC de m,
  si tiene a lo sumo 140 días (trimestrales: índices, monedas y bonos), 105 (GC, SI, HG) o 50 (CL, NG); si no, 0.
- Posición = señal todo el mes (largo +1, corto −1, en desvíos: r / vol20 previa). Pago neto = posición × retorno normalizado − media
  fricción por pata y por unidad de cambio de posición; un hueco entre sesiones cierra la posición y cobra la salida (como
  ANUNCIOS_MACRO).
- Mensual = suma de la canasta diaria por mes DESC; un mes DESC sin ningún mercado con posición vale 0.

## Costos (con fuente)
`edgelab/costos.py` (`config/costos/costos_canonicos.json`), fricción ida y vuelta en puntos, escenarios base y adverso, convertida a
desvíos con el precio y el desvío de 20 días. Los spreads que el archivo marca como ESTIMADOS (K33) se usan dentro de
`costos.estimados_permitidos` citando este pre-registro, igual que COT_LIQUIDEZ, y el resultado lo dice.

## Justificación económica
El carry es lo que paga un futuro si nada cambia: en commodities, la prima por almacenar o por la escasez del contado (backwardation
cuando el inventario es bajo); en índices, la tasa menos el dividendo; en monedas, la diferencia de tasas; en bonos, el cupón menos el
costo de financiarse. Quien da ese carry (el coberturista que vende futuro barato, el que se endeuda en la moneda de tasa baja) paga
por trasladar un riesgo que no quiere tener, y el carry alto suele coincidir con estados malos de la economía (Koijen y otros: las
pérdidas del factor se concentran en recesiones de liquidez). Existe mientras alguien pague por cubrirse o por financiarse barato.

## Cómo podría refutarse
Pregunta 1: media mensual neta ≤ 0, o p ≥ 0,05; NO_GANA si además el IC 90 % del Sharpe anual queda debajo de 0,30. Con menos potencia
queda NO_CONCLUYENTE, no muerta. Si el largo siempre rinde igual, es prima de riesgo de las clases; si el signo al azar rinde igual, no
es el carry; si la tendencia de 12 meses rinde igual y acuerda en casi todos los signos, es tendencia (pregunta 2).

## Qué sigue según el resultado (decidido antes)
- GANA en DESC: se pre-registra su lectura en REP de A5 aparte (otra prueba, LECTURA-A1), con la canasta y la regla congeladas, y su
  potencia se planea al congelar (MDE-A1: CONFIRMABLE o SOLO_VALOR_ESPERADO).
- NO_GANA con potencia: `NO_REPETIR` en FACTORES con el MDE.
- NO_CONCLUYENTE: `decidir` de LECTURA-A1 (hay prior económico) y, si la media es positiva, candidata a la cartera de ventajas débiles
  (la decide su hilo, no este). No se rediseña con otras vigencias, mercados ni rebalanceos.

## Corrida
Script: `python tools/kaggle_carry_futuros_20261212.py > script.py` (texto enviado y su md5 en el resultado), notebook privado de la
cuenta nicolasbuttaro, sin internet. Contador: 1 prueba en `CARRY_FUTUROS` (`tools/registro_global.py preregistrado`), antes de correr.
