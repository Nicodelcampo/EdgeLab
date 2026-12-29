# Fuentes nuevas y absorción después de la apertura
Estado: EXPLORACION. Plan previo a la medición. K68, se excluyen las ventanas de empalme. Sólo DESC.

Objetivo de información, en orden

1. Distinguir reglas ya exploradas, validaciones consumidas, datos nuevos y estrategias con licencia.
2. Verificar identidad del activo, contrato activo, fecha CME, horario NY, huecos y cobertura por régimen de cada fuente.
3. Conocer hora de difusión y posibles revisiones de participaciones de fondos, volumen corto, curva de volatilidad, amplitud, opciones, COT y agresión.
4. Conocer fricción, multiplicador, capital, caída flotante, reglas de evaluación, consistencia, retiro y reinicios.
5. Medir frecuencia real, controles de volatilidad y dirección, estabilidad, observaciones influyentes y multiplicidad.
6. Medir aporte incremental, solapamiento, probabilidad simulada de primera solicitud en 63 sesiones, pérdida a 252 y dependencia de la ventaja.

Antecedentes en #240 y #243. La amplitud sola recoge pánico, el VIX de 15 minutos confunde movimiento con confirmación, la divergencia de flujo aislada y las griegas no pagan. Buscar inventario absorbido y transmisión a otros activos. En la vara de #240 con ORB reconstruida en DESC, 5 días al mes, desvío de 175–200 USD y fricción de 5–7 USD, el bruto necesario al lado de ORB ronda 33–41 USD. Con 25–97 de costo la vara da EN VANO. Usar los contratos caros sólo como sensores.

19 pruebas fijas. Un micro. Para los cuatro índices NQ, ES, RTY e YM, señal observada de apertura 09:30 a apertura 10:00 NY, entrada 10:02 y salida 14:21 salvo detalle. D es la rueda bursátil. Todos los rangos relativos usan como referencia las 60 ruedas anteriores de datos disponibles DESC, mínimo 40.

- Rescate. Proveedores que compraron liquidaciones desarman inventario. Ir contra la mañana cuando los flujos apalancados de D−2 y las creaciones de ETF ordinario tienen signo de esa mañana, con flujo apalancado absoluto en el cuartil alto. XLK, SPY, MDY y DIA como aproximaciones en ese orden.
- Cortos. Los intermediarios cubren ventas si falla la presión vendedora. Comprar tras una mañana positiva si el porcentaje corto del ETF menos el del mercado en D−1 está en cuartil alto. QQQ, SPY, IWM y DIA. El volumen corto no identifica posiciones abiertas.
- Réplica. Los ETF apalancados ajustan exposición al cierre. Seguir 09:30–15:00 de 15:02 a 15:55 si la capacidad de rebalanceo de D−2 está en cuartil alto y el flujo del público de D−2 tiene signo opuesto al movimiento, posible demanda pendiente. Es una aproximación.
- Refugio. Si ayer la pendiente VX/VIX fue negativa y hubo más acciones 15 % bajo la media que 15 % por encima, y ES sigue cayendo por la mañana, comprar GC y vender CL y HG por cobertura de riesgo. Horario de mañana.
- Desarme. Si precio y agresión coinciden en al menos seis de ocho futuros en sentido de riesgo (YM, RTY, MBT, 6B, 6E a favor, 6J, GC, ZB inversos) pero el índice se mueve en contra, seguir al índice por cierre de posiciones atrapadas. Se exigen los ocho sensores, al menos 25 minutos de cada uno. Control en todas las demás mañanas. Sin ampliar la muestra con relleno.

Contra otras ruedas del mismo año, lado y tercil de magnitud de la mañana o tramo previo. Medir neto, t mensual, p por bloques y BH al 10 % en las 19, cobertura de control ≥80 %, bruto al menos triple de fricción, exceso, estrés, un minuto tarde, sin cinco mejores y dos épocas positivas (antes de 2020 y desde 2020, ≥30 eventos cada una). Con menos de 100 eventos queda en observación como máximo. Sin búsqueda de umbrales. Simular cada neto positivo y el mayor t de cada familia, incluso si falla, como diagnóstico. La cuenta debe mejorar a 63 sesiones sin aumentar pérdida anual con ambas semillas y retenciones del 30 y 50 %. Repetir con ventaja adicional nula para detectar ganancias por volatilidad.
