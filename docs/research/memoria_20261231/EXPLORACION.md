# Tanda 43 · Qué reutilizar y qué agrega riesgo

Exploración en DESC. Se revisaron resultados ya medidos en las tandas 41–42 y la matriz de precio. Sin selección en REP ni HOLDOUT. El [plan](IDEAS.md) se escribió con las mediciones anteriores conocidas. El orden de la cola se diseñó después de ver las distribuciones.

## Cómo buscar antes de correr

- Ejecutar `python -m edgelab buscar "oro"` o `python tools/parciales.py USDJPY`. Primero leer los NO_REPETIR vigentes en FACTORES. La búsqueda por activo o mecanismo agrupa hasta seis familias y evita exhibir la mejor hora aislada.
- [Inventario](../PARCIALES.csv) completo de tres fuentes. Cada fila conserva archivo y línea originales. Las 9.711 filas se solapan. Para reproducir, ejecutar `python tools/parciales.py --check`. El cierre regenera el inventario. Para sumar otra fuente, verificar DESC, agregar su adaptador, definir unidades y cortes y probar que cada fila entre una sola vez. La incorporación de fuentes requiere revisión manual.
- [Cola de precio](COLA43.csv) reproducible con `python tools/parciales.py --cola`. Ordena 284 grupos por mediana de mínimo(bruto total medio, pares, impares, desde 2021) dividido por costo medio. Incluye todos los horarios y stops, sin tratar variantes como independientes. Todos los grupos quedan debajo de uno. Primero 6J RUPT3h con 44,66% en 30 celdas. A continuación 6J a 2 y 6 horas. Son la misma exposición. El siguiente mercado es CL a 6 horas con 39,03%. El costo por período se desconoce. Esta clasificación no estima significancia ni rentabilidad futura.
- De 9.147 filas de PRECIO en ATR20 por operación, 3.246 sin bruto positivo, 2.588 con bruto positivo pero algún corte débil, 3.089 SOLO_CONTEXTO y 224 REVISAR_COSTOS. Las últimas tienen neto agregado positivo y bruto positivo en tres cortes que se superponen. Revisar estabilidad neta con costos de cada época, potencia y antecedentes antes de proponer otra prueba. Sólo 26 de las 3.089 cubren al menos 80% del costo medio en el corte más débil incluido el total. Falta el calendario por operación para cruzarlas con la canasta. No convertir la clasificación en orden de entrada.
- Las 560 filas binarias expresan retorno por unidad arriesgada. Bruto a pago 100%, costo por menor pago sobre aciertos. Mínimo entre dos épocas y faltantes perdidos. Las cuatro filas de cartera miden USD netos acumulados, n días con aporte distinto de cero, mínimo de dos épocas y sin los cinco mejores días. Sin bruto ni costo separados. No sumar unidades. Los estados de cartera sólo indican el signo en días rojos del resto.

## Cartera en papel

[Cuatro comparaciones](APORTE43.csv) a igual calendario de 947 días con Espera38. Oro a las 15:54 agrega USD 11.259 con ORB y conserva 5.977 sin los cinco mejores días. En 332 días negativos del resto aporta 3.978 frente a 3.151 de control. Coincide en 72, rescata 23 y agrava 30. ORB con oro suma 12.751 pero resta 4.162 en los 346 días negativos de su propia base frente a +4.286 de control. Agrava 148. La interacción total entre ambas patas es sólo +181 USD considerando desplazamientos por capacidad. Los subconjuntos rojos difieren y se conocen al cierre. El control promedia todos los giros no nulos del aporte dentro de cada mes, conserva exposición total y no es una cartera ejecutable.

Priorizar el seguimiento del oro. Mantener ORB separado en el análisis de riesgo. Próxima decisión útil, simular con y sin ORB a igual presupuesto de pérdida diaria y medir caja a 90 ruedas. No usar el resultado del cierre como filtro. No cambia el resultado de retiros de la [42](../patas_y_binarias_20261231/EXPLORACION42.md).

## Pago incierto

[96 escenarios](PAGOS43.csv) de ocho grupos, tres medias, dos demoras y dos tratamientos del empate. Con pago medio m entre 50 y 92%, fracción ganadora w, la máxima merma frente al pago constante es el mínimo de (m−0,50)w y (0,92−m)(1−w). Equivale a dar a los fallos y empates el mayor pago compatible con esa media. Es una cota de estrés sobre eventos observados. La última columna suma los faltantes como pérdidas aparte.

USDJPY en pagos de Tokio a 300 s, 406 fechas completas y 11 faltantes, empate perdido. A media 70% y demoras uniformes el retorno por apuesta baja de +9,70% a +1,90%, y a −0,79% penalizando ausencias. Con la peor demora diaria y ausencias, −12,30%, −2,56% y +7,18% a medias 70, 80 y 90. Son extremos retrospectivos sobre mid de Dukascopy. Para decidir hace falta registrar en demo el pago cotizado antes de la orden, precio de entrada, vencimiento, demora y rechazos de cada evento, incluidos los omitidos.

Reproducir con `python docs/research/memoria_20261231/auditar.py` y luego `python tools/parciales.py --write`. Pruebas en test_memoria43.py.
