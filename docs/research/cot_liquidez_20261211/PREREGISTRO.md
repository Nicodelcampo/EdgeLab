# COT-LIQUIDEZ — prima por proveer liquidez a los especuladores, con el informe semanal de la CFTC (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. 2 pruebas. Familia nueva `COT_LIQUIDEZ`. Etapa EF2: primera lectura del mecanismo en meses DESC de A5. REP y
HOLDOUT A5 no se tocan. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Origen: motor de hipótesis de la ronda 2 del generador (`docs/research/generador_ronda2_20261211/RONDA2.md`), segundo lote. Lección
  del primero (SUBASTAS_TESORO, NO_CONCLUYENTE con MDE80 0,85): la potencia la da sumar mercados con el mismo mecanismo, no ventanas.
  Acá el mecanismo vive en todos los futuros con informe COT: 5 de commodities y 9 financieros, en 5 clases.
- Fuente: Kang, Rouwenhorst y Tang (2020), «A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets»,
  Journal of Finance 75(1): el cambio semanal de la posición neta de los especuladores predice con signo negativo el retorno de las
  semanas siguientes (los especuladores demandan liquidez y los coberturistas cobran por darla). No traduzco la magnitud del paper a
  desvíos: la potencia sale del mapa y del MDE que publica la corrida.

Antecedentes: `python tools/antecedentes.py "cot cftc posicionamiento hedgers presion de cobertura"` y `"commitments of traders
especuladores comerciales"` → no hay familia COT propia. El COT apareció sólo como filtro: F-FILTROS-CONTEXTO-SIN-FILTRO (NO_REPETIR,
percentil del COT como filtro de A20, T, R, Z-banda y RQ5) y F-SQX-CATALOGO-NO (NO_REPETIR, «COT sólo con razón económica para otros
umbrales»). F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA (SIN_FACTOR) es Binance, otro mercado y otro dato. F-FABRICA-PRIMAS-PROP-V3
(NO_REPETIR) es momentum transversal de commodities, que acá se controla en la pregunta 2 con la reversión pura.
Cambio respecto a falla previa: el COT deja de ser un filtro de reglas técnicas y pasa a ser la señal, con la razón económica que pedía
F-SQX-CATALOGO-NO (prima de liquidez de Kang, Rouwenhorst y Tang); no hay umbral ni percentil (sólo el signo del cambio semanal), y no se
filtra ninguna estrategia existente. Las colisiones que marca la memoria activa (momentum transversal, filtros de contexto) quedan como
controles de la pregunta 2.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§2 (sólo DESC; lector y filtro del mapa de potencia, ya calibrados en Kaggle), §4
(sin selección: 2 canastas fijadas acá, se cuentan las 2), §6 (costos canónicos de `edgelab/costos.py`, escenarios base y adverso).
Potencia previa: mapa de potencia (`docs/research/generador_ronda2_20261211/RESULTADO_MAPA.md`, sólo DESC): Metals n efectivo 1,90,
Energy 1,96, Equity_US 1,28, FX 1,42, Rates 1,07; con 4 eventos/mes y 0,10 desvíos, potencia 0,76 en Metals y 0,80 en Energy por clase,
0,99 con efecto en todas. La prueba de humo con datos sintéticos da MDE80 ≈ 0,43 desvíos/mes en V1 y ≈ 0,35 en V2 (≈ 16 días con
posición por mercado y mes). Se publica el MDE80 mensual real.
Diagnóstico de mecanismo: no aplica — no hay grilla; la regla (signo del cambio semanal) y las dos canastas se fijan acá.
Frecuencia: un informe por semana (≈ 3,3 rebalanceos por mes y mercado contando sólo pares de informes en DESC), ≈ 2,9 cambios de
posición por mercado y mes, 5 mercados en V1 y 9 en V2: ≥ 14 cambios por mes en cada canasta. No más porque la CFTC publica una vez
por semana. Se compara en R neto por mes y meses positivos contra la exposición equivalente (largo siempre con la misma fracción).
K68: excluye — no usa lectores de la lista; el script excluye las sesiones con roll (mismo filtro que el mapa de potencia).
Pregunta 1: ¿gana en DESC con LECTURA-A1? Serie neta mensual de cada canasta, media > 0 con p unilateral por bootstrap de meses (10.000)
< 0,05, y BH q 0,10 sobre las 2 variantes. NO_GANA sólo si el extremo superior del IC 90 % del Sharpe anual (bootstrap estacionario de
meses, bloque 3, 5.000) queda debajo de 0,30. Sin meses de elección: DESC es el primer dato del mecanismo en el repo.
Pregunta 2: ¿de dónde? (no mata) placebo de momento = la misma señal con 4 y 8 semanas más de atraso; placebo de dirección = signo al
azar por mercado e informe (300); exposición equivalente = largo siempre con la misma fracción de días con posición; reversión pura =
−signo del retorno del mercado entre los dos «as of» del informe (si rinde igual, la fuente es reversión de corto plazo y no el COT);
acuerdo entre las dos señales; reparto por clase y por mercado.

