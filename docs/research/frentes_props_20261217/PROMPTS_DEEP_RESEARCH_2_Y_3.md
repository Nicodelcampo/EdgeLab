# Prompts de deep research 2 y 3: lo que EdgeLab necesita hoy (2026-12-17)

Estado: PROMPT (insumo para documentos externos; sin pruebas). El prompt 1 (estrategias para props) está en `PROMPT_DEEP_RESEARCH.md`.

## Prompt 2: confirmar una ventaja con poca potencia

```
Rol: estadístico aplicado escéptico, con experiencia en validación de estrategias cuantitativas. Quiero un documento extenso, con papers y fuentes citadas (autor, año, enlace), sobre cómo confirmar ventajas de trading cuando la muestra es chica y la potencia es baja. Hoy es diciembre de 2026; si hay trabajo reciente (2023-2026) priorizalo.

PROBLEMA CONCRETO
- Tengo un sistema de investigación sistemático. Los datos se parten por meses en descubrimiento (DESC, ~58 %), réplica (REP, ~17 %) y holdout sellado (~25 %), con una única apertura del holdout por familia de hipótesis. Hay además un bloque terminal sellado que no se toca.
- Una pista cripto intradía (comprar caídas horarias de más de 4 desvíos con volumen 3 veces el normal, perpetuos top 20, ~36 operaciones por mes, +30 pb netos por operación) mide t = 1,0 en 39 meses de DESC (Sharpe implícito ≈ 0,55). Con 12 meses de réplica la potencia a nivel unilateral 0,10 es 16-23 % (con el efecto entero o a la mitad); con réplica y holdout juntos (30 meses) es 20-34 %. Ya medí que, para otras familias, ninguna fuente de muestra (más meses de réplica, mercados nuevos, historia más larga, forward con e-proceso) cumple a la vez potencia suficiente y control de falsos positivos.
- Pruebo muchas hipótesis por año (cientos), con corrección BH al 10 % por familia y un contador global de pruebas. Lo medido en DESC está inflado por la selección.

PREGUNTAS (secciones del documento)
1. Qué dice la literatura sobre la potencia estadística en backtests financieros: cuántos meses/operaciones hacen falta para distinguir un Sharpe de 0,5 de cero; efecto de autocorrelación, colas gruesas, heterocedasticidad y eventos agrupados (clustering) sobre el t; mejor estimador del error estándar (HAC, bootstrap por bloques, por eventos o por días). Fórmulas y simulaciones reproducibles en Python.
2. Corrección por selección: Deflated Sharpe Ratio, Probability of Backtest Overfitting, bounds de Harvey-Liu-Zhu, shrinkage bayesiano jerárquico / empírico de Bayes (por familia, por mercado, por mecanismo). ¿Cuánto hay que achicar un t de 1,0 elegido entre N candidatas? Comparar métodos con sus supuestos y cuándo fallan.
3. Confirmación secuencial y e-procesos: e-values, supermartingalas de prueba, mixture/GRO, confidence sequences. Cómo usarlos sobre un flujo mensual de operaciones, cómo fijar la regla de parada de antemano, cuánto tardan en rechazar en promedio con un Sharpe real de 0,5, y cómo combinarlos con un holdout sellado de una sola apertura.
4. Cómo sumar evidencia sin romper la validez: agrupar candidatas en una canasta con un único test; pruebas de alfa incremental contra una cartera ya confirmada; meta-análisis entre mercados o entre mecanismos relacionados; partial pooling. Cuándo agrupar sube la potencia y cuándo sólo la diluye (hay evidencia propia de que agrupar variantes descorrelacionadas de una misma regla no suma como fuente de ganancia).
5. Particiones temporales: ventajas y riesgos de moverle meses de la réplica o de usar historia previa no vista como muestra adicional (cambios de régimen, universo, microestructura); purged/embargo CV, combinatorial purged CV, walk-forward; tamaño óptimo de la réplica dado un presupuesto fijo de meses.
6. Decisión bajo potencia baja: marco de costo-beneficio (valor de la información, bandits/Thompson sampling, Kelly bajo incertidumbre sobre el edge) para decidir si vale la pena operar o seguir midiendo una pista con t ≈ 1; qué tamaño de posición es defendible mientras la evidencia es débil; criterios de abandono.
7. Recomendación para mi caso: protocolo concreto, paso a paso, para S3 y para pistas parecidas, con los números (meses, eventos, umbrales de e-valor o de p) y una simulación de potencia y de falsos positivos de cada opción.

FORMATO
- Resumen ejecutivo de una página con las 5 acciones recomendadas.
- Separar evidencia sólida, débil y opinión; cada cifra con fuente. Código Python mínimo y verificable para las simulaciones clave (numpy/pandas; sin scipy si es posible).
- Decí qué no pudiste verificar y qué métodos suenan bien pero fallan en series financieras.
```

