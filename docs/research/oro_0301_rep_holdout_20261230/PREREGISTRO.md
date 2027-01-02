# Pre-registro: oro_0301_rep_holdout_20261230 (`ORO_REFUGIO_0301`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-30
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-30: «Si» a «¿pre-registro la versión más pareja del oro a las 03:01 y abro REP y HOLDOUT una sola vez?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-ORO-REFUGIO-0301 (PISTA_VIVA); F-ORO-0301-MENOS-RUIDO (PISTA_VIVA); F-ORO-0301-ADAPTARSE-MAS-RAPIDO-EMPEORA (NO_REPETIR); F-REFUGIO-ESCRITO-A-MANO-NO-PAGA-EN-ORO (NO_REPETIR).
Cambio respecto a falla previa: las reglas de refugio escritas a mano no pagan. Acá la dirección sale de unos 250 factores juntos con freno, aprendidos sólo de años anteriores.
Potencia previa: remuestreo de las operaciones DESC a 330 nuevas con la decisión de abajo: 0,81 con lo medido, 0,35 con la mitad, 0,20 con 30 %, 0,05 si no hay nada.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** a las 03:00 abre Europa y el volumen del oro salta. Lo que hicieron esa noche la plata, el cobre, las acciones y las monedas dice qué buscan los que entran a esa hora, y el oro tarda en reflejarlo.
- **Cómo podría refutarse:** que no gane neto, o que no supere a los mismos días con los lados barajados.

## Regla congelada (`PLAN.json`, `leer.py`; código y datos en `SELLOS.json`)
- A las 00:31, 01:31, 02:01, 02:31 y 03:01 de Nueva York se pronostica el oro hasta las 15:55. Cada año el modelo aprende de los días DESC de los años anteriores.
- El aviso es el promedio de los cinco pronósticos. Opera la mitad más fuerte, para el lado del aviso.
- Entra a las 03:01, stop de 0,75 rangos medios diarios, sale a las 15:55. Micro de oro, neto de costos.
- Tamaño entre 0,5 y 2 según la fuerza del aviso contra su mediana.
- Qué es mucho o poco se mide contra los días DESC previos. Así DESC sale idéntico y ningún resultado de REP ni HOLDOUT enseña nada.
- DESC desde 2020: 435 operaciones, +0,0836 rangos (t 2,8), 47 USD por micro.

## Decisión, escrita antes de leer
- Deciden REP y HOLDOUT juntos, desde 2020.
- `A_FAVOR`: gana neto con p <= 0,05 (meses enteros remuestreados), sigue ganando con costo adverso, y supera a los lados barajados dentro de cada año con p <= 0,05.
- `EN_CONTRA`: no gana neto, o no supera a los lados barajados.
- `NO_CONCLUYE`: lo demás.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, por año, antes de 2020, compras y ventas.
- No se ajusta nada después de leer. No se leen la versión original, otras horas ni otros stops.

| Si la verdad es | A_FAVOR | NO_CONCLUYE | EN_CONTRA |
|---|---|---|---|
| lo medido | 81 % | 18 % | 1 % |
| la mitad | 35 % | 53 % | 12 % |
| 30 % | 20 % | 59 % | 21 % |
| nada | 5 % | 45 % | 50 % |

## Qué ya se había visto
- La regla nunca se leyó en REP ni en HOLDOUT, en ninguna versión. Los meses sí se usaron con otras reglas de oro (ORO_MADRUGADA, correlación 0,63 con la original; METALES_03; Donchian).
- La hora se eligió por ser la mejor de nueve, y empezar en 2020 se eligió mirando DESC. Es esperable que afuera rinda menos.
- Esta versión no cumplió la condición que había escrito para reemplazar a la original (Sharpe 1,48 contra 1,59 a las 03:01). Se lee ésta porque es más pareja entre horas y años, y así lo eligió Nico.

## Avisos
- `leer.py ensayo` sólo opera DESC. Al leer se exige que DESC reproduzca las 435 operaciones.
- `verificar.py` rehace el modelo, el lado, el tamaño y los precios con otra cuenta; en DESC dio lo mismo en las 435.
- `A_FAVOR` no habilita dinero real por sí solo.

K68: ajusta — matrices sin escalones de contrato; no opera la sesión del empalme ni la siguiente.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por operación, con costo adverso.
Pregunta 2: exceso sobre los mismos días y tamaños con los lados barajados.
Encaje: cuenta=intradia_prop; ops_mes=9.5; ops_rep=330; potencia_rep=0.35; bruto_sd=0.17
Frecuencia: unas 9,5 operaciones por mes desde 2020.
Lectura en dos preguntas: la primera es si gana neto; la segunda, si el lado elegido vale más que uno al azar.
