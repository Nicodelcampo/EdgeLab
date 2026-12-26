# Filtro de gamma, segunda vuelta (escrito antes de medir)

Pedido de Nico: revisar que el filtro esté bien, medir cuánta importancia tiene y, si la tiene, armar la infraestructura para aplicarlo donde corresponda, sobre todo en reglas que no pagaban el costo.

1. **Definición.** Se comparan versiones por cuánto anticipan la tendencia y la autocorrelación del día en ES, NQ, YM y RTY, nunca por la ganancia de una estrategia: signo o puesto del año; vencimientos de 7, 45 días o todos; sólo lo que vence en la próxima sesión; gamma del proveedor o recalculada; pesada por volumen; SPY o QQQ; GEX público.
2. **Importancia.** Contra lo más simple que ya tenemos: VIX, VIX9D/VIX, rango y resultado previos, precio contra su media de 20 días, volatilidad realizada. ¿Agrega gamma sobre todo eso? ¿Y al revés?
3. **Si conviene aplicarlo a todo, y cómo.** Aclaración de Nico: por ahora no se aplica; se decide si vale la pena y se deja el método, ganadoras incluidas. Para estimarlo alcanza con lo ya medido en la memoria: el tipo de cada estrategia (sigue o revierte) se mide en una mitad de los años y la mejora en la otra.

Sólo DESC. REP y HOLDOUT no se tocan.
