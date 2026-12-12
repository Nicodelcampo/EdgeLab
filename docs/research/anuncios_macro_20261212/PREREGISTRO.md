# ANUNCIOS-MACRO — prima de los días de CPI, PPI y empleo en índices de EE. UU. (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. 1 prueba. Familia nueva `ANUNCIOS_MACRO`. Etapa EF2: primera lectura del mecanismo en meses DESC de A5. REP y
HOLDOUT A5 no se tocan. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Origen: motor de hipótesis de la ronda 2 del generador (`docs/research/generador_ronda2_20261211/RONDA2.md`), cuarto lote, el primero
  que pasa por las dos puertas del asignador antes de gastar la prueba (`edgelab/generador_prior/presupuesto.py`: costo y potencia).
  Lecciones de los tres lotes anteriores: la potencia la dan los eventos por mes y los mercados (subastas, COT), y el bruto por evento
  tiene que pagar dos veces el costo ida y vuelta (volumen anormal).
- Fuente: Savor y Wilson (2013), «How Much Do Investors Care About Macroeconomic Risk? Evidence from Scheduled Economic
  Announcements», JFQA 48(2): el exceso de rendimiento de las acciones en días de anuncio programado de inflación, empleo y FOMC es
  ≈ 11 pb contra ≈ 1 pb los demás días (1958–2009). Ai y Bansal (2018), «Risk Preferences and the Macroeconomic Announcement Premium»,
  Econometrica 86(4): la prima existe porque el anuncio resuelve incertidumbre macro que el inversor con aversión a esa incertidumbre
  paga por no cargar. Con un desvío diario de ≈ 1,1 % en ES, 11 pb son ≈ 0,10 desvíos por evento.

Antecedentes: `python tools/antecedentes.py "dias de anuncio macro CPI NFP prima"` y `"announcement day premium indices"` → no hay
familia de prima diaria por anuncio. El FOMC ya está medido por su lado (F-M1-RELVAL-EVENTOS-20Y, PRE_FOMC en PISTA_VIVA y forward), por
eso esta familia EXCLUYE los días de decisión FOMC. Lo macro que hay en el libro es intradía de corto plazo alrededor del dato
(F-RESCATE-MACRO-M5-M15, F-ZGAP-MACRO-M15-NQ, familias ESPEJO_MACRO_10T): otra hipótesis (reacción en minutos), no la prima del día.
Cambio respecto a falla previa: no es una reacción intradía al dato sino tenencia de un día completo con signo fijo (largo) declarado
por la teoría, en días conocidos de antemano; no hay umbral ni dirección que elegir.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§2 (sólo DESC; lector y filtro del mapa de potencia, ya calibrados en Kaggle), §4
(sin selección: una sola regla y una sola canasta, fijadas acá), §6 (costos canónicos de `edgelab/costos.py`, escenarios base y adverso).
Potencia previa: puertas del asignador, sin mirar desenlaces (tabla abajo). 2,94 eventos por mes en los 130 meses DESC (382 días),
efecto publicado 0,10 desvíos: potencia 0,54 a α 0,05 (interpolada del mapa, `misma_clase:Equity_US`: 0,26 con 1 evento/mes y 0,65
con 4), 0,28 al nivel de confirmación 0,01. Costo por evento ≈ 0,028 desvíos (ES 0,032, RTY 0,023, precio y desvío típicos declarados;
la corrida publica el medido): el bruto publicado lo paga 3,6 veces. Con la mitad del efecto publicado la idea no pasaría ninguna de las
dos puertas (0,22 de potencia y 1,8 veces el costo): esta prueba mira si la prima sigue cerca de su tamaño publicado.
Diagnóstico de mecanismo: no aplica — no hay grilla; los días, el signo, la tenencia y la canasta se fijan acá.
Frecuencia: 2,94 días de evento por mes (CPI, PPI y empleo, sin días FOMC); una operación por día de evento y por mercado, 2 mercados.
Se compara en R neto por mes y meses positivos contra la exposición equivalente (largo siempre con la misma fracción de días con
posición).
K68: excluye — usa el lector del mapa de potencia y excluye las sesiones con roll y la que les sigue (mismo filtro que el mapa).
Pregunta 1: ¿gana en DESC con LECTURA-A1? Serie neta mensual de la canasta (todos los meses DESC; un mes sin evento vale 0), media > 0
con p unilateral por bootstrap de meses (10.000) < 0,05 (una sola prueba: BH q 0,10 no agrega). NO_GANA sólo si el extremo superior del
IC 90 % del Sharpe anual (bootstrap estacionario de meses, bloque 3, 5.000) queda debajo de 0,30. Sin meses de elección: DESC es el
primer dato del mecanismo en el repo.
Pregunta 2: ¿de dónde? (no mata) exposición equivalente = largo siempre con la misma fracción de días con posición (si rinde igual, es
la deriva de las acciones y no el anuncio); placebo de calendario = la misma regla corrida 1 sesión antes y 1 sesión después de cada
anuncio (la prima es del día del dato); placebo de días = la misma cantidad de días por mes sorteados entre los días sin anuncio (300
sorteos); dosis = días con anuncios de nivel 1 más amplios (ISM, ventas minoristas, PCE, PIB, sin FOMC); reparto por tipo (CPI, PPI,
empleo) y por mercado; bruto por evento en bonos ZN y ZB (sólo como dato: no pasan la puerta de costo).

