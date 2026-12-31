# Tanda 44 · Riesgo equiparado y reconstrucción de ventajas parciales

**Decisión en DESC.** Mantener ORB para evaluación en papel junto al oro, sin comprar una evaluación. Priorizar la verificación del petróleo. El yen pierde su atractivo al controlar cambios de contrato. No se abre REP ni HOLDOUT. [Plan y extensión](IDEAS.md).

## Espera38 y oro 15:54 con y sin ORB

Sobre las 433 ruedas hasta 2022, igualar la pérdida media de los peores 5% de pisos diarios a USD 655,70 requirió multiplicar la variante con ORB por 0,936656 y la otra por 1. Aplicados sin recalibrar a las siguientes 514 ruedas DESC, esos tamaños dan pérdidas de cola de USD 766 y 798. El tamaño es teórico y fraccionario. Los historiales se usaron antes para investigar, de modo que el segundo período tampoco es confirmatorio.

[32 simulaciones](RIESGO44.csv) con el simulador de la 42, 10.000 caminos por caso, bloques de diez días, semilla 40. Proporción de caminos con algún retiro y caja final positiva a riesgo equiparado en calibración.

| Escenario | Sin ORB a 90 | Con ORB a 90 | Sin ORB a 252 | Con ORB a 252 |
|---|---:|---:|---:|---:|
| FTMO Swing histórico | 0% | 0,04% | 10,66% | 30,89% |
| FTMO Swing estrés | 0% | 0% | 0,77% | 2,89% |
| Dos pasos histórico | 0% | 0,08% | 15,05% | 37,57% |
| Dos pasos estrés | 0% | 0% | 1,31% | 4,15% |

En Swing con ORB a 252 ruedas la caja media pasa de +605 a −501 USD en estrés y la mediana es −580 en ambos. Se heredan fricción adversa y quita de la mitad del bruto medio positivo por regla de la 42. Dos pasos es una referencia matemática, sin verificar compatibilidad operativa. Los caminos remuestreados no son evidencia independiente ni probabilidades garantizadas.

## Auditoría completa de la lista de la 43

[Matriz](MATRIZ44.csv) con las 3.313 filas de precio seleccionadas en la 43. La clave fila remite a la línea original de PRECIO.csv, incluida la cabecera. De 16 futuros locales se recuperaron 3.949.095 resultados por operación en 1.753 celdas. Se mantienen pendientes 175 positivas y 1.385 parciales de Dukascopy por falta del M1 completo y respuesta 403 del listado de Kaggle. No se sustituyeron por recortes de Tokio. El programa actual sólo implementa NT8.

- De las 49 positivas, 45 siguen positivas al recalcular y 14 lo son hasta 2022 y desde 2023. De 1.704 parciales, 9 quedan positivas y sólo una en ambos cortes. Ninguna de las 1.753 cubre el doble de costo en promedio.
- Las liquidaciones por sesión son reconstrucciones. Sólo 593 conteos coinciden exactamente con PRECIO. Las diferencias llegan a 149 operaciones en 6B. Se usa el historial local disponible y un rango previo de 20 ruedas DESC, sin rellenar reservas. No se ha aislado la causa de cada discrepancia.
- bruto44, costo44, neto44, cortes y doble están en ATR20 por operación. corr compara retornos diarios normalizados con dólares de la cartera en el calendario común (806 a 946 ruedas). rojos y control son sumas en ATR en días negativos de la cartera y bajo rotación mensual de la misma serie. sin5 quita los cinco mejores días comunes. Las ruedas sin señal se conservan en cero. Las fechas de sesión se alinean con el día de Praga de igual fecha, aproximación para las operaciones que cruzan medianoche. No se descuentan órdenes desplazadas ni se usa el resultado del cierre para decidir.

## El stop de la vela de entrada cambia el resultado

[42 rupturas](MINUTO44.csv) de las 49 candidatas positivas originales. En 15 minutos quedaron positivas 39, en M1 sólo 5, con iguales conteos de operaciones. Se cambian a la vez resolución, precio de activación y ejecución del stop. No es posible atribuir toda la diferencia a una sola causa. En M1 sólo las filas 693 y 697 quedan positivas en ATR en ambas épocas. Se estudian a posteriori en [USD por contrato](YEN44.csv) con [operaciones](YEN_OPS44.csv.gz).

