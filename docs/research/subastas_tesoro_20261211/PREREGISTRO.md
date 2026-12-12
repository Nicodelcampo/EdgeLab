# SUBASTAS-TESORO — ciclo de subastas de notas y bonos del Tesoro en ZN y ZB (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. 2 pruebas. Familia nueva `SUBASTAS_TESORO`. Etapa EF2: primera lectura del mecanismo en meses DESC de A5 (nadie
miró este mecanismo en ningún dato del repo). REP y HOLDOUT A5 no se tocan. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Origen: motor de hipótesis de la ronda 2 del generador (`docs/research/generador_ronda2_20261211/RONDA2.md`, acción 8): mecanismo
  económico de la literatura, frecuencia ≥ 4 eventos por mes, en una clase (Rates) que el registro casi no exploró.
- Fuente: Lou, Yan y Zhang (2013), «Anticipated and Repeated Shocks in Liquid Markets», Review of Financial Studies 26(8): los precios de
  los Tesoros caen en los días previos a cada subasta, aunque la fecha y el monto se anuncian antes, y se recuperan después.

Antecedentes: `python tools/antecedentes.py "subastas del Tesoro notas bonos ZN ZB concesion previa a la subasta"` → ninguna familia
de subastas; lo más cercano es fin de mes de Tesoros (`TESOROS_FIN_DE_MES`, F-FIN-DE-MES-TESOROS-TRES-SENALES, PISTA_VIVA), que comparte
días con las subastas de 2, 5 y 7 años: se controla en la pregunta 2. Ningún NO_REPETIR aplica (F-MOTOR-MINI-BUILDER-NO-TRANSFIERE es otro
motor en ZB, sin mecanismo de calendario).
Cambio respecto a falla previa: no hereda ninguna regla refutada. Las colisiones que marca la memoria activa (Mini-Builder en ZB y su
grilla, momentum de fin de sesión M1, picos defendidos en ES) son reglas técnicas intradía de precio; acá la señal es el calendario
público de emisión del Tesoro, de días a semanas, sin parámetros de precio, y el costo pesa poco frente al desvío diario.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§2 (sólo DESC; cadena de datos del mapa de potencia ya calibrada en Kaggle), §4 (sin
selección: las 2 variantes salen del paper y se cuentan las 2), §6 (costos con fuente, escenario adverso).
Potencia previa: mapa de potencia (`docs/research/generador_ronda2_20261211/RESULTADO_MAPA.md`, Rates, sólo DESC): a 20 eventos/mes y
0,05 desvíos por día la potencia es 0,72; a 0,10 es 1,00. Lou y otros miden una concesión de 9 a 18 pb del precio repartida en ≈ 5 días
(≈ 0,05–0,10 desvíos diarios de ZN por día). V1 tiene ≈ 12 días con posición por mes y V2 ≈ 5 (contado sobre el calendario, sin
precios) → potencia esperada ≈ 0,5–0,9 a 0,05. Se publica el MDE80 mensual.
Diagnóstico de mecanismo: no aplica — no hay grilla; las 2 variantes y sus ventanas salen del paper y se fijan acá.
Frecuencia: V1 ≈ 12 días con posición y ≈ 6 cambios por mes; V2 ≈ 5 días y ≈ 4 cambios. No más porque el mecanismo vive en el
calendario de subastas (≈ 5,6 subastas nominales por mes). Se compara en R neto por mes y meses positivos contra la exposición
equivalente (corto siempre, con la misma fracción de días).
K68: excluye — no usa lectores de la lista; el script excluye las sesiones con roll (mismo filtro que el mapa de potencia).
Pregunta 1: ¿gana en DESC con LECTURA-A1? Serie neta mensual de la canasta ZN+ZB (promedio de los dos), media > 0 con p unilateral por
bootstrap de meses (10.000) < 0,05, y BH q 0,10 sobre las 2 variantes. Sin meses de elección: DESC es el primer dato del mecanismo.
Pregunta 2: ¿de dónde? (no mata) placebo de momento = calendario corrido ±10 hábiles, mismo lado; placebo de dirección = signo al azar
por tramo de posición (500); exposición equivalente = corto siempre escalado a la misma fracción de días; control de fin de mes = la
serie sin los últimos 3 hábiles de cada mes; reparto por mercado (ZN, ZB).