## Puertas del asignador (calculadas antes de correr)
| candidata | β a 0,05 | π | FDR | bruto/evento | costo/evento | decisión |
|---|---|---|---|---|---|---|
| ANUNCIOS_MACRO_A1, efecto publicado | 0,54 | 0,100 | 0,46 | 0,10 | 0,028 | CORRER |
| la misma con la mitad del efecto | 0,22 | 0,100 | 0,67 | 0,05 | 0,028 | COSTO_ALTO |
| bonos ZN y ZB | 0,50 | 0,100 | 0,47 | 0,05 | 0,13 | COSTO_ALTO |

## Canasta (congelada)
`canasta_que_suma` del PR 205 (`edgelab/generador_prior/transferir.py`, rama `claude/generador-transferencia-20261211`) con origen ES,
candidatos NQ, YM, RTY y EMD y la correlación DESC del mapa de potencia: entra RTY (N efectivo 1,20); NQ (+0,08), YM (+0,02) y EMD
(−0,04) no suman 0,2. **Canasta = ES y RTY**, promedio de los disponibles cada día.

## Datos
- Dataset privado `nicolasbuttaro/edgelab-nt8-m1-futuros`, M1 sin ajustar de ES, RTY, ZN y ZB; sólo sesiones DESC de A5 (filtro y
  verificación del mapa de potencia: una vela fuera de DESC corta la corrida). Notebook sin internet.
- Días de anuncio: `edgelab/research/eventos_datos.py` (generado de `config/noticias/calendario_usd_tier1.csv`; todos a las 08:30 ET),
  embebidos en el script como fechas. Fecha del evento = fecha de Nueva York del anuncio = fecha operativa de la sesión que lo contiene.
  Se excluyen los días con decisión FOMC.
- Por sesión: cierre = último M1 de la sesión (fecha operativa); retorno cierre a cierre entre sesiones DESC contiguas; sin sesiones con
  roll ni la que le sigue. Escala: desvío de 20 días previo (causal).

## Regla (congelada)
Largo en la sesión b (cierre de la sesión previa → cierre de b) si b es día de CPI, PPI o empleo y no de FOMC; sin posición los demás
días. Pago en desvíos (r / vol20 previa) menos media fricción por pata y por unidad de cambio de posición; dos días de evento seguidos
no pagan la salida y la entrada intermedias; un hueco entre sesiones cierra la posición y cobra la salida.

## Costos (con fuente)
`edgelab/costos.py` (`config/costos/costos_canonicos.json`), fricción ida y vuelta en puntos, escenarios base y adverso, convertida a
desvíos con el precio y el desvío de 20 días. ES y RTY son medidos. Los de ZN y ZB son ESTIMADOS (K33): se usan dentro de
`costos.estimados_permitidos` citando este pre-registro, sólo para el dato de la pregunta 2, y el resultado lo dice.

## Justificación económica
Los días de CPI, PPI y empleo concentran la resolución de incertidumbre macro que mueve la tasa de descuento y las ganancias esperadas
de todo el mercado. Quien tiene acciones ese día carga un riesgo que no se diversifica y que el mercado sabe cuándo llega; si los
inversores tienen aversión a ese riesgo (preferencias que valoran la resolución temprana, Ai y Bansal), exigen una prima por cargarlo
y el precio la paga en el día del anuncio, no en los demás. Existe mientras la aversión a la incertidumbre macro sea un precio en
equilibrio, no una ineficiencia que se arbitre.

## Cómo podría refutarse
Pregunta 1: media mensual neta ≤ 0, o p ≥ 0,05; NO_GANA si además el IC 90 % del Sharpe anual queda debajo de 0,30. Con menos potencia
queda NO_CONCLUYENTE, no muerta. Si el largo siempre con la misma fracción rinde igual, es deriva y no anuncio; si los días de antes o
de después rinden igual, no es el dato (pregunta 2).

## Qué sigue según el resultado (decidido antes)
- GANA en DESC: se pre-registra su lectura en REP de A5 aparte (otra prueba, LECTURA-A1), con la canasta y la regla congeladas.
- NO_GANA con potencia: `NO_REPETIR` en FACTORES con el MDE.
- NO_CONCLUYENTE: `decidir` de LECTURA-A1 (hay prior económico). Además, la puerta de costo del asignador: si el bruto medido por evento
  no llega a 2 veces el costo medido, no va a forward y queda EN_SEGUIMIENTO (no es operable a cierre-cierre aunque exista).
  No se rediseña con otros días, horarios ni mercados.

## Corrida
Script: `python tools/kaggle_anuncios_macro_20261212.py > script.py` (texto enviado y su md5 en el resultado), notebook privado de la
cuenta nicolasbuttaro, sin internet. Contador: 1 prueba en `ANUNCIOS_MACRO` (`tools/registro_global.py preregistrado`), antes de correr.
