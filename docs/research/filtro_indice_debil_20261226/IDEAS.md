# Filtro de índice débil aplicado a todo (escrito antes de medir)

Regla fijada en `gamma_filtro_20261226`: una estrategia de índices que sigue el movimiento no opera si la víspera cerró en el tercio más alto de su año contra la media de 20 sesiones. Variante: opera sólo en el tercio más bajo. Segunda fuente: gamma de SPY.

- **A qué se aplica:** todas las operaciones intradía de ES, NQ, YM y RTY guardadas en el repo, las 429 fichas medidas y las estrategias armadas.
- **Quién sigue el movimiento:** correlación del resultado bruto del día con «el día siguió» mayor que 0,10, medida en los años pares para operar en los impares y al revés. La mejora se mide sólo en los años que no decidieron el tipo.
- **Rescatada:** neto cero o menos sin filtro y mayor que cero con filtro. Se compara contra cuántas rescata el mismo filtro corrido en el tiempo.
- **Vale la pena por familia:** mejora con p < 0,05 corregido por la cantidad de familias.
- **Ganadoras:** neto por operación, R por mes y peor caída. Se queda con el filtro la que mejore R por mes sobre peor caída y le gane a los filtros corridos.

Dos filtros × dos fuentes. Sólo DESC.
