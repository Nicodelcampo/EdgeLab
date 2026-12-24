# Reversión al VWAP anclado en 6E (@hengyanquant): sólo aparece en la celda y los años que eligió el autor

Estado: EXPLORACION (sólo DESC; nada confirmado). `medir.py` (`GRILLA_6E.csv.gz`), `indagar.py` (`INDAGACION.json`).

- **Qué se miró:** 6.912 variantes en 6E (2 lados, 3 anclas, 4 anchos, 6 gatillos, 8 distancias, 2 objetivos, 3 stops) y 4 reglas en 6E, 6B y 6J. El autor usó 2020-2026; 2006-2019 no participó de su elección.
- **La señal cruda se reproduce:** 82 % de aciertos y 0,8 ticks brutos por operación, contra 4,16 de costo canónico (2,64 el del autor). Pierde.
- **La regla corta no se sostiene:** distancia 19-23, RSI(7) <= 25, stop 2 distancias. En 2020-2026, PF neto 1,61 con 87 operaciones; en 2006-2019, 0,81 con 134.
- **Es un pico aislado:** en 2020-2026 las distancias vecinas dan PF neto 0,80 (15-19) y 0,66 (23-27); mover el ancla una hora da 0,74 y 1,07; mover el ancho, 0,92 y 0,98.
- **No se traslada:** libra 0,57 y yen 1,07 en 2020-2026 (0,68 y 0,88 antes), con la distancia escalada por rango.
- **La larga (distancia > 40) pierde** en casi todos los gatillos. Sus filtros DRSI y SigRSI no están definidos en la fuente: esa versión exacta no se midió.
- **La grilla no predice:** la correlación del bruto entre las dos épocas es 0,006. Las 315 variantes con neto a favor en 2020-2026 promedian -3,4 ticks netos antes de 2020.
- **Lo único con bruto en las dos épocas:** estiramiento a la banda con RSI extremo, ~4 ticks en 6E (azar 0,1 a 0,5). El costo se lo come y en libra y yen no aparece.
- **Límites:** el gatillo y el stop exactos no son públicos; se probaron 6 gatillos y 3 stops. DESC cubre parte de 2020-2026, no todo.

Sigue: nada con esta regla. Si se retoma, sólo con órdenes límite medidas y otra fuente de selección de días.
Aporte al referente: probar una regla ajena en años que su autor no usó cuesta minutos y decide antes que cualquier filtro.