## Canastas (congeladas)
- **V1, commodities (dominio del paper):** Metals = GC, SI, HG; Energy = CL, NG. Canasta = promedio de las clases disponibles cada día,
  y dentro de cada clase, promedio de los mercados disponibles.
- **V2, financieros (extensión fuera del dominio):** Equity_US = ES, NQ, YM, RTY, EMD; FX = 6E, 6B; Rates = ZN, ZB. Mismo promedio.

## Datos
- Precios: dataset privado `nicolasbuttaro/edgelab-nt8-m1-futuros`, M1 sin ajustar de los 14 futuros, sólo sesiones DESC de A5 (filtro
  y verificación del mapa de potencia: una vela fuera de DESC corta la corrida). Cierre diario = último M1 de la sesión; retorno
  cierre a cierre entre sesiones DESC contiguas; sin sesiones con roll. Escala: desvío de 20 días previo (causal).
- COT: informe Legacy, futures only, de la CFTC (`https://www.cftc.gov/files/dea/history/deacot{año}.zip`, 2006–2026), bajado dentro
  del notebook. Metadatos verificados sin mirar posiciones (notebooks `edgelab-cot-metadatos-20261211` y `edgelab-cot-codigos-20261211`:
  1.093 informes semanales por código, 2006-01-03 a 2026-12-08). Códigos: ES 13874A, NQ 209742, YM 124603, RTY 23977A (ICE) con «as
  of» entre 2008-09-01 y 2017-08-31 y 239742 (CME) fuera de ese tramo, EMD 33874A, 6E 099741, 6B 096742, ZN 043602, ZB 020601,
  GC 088691, SI 084691, HG 085692, CL 067651, NG 023651.
- **Sólo informes cuya fecha «as of» es una sesión DESC**, y el cambio exige que el informe previo (6 a 8 días antes) también lo sea.
  Ninguna posición de semanas fuera de DESC entra en el cálculo. Se excluyen los informes con «as of» entre 2013-09-24 y 2013-11-12 y
  entre 2018-12-18 y 2019-03-05 (cierres del gobierno: se publicaron con semanas de atraso).

## Regla (congelada)
Para cada mercado y cada informe con «as of» t (martes): ΔNeto = (largos − cortos no comerciales en t) − (lo mismo en el informe previo),
sobre el interés abierto de t. Posición = −signo(ΔNeto), tomada al cierre de la primera sesión DESC con fecha ≥ t + 6 días (el informe sale
el viernes; el lunes absorbe los feriados) y mantenida hasta que entra el informe siguiente. Si no entra otro informe válido en 13 días,
sin posición. Pago diario en desvíos (r / vol20 previa) menos costo por cada cambio de posición.

## Costos (con fuente)
`edgelab/costos.py` (`config/costos/costos_canonicos.json`), fricción ida y vuelta en puntos, escenarios base y adverso; media fricción
por pata y por unidad de cambio, convertida a desvíos con el precio y el desvío de 20 días. Los spreads de EMD, ZN, ZB, SI, HG, CL y NG
son ESTIMADOS (K33): se usan dentro de `costos.estimados_permitidos` citando este pre-registro, y el resultado lo dice.

## Justificación económica
Los especuladores que cambian mucho su posición en una semana demandan inmediatez; los coberturistas (productores, usuarios,
intermediarios) toman el otro lado sólo con descuento, y el precio se mueve en contra de los especuladores y se recupera en las semanas
siguientes. Es una prima por proveer liquidez a quien la demanda, no una ineficiencia: existe mientras la capacidad de los coberturistas
de absorber flujo sea limitada. En commodities los coberturistas son naturales; en financieros (V2) la contraparte son intermediarios,
y por eso V2 es una extensión con menos prior.

## Cómo podría refutarse
Pregunta 1: media mensual neta ≤ 0, o p ≥ 0,05 / no pasa BH; NO_GANA si además el IC 90 % del Sharpe anual queda debajo de 0,30. Con
menos potencia queda NO_CONCLUYENTE, no muerta. Si rinde igual con 4 u 8 semanas más de atraso, o igual que la reversión pura, o igual
que largo siempre, el «de dónde» no es el flujo de los especuladores (pregunta 2, se reporta).

## Qué sigue según el resultado (decidido antes)
- GANA en DESC: se congela la canasta que pasó y se pre-registra su lectura en REP de A5 aparte (otra prueba, LECTURA-A1).
- NO_GANA con potencia: `NO_REPETIR` en FACTORES con el MDE.
- NO_CONCLUYENTE: forward con e-proceso desde 2027-01 (el COT es público y semanal: el forward es barato) o pre-muestra 2006–2007 fuera
  de A5 no existe para estos precios; no se rediseña con más ventanas ni umbrales.

## Corrida
Script: `python tools/kaggle_cot_liquidez_20261211.py > script.py` (texto enviado y su md5 en el resultado), notebook privado de la
cuenta nicolasbuttaro, con internet sólo para bajar el COT de cftc.gov. Contador: 2 pruebas en `COT_LIQUIDEZ`
(`tools/registro_global.py preregistrado`), antes de correr.