- 6J, fila 697. Rango de 18:00 a 00:00 NY, ruptura en las tres horas siguientes, stop de un rango, salida a las 16:00 como máximo. 1.670 operaciones. Neto medio +17,85 USD a costo base y +5,35 adverso. En las 944 ruedas comunes con la canasta opera 609 días, correlación +0,008. Con costo adverso suma 8.358 USD, pero sin los cinco mejores días pierde 2.938 USD. En días negativos de la canasta resta 3.577 USD frente a +3.120 del control.
- 6J, fila 693. Con tres horas de rango, 2.205 operaciones. Aunque el ATR resulta positivo en ambos cortes, con un contrato desde 2023 pierde 1,11 USD por operación a costo base. No priorizar.

Queda pendiente verificar contratos individuales, ticks y capacidad de cuatro contratos. Sin nueva búsqueda horaria. Los resultados de 6J son una suma aislada y no implican que se pueda agregar ese importe a la cuenta.

## Auditoría adicional de empalmes y petróleo

**Este control cambia la lectura inicial del yen.** En [los cinco mejores días comunes](EXTREMOS44.csv), el 07/12/2023 y 09/03/2023 hay saltos entre barras consecutivas disponibles de 199 y 216 ticks. Sin contratos individuales se desconoce su causa. Ver también [meses trimestrales completos](MESES44.csv). Excluyendo todas las fechas de posible empalme de 6J según CALENDARIO del repositorio (días 4 a 18 de marzo, junio, septiembre y diciembre), la fila 697 pasa de +8.358 a −3.898 USD adversos en las fechas comunes. En la [historia completa filtrada](YEN_K68.csv) promedia +4,71 USD adversos pero pierde 9.734 USD sin los cinco mejores días. No incorporarla.

La [misma exclusión por instrumento](MATRIZ_K68.csv) aplicada a los resultados de 15 minutos de las 1.753 filas deja 155 positivas, 90 positivas en ambas épocas y 16 positivas al doble de costo, todas CL. Se quitan sesiones completas de posible empalme. El ATR sigue siendo el de la reconstrucción. Para CL se excluyen días 5 a 25 de todos los meses, lo cual selecciona un efecto de calendario y descarta mucho más que los empalmes reales.

[Diagnóstico adicional del crudo](CL44.csv) y [todas las operaciones](CL_OPS44.csv.gz). Entre las 16 celdas seleccionadas a posteriori hay 15 rupturas reevaluadas con M1 y una continuación con sus precios originales. Usan precios CL y costos y multiplicador MCL, una aproximación incluso antes de existir el micro. Los 20 controles rotan la máscara mensual entre operaciones conservando n por mes. Son comparaciones descriptivas solapadas. Seis celdas quedan positivas al doble de costo en USD. Ninguna de las 16 suma desde 2023 con fricción adversa y sin sus cinco mejores operaciones.

Ejemplo para investigar en conjunto con las filas vecinas, sin elegir la mejor. Fila 1029, ruptura del rango previo de seis horas desde 09:30 NY, stop de medio rango y cierre máximo 16:00. 675 operaciones, +7,03 USD por operación base y +1,68 al doble de costo, correlación −0,035. En las 135 recientes promedia +3,32 adverso y suma −621 USD sin las cinco mejores. La próxima prueba es distinguir inicio y fin de mes de los vencimientos reales con contratos individuales y comprobar precios del micro. No se propone sumar esta pata.

## Reproducción

Desde la raíz, con M1_DIR apuntando a los parquet NT8 sin ajuste, ejecutar en orden riesgo44.py, recuperar.py, minuto44.py, yen44.py, extremos44.py, empalmes44.py y petroleo44.py desde esta carpeta con Python. Las barras NT8 se sellan al cierre. Se excluyen meses ajenos a DESC antes de construir las series. SESIONES44.parquet se regenera localmente y queda fuera de Git según .gitignore. Contiene fila, sesión, bruto y costo en ATR. La versión entregada tiene SHA256 1b67659102fdf8b954aab2df8d356eef1d0fc7c8c9cd524bc0276a24c32ead70. Los tests no requieren los datos privados.
