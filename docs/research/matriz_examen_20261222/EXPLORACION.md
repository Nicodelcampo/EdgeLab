# Examen de la matriz: ¿lo aprendido en unos años se repite en otros?

Estado: EXPLORACION_DESC. Sólo DESC A5. No confirma ninguna estrategia.

Datos: 1.311 series de 62 campañas llevadas a un formato común; quedan 787 con 150 días o más y sin series casi constantes, de 55 campañas.
Estados: 41, conocidos antes de la sesión. Se aprende en unos años y se mide en otros: pares→impares, impares→pares y hasta 2018→desde 2019.

| | pares→impares | impares→pares | viejo→nuevo |
|---|---|---|---|
| La media de cada serie se repite (correlación de rangos, IC90) | 0,56 (0,42–0,66) | 0,55 (0,43–0,66) | 0,58 (0,49–0,67) |
| Error al estimar la media: cruda → contraída | 0,0130 → 0,0100 | 0,0146 → 0,0125 | 0,0280 → 0,0273 |
| El 10 % mejor (desvíos por día): antes → después | 0,17 → 0,13 | 0,26 → 0,10 | 0,21 → 0,10 |
| Cuándo operar, vecinos parecidos: correlación (p contra calendario corrido) | 0,024 (0,01) | 0,025 (0,01) | 0,028 (0,01) |
| Cuándo operar, random forest | 0,029 (0,01) | 0,022 (0,01) | 0,019 (0,05) |
| Cuándo operar, ridge fuerte | 0,015 (0,04) | 0,017 (0,07) | 0,023 (0,05) |

## Lectura
- **Capa 1, qué estrategia es mejor: sirve para ordenar y descartar.** Contraer por familia baja el error en las tres pruebas. Lo mejor de una criba pierde entre un cuarto y dos tercios.
- **Capa 2, cuándo operar: hay señal, muy chica.** Vecinos y random forest le ganan al calendario corrido en las tres pruebas. Alcanza para sugerir, no para prender o apagar una regla por sí sola.
- El efecto común a todas las campañas explica tanto como el propio de cada una: hay días buenos para casi todo.

## Límites
- La persistencia de la media está inflada: incluye el costo, que se repite solo, y muchas de estas reglas se eligieron mirando todo DESC. No es una prueba en datos no vistos. La vara limpia sigue siendo `F-CONTRACCION-EMPIRICA-EMBUDO` (≈ 0 en la réplica).
- Sin descontar que se compararon 6 métodos; las tres particiones comparten años y no son independientes.
- El primer examen daba una repetición de 1,0 por 9 series casi constantes (`ath_plantillas_20261209`); se excluyeron y se rehízo entero. 150 archivos de operaciones no se pudieron leer.

## Corrección (2026-12-22)
La reunión mezclaba con estrategias reales las 919.003 operaciones de control de `fabrica_sqx_20261130` (`nulo`) y `OPS_H3_PLACEBO`. `reunir.py` ahora las excluye y separa las estrategias SQX una por una: 1.470 series, 899 usadas (772 en viejo→nuevo). La tabla de arriba es la versión anterior; la corregida:

| | pares→impares | impares→pares | viejo→nuevo |
|---|---|---|---|
| La media se repite (IC90) | 0,55 (0,41–0,65) | 0,54 (0,40–0,64) | 0,57 (0,48–0,66) |
| Error: cruda → contraída | 0,0131 → 0,0101 | 0,0148 → 0,0127 | 0,0288 → 0,0281 |
| El 10 % mejor: antes → después | 0,17 → 0,11 | 0,25 → 0,09 | 0,20 → 0,09 |
| Vecinos parecidos (p) | 0,025 (0,01) | 0,026 (0,01) | 0,028 (0,02) |
| Random forest (p) | 0,028 (0,01) | 0,021 (0,02) | 0,020 (0,04) |

Las conclusiones se mantienen. `EXAMEN.json` conserva la versión anterior.
