# Tanda 49 · resolución y contexto

Mecanismo: reversión de demanda yen al fixing japonés en días de pago. Primera prueba EURJPY en ticks frente a M1 de 48, sin repetir arbitraje triangular ni grillas de 96 relojes. Probar PUT 00:55 UTC, CALL previo 00:50 por acumulación y PUT 02:30 UTC y 08:00 Londres como controles alternativos de transición de sesión. Fijar 300 s desde entrada con demoras 1/2/3/6 s. Pagos y no pagos SDK, fechas DESC coincidentes con 48 desde 2023. K=4. Sin optimización.
Placebo: días sin pago a la misma hora, primeras aperturas M1 en fechas comunes. CL días 5–25 del mismo mes y día semanal, antes y desde 2023.
Presupuesto_friccion: EV al 90%, equilibrio 52,63%. Medio, bid/ask y 0,5 pip adicional, empates y faltantes perdidos. CL adverso MCL. No extrapolar a plataformas.
E0_previo: 48 con EURJPY M1 +16,01% pero −5,46% un minuto tarde. CL: separar variación de rango previo y eficiencia posterior, proporción de aciertos, tamaño de ganancias/pérdidas y cambio de mezcla entre rechazo y expansión. Sin seleccionar filtros. Sólo DESC.

Seguimiento posterior: comparar fechas coincidentes de la M1 y EURJPY ticks, y medir si una asignación fija 50/50 con USDJPY reduce riesgo frente a cada pata sin ajustar pesos. No incrementar exposición diaria.
