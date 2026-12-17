# S3_LIQUIDACION_REBOTE: potencia antes de abrir REP (2026-12-17)

Estado: DECISIÓN (no se abre REP para S3; la pista sigue viva sin confirmar).

Pregunta: ¿conviene leer REP sólo para S3, como dice el factor `F-CRIPTO-LIQUIDACION-REBOTE-1H`?

Cuenta (`python -m edgelab potencia --t 1.0 --meses 39 --desde 2021-01`; sólo calendario, no lee datos):

| bloque | meses | t esperado | potencia (efecto entero) | potencia (mitad del efecto) | Sharpe mínimo detectable |
|---|---|---|---|---|---|
| REP | 12 | 0,55 | 23 % | 16 % | 2,12 |
| HOLDOUT | 18 | 0,68 | 27 % | 17 % | 1,73 |
| REP+HOLDOUT | 30 | 0,88 | 34 % | 20 % | 1,34 |

Sharpe DESC implícito 0,55. Decisión: **no se abre REP para S3** (no se gasta la prueba). Un nulo en 12 meses no diría nada y un
positivo sería suerte en cuatro de cada cinco casos. Para seguir hace falta más muestra con un pre-registro propio: meses DESC de
2019-10 a 2020-12 (perpetuos ya listados), barras de 15 m o un universo más ancho que el top 20. No se leyó REP ni HOLDOUT.
