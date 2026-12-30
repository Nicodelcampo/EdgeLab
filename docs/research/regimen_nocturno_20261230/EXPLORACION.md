# ¿Cuándo ayuda la prima nocturna?

EdgeLab · Tanda 35 · Swing · Sólo DESC · 130 meses entre enero de 2008 y septiembre de 2026

**Mantener el mínimo de siete de Nasdaq en simulación.** La prima positiva mejora la media de IBS, pero no se generaliza a todas las reversiones. Ampliar la canasta hasta 5,65 operaciones mensuales exige sostener posiciones muy relacionadas. Frente a la pareja de IBS y mínimos, el aumento de frecuencia aportó USD 105 en toda la muestra.

## Qué pasa al exigir prima positiva

Se compara cada estrategia contra ella misma sin filtro. Cada índice puede mantener una posición. Las medias son USD netos por micro equivalente. El cambio mensual incluye señales perdidas y nuevas, con meses sin actividad.

| Entrada | Sin filtro | Con prima | Cambio USD/mes | Intervalo exploratorio 95 % |
|---|---:|---:|---:|---:|
| Mínimo de siete | 9,68 | 30,88 | +44,31 | −34 a +135 |
| IBS inferior a 0,10 | 16,61 | 26,76 | +6,70 | −80 a +97 |
| Lunes bajista | 44,36 | 21,83 | −63,73 | −179 a +28 |
| Dos caídas | 14,88 | 11,38 | −33,56 | −172 a +71 |
| Otras entradas sin mínimo propio y con siete ruedas | 23,19 | 13,21 | −41,20 | −124 a +35 |
| Unión de las cuatro | 11,07 | 16,26 | +6,41 | −117 a +130 |

La prima incrementó el resultado total de IBS en USD 871. Al quitar los tres meses más favorables a ese cambio, la diferencia fue −5.318. Todos los intervalos del aporte del filtro cruzan cero. El resultado es compatible con un rebote condicionado por ventas extremas, pero también con efectos concentrados en pocos meses. No usar el filtro en todas las estrategias.

## Cuánto se gana al sumar señales

Todas las filas siguientes exigen prima positiva. Cada contrato representa un micro. La caída se mide al marcar posiciones abiertas a las 15:55 cada rueda. La columna sin cinco excluye las cinco fechas de entrada más rentables, agrupando todos sus contratos.

| Canasta y máximo simultáneo | N | Ops/mes | Fechas/mes | Neto USD | Sin cinco USD | Caída USD | Sharpe |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mínimo × 4 | 332 | 2,55 | 1,52 | 10.252 | 5.391 | 1.958 | 0,54 |
| Mínimo o IBS × 4 | 511 | 3,93 | 2,15 | 11.832 | 5.908 | 5.469 | 0,66 |
| Cuatro señales × 1 | 319 | 2,45 | 2,45 | 3.449 | −841 | 3.101 | 0,24 |
| Cuatro señales × 2 | 552 | 4,25 | 2,88 | 6.260 | 311 | 3.968 | 0,30 |
| Cuatro señales × 4 | 734 | 5,65 | 3,12 | 11.936 | 4.528 | 6.452 | 0,55 |

- **Sumar IBS al mínimo** agregó 213 operaciones y desplazó 34. Aportó USD 1.580 en total, pero restó 1.655 desde 2022. El diagnóstico posterior de IBS con siete ruedas disponibles y sin mínimo reunió 104 operaciones en 63 fechas. Sacando las cinco mejores fechas perdió 286.
- **Agregar lunes y dos caídas** sumó 311 entradas por USD 2.292 y desplazó 88 por USD 2.187. El promedio incremental fue USD 0,81 al mes, con intervalo de −57 a +56. La caída aumentó USD 983. En el 59 % de las ruedas con exposición hubo más de una posición. El peor día de la unión perdió USD 2.191. Al sumar mínimos de cada instrumento aunque ocurran en minutos distintos, la caída conservadora frente a máximos de cierre llega a 6.730. Ese cálculo no reproduce límites intradía de una prop.
- **Qué sí pasó la unión**. USD 16,26 por operación, 14,83 con costo adverso y 16,37 demorando un minuto la entrada. Medias de 3,78, 34,54 y 24,84 en 2008–17, 2018–21 y desde 2022. Superó el control en 16,53 puntos básicos por operación. Proyecta 215 operaciones en 38 meses REP por calendario. Son 405 fechas completas en DESC y 20 operaciones con horizonte incompleto excluidas del resultado. La exposición simultánea y la concentración reducen la información independiente. La frecuencia formal alcanza, la mejora incremental sigue incierta.
- **Decisión**. No ampliar la cartera real ni abrir reservas. Registrar en papel cada señal de IBS que aparezca fuera del mínimo de siete y cuánto riesgo comparte con la cartera. Priorizar completar los huecos M1 antes de elegir una regla para validación.

## Método reproducible

Se adaptan IBS y Turnaround Tuesday del lote 1 de Carril 2 a la ejecución de la tanda 34. Índices ES, NQ, YM y RTY a las 15:55 NY. El lunes debe cerrar por debajo del viernes con IBS inferior a 0,50. Dos caídas requieren tres cierres consecutivos decrecientes. El mínimo compara el cierre de las 15:54 con seis previos. La prima es la media de 60 retornos anteriores de 18:30 a 09:30, excluyendo la noche actual. Salida IBS superior a 0,50 o tres ruedas. Sin stop ni reentrada el día de salida. Si falta capacidad se prioriza NQ en mínimo propio y luego menor IBS. Los horizontes incompletos ocupan lugar. Se excluyen ventanas de empalme, cortes y sesiones cortas según el panel de la tanda 34. La prima acumula observaciones DESC discontinuas.

39 simulaciones iniciales y 12 diagnósticos de capacidad, con controles repetidos. El control promedia retornos de fechas completas del mismo índice, signo de prima y mes con la misma salida. Incluye la fecha elegida. El Sharpe anualiza sumas mensuales de puntos básicos de nominal por mes de entrada. Los micros difieren en nominal. No se equipara riesgo entre carteras. El intervalo de cada diferencia usa 10.000 remuestreos pareados de meses sin corregir dependencia entre meses ni búsqueda. Los valores p de los CSV son descriptivos. No se modelan swaps, margen, ejecución real de micros ni costos de evaluaciones.

En el entorno de EdgeLab, ejecutar en esta carpeta python transferencia.py, python riesgo.py y python incremental.py. Se reutiliza el panel de swing_prima_relativa_20261230. RESULTADOS incluye cada mercado, LIMITES y CURVAS miden exposición, INCREMENTAL contabiliza entradas desplazadas. Las operaciones quedan en OPS.csv.gz y LIMITES_OPS.csv.gz. REP, HOLDOUT y terminal siguieron cerrados.
