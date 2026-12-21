# M1 V5: comparación de buscadores en el banco DR · resultado

Estado: CERRADO (2026-12-18). Plan previo: [M1_V5_DETECTORES_PLAN.md](M1_V5_DETECTORES_PLAN.md), commit d276cbadf. Sólo mundos sintéticos; sin REP, HOLDOUT ni resultados reales.
Frecuencia: diaria (958 sesiones por mundo, 100 mundos por escenario, los mismos para las cuatro variantes).
Lectura en dos preguntas: Pregunta 1 (¿alguna variante recupera más que `base`?): sí, `completo` (60 contra 9 de 300; 51 gana y 0 pierde, McNemar p < 1e-15) y `bh` (19 contra 9; p = 0,003). Pregunta 2 (¿suben los falsos en el nulo?): no; 0/100 confirmaciones en todas las variantes.

| Escenario | base | pond | completo | bh |
|---|---|---|---|---|
| nulo: confirmaciones falsas | 0 | 0 | 0 | 0 |
| débil (0,16): recupera | 0 | 0 | 2 | 0 |
| medio (0,30): recupera | 1 | 1 | 12 | 4 |
| fuerte (0,55): recupera | 8 | 12 | 46 | 15 |

- Por tipo de mundo, en débil + medio + fuerte con `completo`: calmos 27/102 y amplios 33/198. La ventaja se mantiene en los dos tipos y en mundos de crisis es más difícil.
- `completo` confirmó una vez una regla equivocada en el escenario medio (13 confirmaciones, 12 correctas).
- `pond`: 5 gana y 1 pierde (p = 0,11), no cumple la regla.

Fuente: `runs/kreg4local/recuperacion_dr.json` y `.log`, ignorados por git; regenerar con `python -m edgelab.discovery.recuperacion_dr <datos> <salida> 100 20261218`.

## Decisión según el plan

`completo` mejora a `base`. Cumple la regla: 0/100 falsas en el nulo y McNemar significativo con Bonferroni. `bh` también la cumple, pero recupera mucho menos.

## Lectura

Partir DESC en búsqueda y réplica por la mitad tira la mitad de la potencia: la réplica interna con unas 50 operaciones casi nunca pasa. Usar todo DESC para nominar, con nulo familiar, y exigir sólo consistencia de signo entre mitades recupera 6,7 veces más sin falsos en el nulo. En EdgeLab, la réplica de verdad ya es REP; dentro de DESC no hace falta otra réplica dura.

Límites:
- El nulo con 100 mundos acota la tasa de falsos sólo hasta alrededor de 3 % (95 %).
- Hay un solo mecanismo plantado (inventario noche/día en ES) y 10 reglas.
- No se trasladan tasas al mercado real.

Siguiente paso:
- plantar más mecanismos (flujo Asia→Europa, momentum de la tarde, efecto de un dato macro) y también en NQ;
- agrupar ES y NQ;
- ampliar a 300 mundos nulos para acotar mejor los falsos.
