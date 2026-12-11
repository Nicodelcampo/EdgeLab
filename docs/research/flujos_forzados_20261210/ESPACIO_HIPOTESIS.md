# Flujos forzados: espacio de hipótesis (enumeración previa, 2026-12-10)

Estado: ENUMERACIÓN (no corre nada, no cuenta pruebas). Origen: el ciclo de reQsearch («buscar dónde alguien está obligado a pagar»).
EdgeLab casi siempre partió de indicadores; esta familia parte de un **pagador forzado identificable**. Cada hipótesis se pre-registra
aparte antes de medirse. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

| # | Pagador forzado | Evento / estado | Dato que ya tenemos | Predicción (signo) | Cómo se refuta | Prioridad |
|---|---|---|---|---|---|---|
| FF1 | ETF apalancados e inversos (QQQ/SPY x2–x3) | rebalanceo en los últimos 15–30 min: compran si el día sube y venden si baja, en proporción al retorno del día | M1 NQ/ES | continuación del día en el cierre, creciente con el retorno absoluto | el retorno 15:30–16:00 no crece con el retorno del día o se va con costos | **1** |
| FF2 | Fondos con cartera fija y rebalanceo mensual | fin de mes: venden lo que subió y compran lo que bajó (acciones/bonos) | M1 ES + diario TLT/IEF | reversión del mes en los últimos 1–3 días | efecto nulo o del signo contrario en DESC y REP | 2 |
| FF3 | Roll de futuros (fondos de índice de materias primas, ETFs de oro/petróleo) | ventana de roll | M1 GC/CL + calendario | presión sobre el contrato que se vende en la ventana | sin diferencia de spread entre contratos vs fuera de la ventana | 3 |
| FF4 | Funding extremo en perpetuos | posiciones apalancadas que pagan funding alto y se cierran | funding PIT de 226 perps | reversión tras funding en percentil extremo | ya parcialmente en el builder cripto: medir solo como evento | 3 |
| FF5 | Cobertura de dealers de opciones (gamma) | vencimiento mensual (3.er viernes) y 0DTE | M1 NQ/ES (sin datos de posición) | menor rango antes del vencimiento, más después | sin diferencia de rango contra viernes no-vencimiento | 4 |
| FF6 | Fondos indexados | rebalanceo trimestral del S&P/Nasdaq-100 (cierre del 3.er viernes de mar/jun/sep/dic) | M1 NQ/ES | anomalía en el cierre de ese día | N chico (4/año): probablemente sin potencia | 5 |

Población: cada FF declara evento (día/ventana) y estado (magnitud del flujo esperado, p. ej. retorno del día para FF1). No se mezclan.
Justificación económica: el pagador no elige el momento (regla del producto), así que no compite por precio.
Cómo podría refutarse la familia: si FF1 y FF2 (los de mayor N y mejor dato) dan nulo con MDE chico en DESC y REP.
