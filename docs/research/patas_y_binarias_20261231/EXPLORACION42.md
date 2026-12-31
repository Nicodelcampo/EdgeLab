# Qué agrega el oro cuando ya opera ORB y cuánto importa la demora en Forex

Estado: EXPLORACION. Sólo DESC. No se abrieron REP, HOLDOUT ni terminal. [Plan y enmienda](PLAN42.md).

**Decisión.** Mantener en papel Espera38 con ruptura, ORB y oro con salida programada a las 15:54 NY. No comprar una evaluación. Para binarias priorizar la comparación en demo de USDJPY a cinco minutos. Usar GBPUSD para observación de fin de mes, con poca muestra. Las dos investigaciones son independientes y las binarias no financian la simulación de la prop.

## Canasta · 46 meses discontinuos, 2020 a septiembre de 2026

| Espera38 con ruptura | Neto USD | Caída M1 USD | Caída al cierre USD | Sharpe mensual anualizado | Meses rojos |
|---|---:|---:|---:|---:|---:|
| Sin extras | 26.308 | 3.235 | 2.176 | 2,11 | 11 |
| Con oro hasta 15:54 | 37.386 | 3.171 | 2.439 | 2,55 | 8 |
| Con ORB | 38.878 | 4.867 | 3.177 | 2,27 | 11 |
| Con ORB y oro hasta 15:54 | 50.137 | 4.500 | 2.848 | 2,59 | 10 |
| Con ORB y oro original | 50.665 | 4.548 | 2.838 | 2,63 | 9 |

**¿Qué suma?** Frente a la misma cartera con ORB sin oro, la versión con corte horario agrega USD 11.259. Conserva USD 5.977 al sacar los cinco mejores días de contribución. Suma USD 3.290 hasta 2022 y 7.969 después. Aporta USD 459 en los diez peores días de la referencia con ORB. La media es USD 245 por mes, intervalo descriptivo de USD 79 a 422 al remuestrear meses. Entran 198 operaciones de oro y 582 de ORB, una menos que antes. El aporte incluye ese desplazamiento. Sin ORB la caída M1 es menor, pero sumar oro empeora la caída al cierre en esa comparación.

**¿Por qué limitar el horario?** La base 37 puede tomar cuatro índices a las 15:55 con el oro abierto. Ocurrió cuatro días, tanto con ORB como sin ORB. El registro deja ambas configuraciones como excede_tope, con sus ocho incidencias y sin atribuirles retornos de cartera. La base 38 original respetó el máximo histórico, sin garantía futura. El corte uniforme se decidió después de detectar la falla. Se sale al open M1 de las 15:54 salvo salida anterior, sin mirar qué índices van a entrar. La caída M1 omite movimientos dentro de la vela. Se usan precios GC, costos de MGC y exposición neta por mercado. Verificar la ejecución del micro y el neteo con el proveedor antes de cualquier decisión.

Con el modelo de la tanda 40, tamaño original, FTMO Swing de USD 100.000 y costo supuesto de USD 580, la versión con ORB y oro a 15:54 obtuvo **0 de 10.000 caminos con retiro y caja positiva a 90 ruedas**, tanto histórico como en estrés. A 252 ruedas, 20,77 % y caja media de USD 142 en histórico caen a 1,15 % y −USD 551 con media bruta positiva reducida a la mitad y costos adversos. Son escenarios de bloques de diez ruedas, sin CFD ni swaps reales. La ganancia de la simulación histórica de futuros no determina la probabilidad de cobro.

## Forex · Observaciones emparejadas por fecha

Se usa una sola apuesta teórica por fecha. Con peso uniforme se promedian los pagos de demoras de 1, 2 y 5 segundos. El peor resultado elige adversamente el peor de los tres en cada fecha y sólo cuantifica fragilidad. Se usan precios medios de Dukascopy, sin asumir que coinciden con los del proveedor. El 70 % es una sensibilidad con empate perdido. El 90 % es el supuesto solicitado con devolución. Valores en porcentaje de la apuesta por evento.

| Evento | Plazo | Fechas comunes | Sin las tres demoras | Media 90 % | Media 70 % | Peor demora 70 % | Control 70 % uniforme |
|---|---:|---:|---:|---:|---:|---:|---:|
| USDJPY pago japonés | 300 s | 406 | 11 | +23,19 | +9,70 | −0,76 | −14,26 |
| USDJPY pago japonés | 5 s | 417 | 0 | +19,02 | +4,64 | −44,15 | −9,55 |
| GBPUSD Londres fin de mes | 300 s | 37 | 4 | +40,36 | +25,59 | +19,46 | −12,54 |
| EURUSD Londres fin de mes | 300 s | 41 | 0 | +12,03 | −0,49 | −4,63 | −16,49 |

Usar DEMORAS42 para los decimales completos. Al 70 % y contando faltantes como pérdidas, la media uniforme cae a +6,8 % en USDJPY a 300 s y +13,3 % en GBPUSD. El pago de equilibrio para USDJPY a 300 s pasa del 54,96 % en la mezcla al 71,31 % en el peor caso. GBPUSD tiene sólo 37 días completos en nueve años. Londres hereda el filtro de hábiles japoneses de la tanda 41 y usa fin de mes de lunes a viernes. Hay que contrastarlo con el calendario británico. Los controles incluyen otros días y no equivalen a una prueba fuera de muestra.

## Registro y reproducción

- [REGISTRO42.csv](REGISTRO42.csv) localiza 1.792 filas de la tanda 41 y 660 de la 42 por tabla, línea, dimensiones, métrica y unidad. Hay diez tablas resumen. Las filas incluyen controles, cortes de fechas, simulaciones, incidencias y supuestos correlacionados. No son 2.452 estrategias ni ensayos independientes.
- [ARCHIVOS42.csv](ARCHIVOS42.csv) incluye filas y SHA-256 de las 74 tablas fuente en ambas carpetas, con 56 antecedentes, siete archivos de detalle, diez resúmenes y la plantilla sin resultados. Los índices no se incluyen a sí mismos. La plantilla de demo no acredita ejecuciones.
- [CONJUNTO42.csv](CONJUNTO42.csv) incluye 12 combinaciones, diez medidas. [EXCESOS42.csv](EXCESOS42.csv) explica las dos excluidas. ADMISION42.csv.gz conserva las candidatas de oro e intradía, aceptadas o rechazadas según la regla, incluso en combinaciones inválidas. Las entradas swing se reconstruyen de OPS38 y OPS38F. DIAS42.csv.gz guarda los recorridos diarios admitidos y [RETIROS42.csv](RETIROS42.csv) los 80 escenarios. [DEMORAS42.csv](DEMORAS42.csv) conserva las 560 filas de ejecución incluyendo controles.
- Desde esta carpeta ejecutar `python demoras42.py`, `M1_DIR=/ruta/m1 python conjunto42.py`, `python registro42.py --write`, `python registro42.py` y `python -m pytest -q test_41.py test_42.py`. Para contrastar los archivos publicados sin regenerarlos, usar sólo los dos últimos comandos. La comprobación exige ambas carpetas completas. Los resúmenes de la tanda anterior se explican en [EXPLORACION.md](EXPLORACION.md).
