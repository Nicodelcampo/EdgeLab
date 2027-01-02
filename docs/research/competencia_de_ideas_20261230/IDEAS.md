# Competencia y mejora de ideas: qué se va a probar antes de armar la herramienta

Pedido de Nico (2026-12-30): que lo que propone la IA pase primero por una competencia que elija y después por una mejora que deje la mejor versión, para no gastar razonamiento en eso.

**Riesgo.** Elegir «la mejor versión» por lo que ganó en DESC ya se midió varias veces y no conserva. Por eso los criterios tienen que ser cosas que se saben **antes** de ver ganancias, y hay que probar que sirven con las fichas intradía ya medidas (DESC, una fila por regla con 30 días o más).

## Competencia (entre señales distintas)
Candidatos a ordenar, sin mirar el resultado de la idea:
1. **Puntería pedida:** bruto que tendría que ganar para servir en la cuenta, dividido lo que se mueve (días por mes, desvío, costo y lo que su familia conserva).
2. **Costo sobre movimiento.**
3. **Parecido con una regla ya leída por los días y el lado** (no por lo ganado).

Prueba: correlación por rango con lo que cada señal ganó neto en dólares sobre su desvío, promediando las fichas de una misma señal. Azar: barajar entre señales.

## Mejora (entre versiones de una misma señal)
1. **La que menos puntería pide.**
2. **Lo que mejoró a las demás:** el efecto medio de cada cambio (sin stop o con stop, ventana más larga, etc.) medido en las otras señales y aplicado a ésta. La señal nunca opina sobre sí misma.
3. **La mejor en años pares**, medida en los impares. Es lo que se hace a mano; se espera que no sirva.

Prueba: lo que gana la elegida menos el promedio de sus hermanas, por señal. Azar: elegir una hermana cualquiera.

Lo que no le gane al azar no entra a la herramienta como criterio; a lo sumo queda como dato a la vista.

## Segunda ronda (escrita después de ver la primera)
La primera dejó un solo criterio en pie entre ideas, el costo sobre el movimiento, y ninguno estable entre versiones. «Parecida a una ya leída» acierta por construcción (se leyeron por ganar en estos años): queda como aviso, nunca como puntaje. Se mira ahora, en todos los años y por separado en pares, impares, 2018-2021 y 2022 en adelante:
1. Entre ideas: costo sobre movimiento contra lo ganado **bruto** (¿es sólo aritmética del costo?) y contra el Sharpe anual.
2. Entre versiones: la de menor costo sobre movimiento; la de más horas.
3. Entre mercados de una misma ficha: los de menor costo sobre movimiento.
4. No elegir: repartir el contrato entre todas las versiones, contra una cualquiera (Sharpe).
Un criterio entra a la herramienta sólo si mejora en las dos mitades de años y en las dos épocas.