## Prompt 3: costos reales de ejecución y fidelidad del simulador de cuentas prop

```
Rol: especialista en ejecución, microestructura y reglas de fondeo (prop firms). Quiero un documento extenso, con fuentes citadas y fechadas (hoy es diciembre de 2026; las reglas cambian seguido, marcá la fecha de cada fuente), sobre cuánto cuesta de verdad operar estrategias sistemáticas en cuentas de fondeo y cómo simularlas sin engañarme.

CONTEXTO
- Opero o evalúo futuros CME (NQ, ES, YM, RTY, GC, CL, NG, 6E, 6B, 6J, ZN, ZB, HG, SI y micros), CFD de índices y FX (vía firmas tipo FTMO) y perpetuos cripto (Binance/Bybit, cuentas tipo HyroTrader). Datos: NinjaTrader 8 (ticks con bid/ask), JForex/Dukascopy, Binance.
- Hoy mi costo por operación es: spread medido (media de ask − bid en horario regular, a partir de ticks de 2-3 semanas de un solo verano) + 1 tick de slippage por lado (supuesto, no medido) + comisión de la firma. Pendientes declarados: tarifa efectiva real de la cuenta, slippage real medido, spread de varios micros (6J, MCL, MHG, NKD, SIL, EMD, M2K, QG).
- Simulo cuentas con un módulo propio (saldo fijo, drawdown trailing, límite diario, consistencia, retiros) y exijo que la estrategia cobre el primer retiro en ≤ 12 meses con la ventaja a la mitad.

PREGUNTAS (secciones del documento)
1. Estimación del costo de ejecución: spread efectivo vs cotizado, slippage de órdenes de mercado, límite y stop en futuros líquidos y en CFD; cómo medirlo con ticks (bid/ask, trades, profundidad) sin sesgo; dependencia con la hora, la volatilidad, el tamaño y los eventos (noticias, cierre, vencimientos, rolls). Rangos típicos publicados por mercado y cuántos días de ticks hacen falta para una estimación estable (¿alcanzan 2-3 semanas?). Método reproducible en Python.
2. Diferencias entre precio de evaluación y de cuenta fondeada: feeds, simulación de fills, rechazos, latencia, requotes, spreads ampliados en noticias, trailing drawdown calculado sobre equity en vivo vs cierre, intradía vs fin de día, y evidencia (reportes, foros con datos, auditorías) de que las firmas pagan más o menos de lo que prometen. Riesgo de contraparte de cada firma y qué firmas cerraron o dejaron de pagar en 2024-2026.
3. Reglas que cambian el valor esperado de una estrategia y que un simulador suele omitir: reglas de consistencia, días mínimos, límites de contratos y escalado, prohibición o límites de EAs y de copy trading, trading en noticias, posiciones de fin de semana, swaps y financiamiento, comisiones por lado y por micro, tarifa de datos, costo de reset y de re-evaluar, impuestos y retenciones sobre los pagos para un residente fuera de EE. UU. Tabla por firma con fuente y fecha.
4. Fidelidad del simulador: qué errores típicos hacen que una simulación de cuenta prop sea optimista (orden de eventos dentro del día, uso del máximo intradía, aplicación del trailing, redondeo de contratos, apertura de varias evaluaciones correlacionadas a la vez). Una lista de pruebas de aceptación para mi simulador y cómo calibrarlo contra resultados reales publicados.
5. Costos en cripto: taker/maker real por venue y por nivel de comisión, impacto por ADV, funding pagado y cobrado, slippage en liquidaciones en cascada, diferencias entre perpetuos de Binance, Bybit y los de la firma de fondeo.
6. Plan de medición: qué datos hay que juntar durante un mes con una cuenta demo o pequeña (log de órdenes con timestamp, precio pedido, precio ejecutado, spread al enviar) para pasar de supuestos a costos medidos; cuántas operaciones por mercado y por hora, y cómo se resume en una tabla de costo por mercado utilizable por un backtest.
7. Sensibilidad: cómo cambia la lista de estrategias viables (por ejemplo, ventajas de 15-50 pb por operación en cripto o de 0,05-0,15 R en futuros) si el slippage real es 1,5-2 veces el supuesto.

FORMATO
- Resumen ejecutivo de una página con las 5 acciones de mayor valor.
- Tablas por mercado y por firma; cada número con fuente y fecha; distinguí dato medido, dato publicado por la firma y opinión de foro.
- Marcá las lagunas y qué información sólo puede obtener quien opera una cuenta real.
```