## Datos y calendario
- Precios: dataset privado `nicolasbuttaro/edgelab-nt8-m1-futuros`, ZN y ZB M1 sin ajustar, sólo sesiones DESC de A5 (filtro y
  verificación del mapa de potencia: una vela fuera de DESC corta la corrida). Cierre diario = último M1 de la sesión CME; retorno
  cierre a cierre entre sesiones DESC contiguas; se excluyen las sesiones con roll. Escala: desvío de 20 días previo (causal).
- Calendario: `subastas_tesoro.csv` (sha256 `7cc78a536cd348fc44a7394de2fb3a90b1c15113e7be1fa7d607a32636762eae` con fin de línea LF; el texto que imprimió Kaggle, con CRLF, tiene `6085e7bd2425b11caf811244765edea5e6efe1e85419bb00b9cd1888fbab8af9`), bajado de la API pública de fiscaldata.treasury.gov (auctions_query) en un
  notebook de Kaggle sin precios (`nicolasbuttaro/edgelab-calendario-subastas-20261211`). Se usan las subastas de notas y bonos
  nominales (sin TIPS ni FRN), incluidas reaperturas. Las fechas se conocen antes de cada subasta (el Tesoro las anuncia).

## Regla (congelada)
Para cada sesión d (h = días hábiles, lunes a viernes):
- **V1, ciclo completo:** corto si hay una subasta en [d, d+4] h y ninguna en [d−4, d−1] h; largo si hay una en [d−4, d−1] h y ninguna
  en [d, d+4] h; sin posición si hay ambas o ninguna.
- **V2, sólo concesión:** corto si hay una subasta en [d, d+2] h y ninguna en [d−3, d−1] h; si no, sin posición.
- Posición tomada al cierre de d−1 y medida hasta el cierre de d. Canasta: promedio de ZN y ZB en desvíos.

## Costos (con fuente)
CME, especificación de contratos: tick ZN 1/64 de punto (15,625 USD), ZB 1/32 (31,25 USD); 1 punto = 1.000 USD. Comisión 2,5 USD por
lado y contrato (tarifa minorista típica de NinjaTrader). Base: medio tick + comisión por cambio de posición; adverso: 1,5 ticks +
comisión. Costo convertido a desvíos con el precio y el desvío de 20 días.

## Justificación económica
Los dealers primarios tienen que absorber cada emisión y su capacidad de riesgo es limitada; los inversores finales no llegan a tiempo
(capital poco móvil). El precio cae antes de la subasta para compensar a quien carga el inventario y se recupera cuando el papel se
distribuye. Es un costo de emisión pagado a quien provee liquidez: una prima, no una ineficiencia que se arbitra sola.

## Cómo podría refutarse
Pregunta 1: media mensual neta ≤ 0, o p ≥ 0,05 / no pasa BH. Con MDE80 > efecto esperado queda NO_CONCLUYENTE (forward o pre-muestra),
no muerta. Si gana sólo por los días de fin de mes, o igual que el calendario corrido, o igual que corto siempre, el «de dónde» no es la
subasta (pregunta 2, se reporta).

## Qué sigue según el resultado (decidido antes)
- GANA en DESC: se congela la variante que pasó y se pre-registra su lectura en REP de A5 aparte (otra prueba, LECTURA-A1).
- NO_GANA con potencia: `NO_REPETIR` en FACTORES con el MDE.
- NO_CONCLUYENTE: forward con e-proceso desde 2027-01 o pre-muestra 2002–2007 si hay datos.

## Corrida
Script: `python tools/kaggle_subastas_tesoro_20261211.py > script.py` (texto enviado y su md5 en el resultado), notebook privado de la
cuenta nicolasbuttaro, sin internet. Contador: 2 pruebas en `SUBASTAS_TESORO` (`tools/registro_global.py preregistrado`), antes de correr.
