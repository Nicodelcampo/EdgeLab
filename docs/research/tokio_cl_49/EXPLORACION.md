# Tanda 49 · EURJPY en ticks y cambio de CL

Estado: EXPLORACION. Sólo DESC ya explorado. [Plan](IDEAS.md) tras revisar los antecedentes de Antigravity. No hay validación independiente. Intervalos descriptivos por 10.000 remuestreos mensuales sin corrección por selección. No incorporar patas.

## El minuto de Tokio sobreestima la ejecución simulada

Se consultaron 25 archivos mensuales de [Kaggle EURJPY](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231) y se filtraron en origen las ventanas de las 520 fechas DESC de 48 desde 2023. La última es de julio de 2026. No se hallaron ticks AUDJPY en el catálogo privado consultado. Se mantuvo la cobertura previa para no cambiar de muestra. No se accedió a la cotización de una plataforma de binarias.

[Cuatro horarios](FX49.csv) y [escenarios por fecha](FX_DIAS49.csv). Para cada vencimiento relativo de 300 segundos se toma el último tick ya conocido con antigüedad máxima 5 s. Una unidad de exposición por fecha, promediando entradas a 1, 2, 3 y 6 s. Empate o falta pierde ese escenario. El estrés de puntas compara bid de entrada con ask final para PUT e inversamente para CALL. Retornos con pago supuesto 90%, equilibrio 52,63%.

| Ventana | Pagos (143) | No pagos (377) |
|---|---:|---:|
| CALL 00:50 UTC | −4,34% | −10,92% |
| PUT 00:55 UTC | +7,62% | −26,67% |
| PUT 02:30 UTC | −37,88% | −35,49% |
| PUT 08:00 Londres | −13,97% | −23,02% |

A 00:55 en pagos, 56,64% de acierto, 5 faltantes entre 572 escenarios. Al medio +22,24%, puntas +7,62% (intervalo −1,72 a +17,23%), con 0,5 pip adicional +3,30%, peor demora diaria −3,01%. Con pago 80%, puntas +1,96%. La tasa queda en el límite del margen de 4 puntos sobre el equilibrio del repo. A 1 s +14,27%, a 6 s +2,31%. En 2025 quedó +2,13% y con medio pip adicional −3,81%. No inferir operabilidad.

[Comparación M1](M149.csv). En las mismas 143 fechas con EURJPY disponible, +16,92% en aperturas M1 y +7,62% en ticks con las demoras anteriores. La diferencia de −9,30 puntos (−16,28 a −2,04) mezcla resolución, tiempo y disponibilidad. En 48 se exigían tres pares completos, por eso allí eran 142 fechas recientes. No afirmar un efecto puro de latencia.

### Seguimiento de cartera

[Resumen](CARTERA49.csv) y [series](CARTERA_DIAS49.csv). Correlación diaria de EURJPY y USDJPY de 0,71. A igual exposición total en pagos desde 2023, USDJPY de 47 +15,59%, EURJPY +7,62%, mitad y mitad +11,61%. La caída máxima acumulada con apuesta fija de una unidad por fecha fue 5,30, 4,00 y 4,20 unidades respectivamente. El promedio por demora suaviza la serie. La fila delta sólo mide discrepancia de fuentes. El reparto reduce algo la variabilidad pero concentra el riesgo del fixing. Priorizar verificación prospectiva del pago y liquidación real antes de ampliar la cesta.

## CL · el cambio se concentra en el acierto y las pérdidas

[Descomposición](MEZCLA49.csv) de la primera perforación de 48 durante los días 1–4. CL con multiplicador MCL y fricción adversa del SDK. USD por operación.

| Período | n | Bruto | Neto | Acierto neto | Ganadora media | Perdedora media |
|---|---:|---:|---:|---:|---:|---:|
| Antes de 2023 | 255 | 0,54 | −6,81 | 48,24% | 52,32 | −61,90 |
| Desde 2023 | 63 | 24,08 | 16,73 | 58,73% | 59,16 | −43,66 |

Mantener la mezcla anterior de tipos de entrada daría +17,05 USD recientes. El cambio de composición explica poco. El rechazo pasó de −17,71 a +27,13 (25 casos recientes), la expansión de +0,94 a +9,89 (38). Las pérdidas se achicaron sobre todo en expansión. La muestra no identifica un quiebre estructural ni su causa.

[Pares](PARES49.csv) contra días 5–25 del mismo mes y día semanal y [observaciones](CL_DIAS49.csv). Se excluyen dos fechas sin par en cada etapa. En los 61 pares recientes, neto +11,55 frente a −18,66 (diferencia +30,21, intervalo +10,15 a +52,57). Antes la diferencia fue +1,21 (−12,52 a +14,29). El acierto reciente fue 59,02% contra 42,90%, con rango de los 120 minutos siguientes de 1,09 frente a 1,08 USD por barril. El desplazamiento sobre rango no mejoró. Estas medidas posteriores no son filtros operables. La mejora es compatible con elegir mejor el lado, con pocas fechas y selección previa del corte. No usar para dimensionar riesgo.

## Reproducción

En esta carpeta usar recortar49.py con un archivo mensual ticks_AAAAMM.parquet y un directorio vacío existente como destino. Los meses se obtienen de dias().index // 100. Repetir por mes. Definir EUR49 apuntando a ese destino y EDGELAB_DATOS como en 45. Ejecutar python medir49.py, python cartera49.py y python -m pytest -q test_49.py. Usar las tablas de 47 y 48 de la misma revisión. No subir ticks privados.
