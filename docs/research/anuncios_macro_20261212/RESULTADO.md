# ANUNCIOS_MACRO, resultado en DESC (2026-12-12)

Pre-registro: `PREREGISTRO.md` (contado en `TRIAL_REGISTRY_GLOBAL.jsonl` en f25599e5d: 1 prueba).
Corrida: Kaggle `nicolasbuttaro/edgelab-anuncios-macro-20261212` versión 1 (kernel 151425813), cuenta principal, sin internet, dataset
`nicolasbuttaro/edgelab-nt8-m1-futuros`. Script generado por `tools/kaggle_anuncios_macro_20261212.py`, md5 local
80347ae3abbb1f298070f60cf313fc93, copiado en `script_kaggle_enviado.py`; el código que guarda Kaggle es ese texto (las fechas de los
anuncios las verificó la huella md5 dentro de la corrida). Sólo meses DESC. Números crudos en `RESULTADO.json`.
Se corrió como se registró, con el efecto publicado en la puerta del asignador. El aviso del PR 217 (encoger el efecto publicado un 58 %,
McLean y Pontiff) llegó con la prueba ya contada; con ese encogimiento la candidata habría sido COSTO_ALTO y no se habría corrido.

## Pregunta 1, ¿gana? (LECTURA-A1)

| Canasta | Meses | Neto por mes (desvíos) | t | p bootstrap | Costo adverso | MDE80 | Sharpe anual (IC 90 %) | Lectura |
|---|---|---|---|---|---|---|---|---|
| ES y RTY, días de CPI, PPI y empleo sin FOMC | 144 | −0,090 | −0,56 | 0,71 | −0,141 | 0,40 | −0,16 (−0,56 a 0,26) | NO_GANA |

El extremo superior del IC 90 % del Sharpe (0,26) queda debajo de 0,30: NO_GANA con potencia. Bruto por evento: ES +0,0005 desvíos,
RTY −0,071, contra 0,10 publicado (Savor y Wilson, muestra 1958–2009). Costo medido por evento: ES 0,053 y RTY 0,018 desvíos (el
pre-registro declaraba 0,032 y 0,023). 2,33 eventos por mes con posición (no 2,94: la exclusión de sesiones con roll y el arranque del
desvío de 20 días sacan días). RTY tiene datos desde 2017-08 en el dataset.

## Pregunta 2, ¿de dónde? (no mata)

- Largo siempre con la misma fracción de días: +0,041 por mes, mejor que la regla.
- Días al azar sin anuncio (300 sorteos): media −0,099, p 0,47. La regla no le gana al azar.
- Día antes −0,159 y día después +0,145 por mes. Descriptivo; no se rediseña con otros días (lo prohíbe el pre-registro).
- Por tipo: CPI −0,028, PPI −0,129, empleo +0,042 por mes. Días de anuncio amplios (5,4 por mes): +0,050.
- Bonos: bruto por evento ZN +0,067 y ZB +0,099, contra un costo de 0,13 por evento. No pasan la puerta de costo, como se esperaba.

Frecuencia: 2,33 días de evento por mes (ES 335 y RTY 158 eventos), −0,090 desvíos/mes, t mensual −0,56, 46 % de meses positivos, 144 meses. Unidad: desvíos del retorno diario, no R.

Lectura en dos preguntas: NO_GANA (IC 90 % del Sharpe debajo de 0,30) + la regla no le gana a días al azar → `decidir` = DESCARTAR.

## Decisión

- `NO_REPETIR` en FACTORES con el MDE: la prima de los días de CPI, PPI y empleo no está en ES y RTY en meses DESC 2006–2026 (MDE80
  0,40 desvíos por mes). No vuelve con otros días, horarios ni mercados.
- Pruebas contadas: 1.

## Qué aprende el generador

1. **Una anomalía diaria publicada con muestra anterior a 2009 se encontró en cero.** El bruto medido es 0 contra 0,10 publicado. Es
   el caso que describe McLean y Pontiff: la puerta del asignador debería usar el efecto publicado encogido (el aviso del PR 217) por
   defecto, y sólo el efecto publicado entero cuando la muestra del paper es posterior a la publicación.
2. **El asignador sobreestimó los eventos y subestimó el costo.** 2,33 eventos por mes contra 2,94 y 0,053 desvíos de costo en ES contra
   0,032. Las dos cosas van en contra de la candidata. Las cuentas previas tienen que salir del lector calibrado (eventos que quedan
   tras excluir rolls y el arranque del desvío) y del costo con el desvío medido, no de un precio y un desvío típicos.
3. Cuarto lote de la ronda sin ventaja. Lo que queda vivo de la ronda es V1 de COT_LIQUIDEZ en forward, con prioridad baja.
