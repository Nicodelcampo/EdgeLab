# ¿Cuándo atraviesa el precio un vacío de volumen?
Estado: EXPLORACION. Sólo DESC. Plan 3ab4d0db, contextos 9ab3b5ae, antes de observar resultados.

**La pista más interesante fue el regreso al precio más negociado tras una mañana direccional, sin aceleración de volumen.** El cruce subió 7,34 puntos porcentuales frente a zonas normales comparables. El resultado fue sensible al método de reparto del volumen y a la cantidad de fechas independientes. No se encontró evidencia estable de mayor velocidad. No se nomina una estrategia.

## Cómo leer los ocho estados

El POC es el centro de la zona con más volumen estimado en la mañana. Mañana direccional significa desplazamiento absoluto de apertura a cierre de al menos la mitad del rango de esas dos horas. Volumen creciente significa que la media de los últimos tres minutos, incluido el cruce, supera la de los quince anteriores. El contraste de cada fila ajusta también por tiempo histórico en la zona. Se excluyen entradas al POC mismo.

| Mañana | Dirección | Volumen creciente | Entradas en vacío | Cruza | Control | Diferencia en puntos |
|---|---|---|---:|---:|---:|---:|
| Ida y vuelta | Se aleja | No | 1.111 | 32,0 % | 30,2 % | +1,7 |
| Ida y vuelta | Se aleja | Sí | 518 | 36,9 % | 32,1 % | +4,8 |
| Ida y vuelta | Hacia POC | No | 803 | 33,6 % | 29,3 % | +4,3 |
| Ida y vuelta | Hacia POC | Sí | 345 | 38,8 % | 35,1 % | +3,8 |
| Direccional | Se aleja | No | 736 | 22,8 % | 25,4 % | −2,6 |
| Direccional | Se aleja | Sí | 261 | 26,4 % | 24,0 % | +2,4 |
| Direccional | Hacia POC | No | 562 | 30,6 % | 23,3 % | +7,3 |
| Direccional | Hacia POC | Sí | 230 | 23,5 % | 26,6 % | −3,1 |

Las diferencias se calculan antes del redondeo. El estado 6, séptima fila, fue el único con q menor a 0,10 tras ajustar por los ocho contrastes de cruce (q 0,038). En 562 entradas de 270 fechas, el rechazo siguió siendo el desenlace más común, 66,2 % frente a 73,1 %. El paso en tres minutos fue 19,4 % frente a 14,7 %. La duración hasta salir por cualquiera de los lados fue 2,83 contra 2,80 minutos. Cruzar más y salir más rápido son preguntas diferentes.

## Qué resiste los controles

- Sin contexto, 71.417 entradas emparejadas dieron 37,28 % frente a 37,30 %. Con contexto y sin controlar tiempo, 57.859 dieron apenas +0,10 puntos. Al exigir tiempo comparable quedaron 4.566, con +2,47 puntos (IC aproximado de 95 % de +0,66 a +4,29). Son muestras distintas. La reducción de cobertura impide atribuir toda la diferencia al volumen.
- En el estado 6 hubo +7,1 puntos hasta 2019 y +7,8 desde 2020. Nasdaq +14,8, S&P +12,6, Dow +8,9, crudo +15,7 con sólo 18 observaciones, Russell −1,1 y oro −2,7. Diagnósticos posteriores. La diferencia entre estados 6 y 7 fue +10,5 puntos, sin ajuste por selección. Ninguno de los tres factores aislados tuvo una interacción concluyente al 95 %.
- La definición de valle local conservó +7,7 puntos en el estado 6. Con todo el volumen en el precio típico de cada vela pasó a −0,3. Al requerir tres fechas distintas de control quedaron 198 entradas en 111 fechas y +1,5 puntos (intervalo −6,7 a +9,7). Con tiempo en décimas y cuarto del rango sólo quedaron 39 entradas. Limitando desde el inicio a una observación por estado, mercado y día no hubo suficientes controles en ese estado.
- Primeras entradas y reentradas en el conjunto de estados, comparadas por separado. Sólo 39 primeras entradas emparejadas, insuficientes. En 3.558 reentradas la diferencia fue +2,2 puntos, intervalo +0,2 a +4,2. Se considera primera la primera entrada adyacente observada tras congelar el perfil. No se infiere que la zona nunca antes haya sido tocada.

## Diseño reproducible

530.110 entradas de cierre, 2.513 fechas distintas. ES, NQ, YM, GC y CL desde 2008 según cobertura y RTY desde 2017. Sólo sesiones con 385 barras de 09:30 a 15:54 NY, sin ventanas de empalme. La cobertura posterior es una limitación. Se analizaron 1.817 sesiones de ES, 2.125 de NQ, 2.106 de YM, 1.004 de RTY, 1.574 de oro y 719 de crudo. Las observaciones se solapan y no equivalen a operaciones independientes.

1. Se congela a las 11:30 el rango de 120 velas en 16 intervalos de al menos dos ticks. Cada vela reparte volumen uniformemente entre todos sus ticks de mínimo a máximo. Para estimar tiempo se distribuye una unidad por vela igual. Densidades divididas por la media de las 16 zonas. Vacío relativo si la densidad es positiva y menor a 0,5. Normal desde 0,5 hasta menos de 1,5. Densa desde 1,5. No hubo entradas interiores de volumen exactamente cero. No medimos liquidez pendiente del libro.
2. Entre 11:30 y 15:44, tras un cierre en una zona interior desde la contigua, se miran los diez cierres siguientes. Salir primero por el borde opuesto es paso y por el de entrada es rechazo. Sin salida se censura en diez. Quedan fuera los saltos que recorren toda la zona sin cerrar dentro y los movimientos intraminuto invisibles. Esto puede ocultar los recorridos más veloces.
3. Mismo mercado, año, hora, dirección, tercio de penetración y tercil de rango medio de cinco minutos relativo al ancho. Se añaden los ocho estados y, en la comparación central, franjas de tiempo relativo delimitadas por 0,25, 0,5, 0,75, 1, 1,5 y 2. Se exigen tres controles normales por celda y se ponderan para igualar la composición de las entradas en vacío. Los intervalos agrupan por mes calendario entre todos los mercados. Sólo se corrigen los ocho contrastes principales de paso.
4. Los antecedentes perfil_hondo_20261226 e INFORME_CORREDORES_VACIO_VELOCIDAD_2026-09-15 estudian filtros y corredores de absorción con definiciones diferentes. Este diseño mide comportamiento condicional sin calcular rentabilidad. No se aplican mínimos de operaciones de estrategia a eventos físicos. Antes de un backtest corresponde contar oportunidades ejecutables y pasar encaje.

## Qué verificaron los ticks

Se cruzaron 238 sesiones con agregados de transacciones de 60 segundos procedentes del contrato aprobado. Se exigieron 120 cierres idénticos en ticks. Dow 88, oro 65 y Russell 85. El volumen M1 coincidió exactamente en más del 99,7 % de los minutos por mercado. Al sustituir volumen por número de transacciones con la misma geometría, 941 de 954 vacíos siguieron clasificados como tales. Ambas medidas comparten la aproximación de precio y no son independientes. Faltan ticks individuales para verificar en qué niveles ocurrió el volumen y el orden exacto de los cruces.

**Siguiente experimento.** Con transacciones individuales DESC, comparar los mismos 16 intervalos negociados realmente con los estimados, incluyendo falsos positivos y saltos. Con M1, contrastar el estado 6 contra 7 por fecha, con niveles de tiempo y ubicación comparables y un solo primer contacto por zona, antes de ensayar entradas.

## Archivos

CONTRASTES8.csv contiene resultados e intervalos, SENSIBILIDAD8.csv los controles posteriores y TICKS8.csv las comprobaciones por fecha. PERFIL8.parquet se genera localmente. Desde esta carpeta dentro de EdgeLab con los datos de tandas anteriores se reproduce así.

```bash
export M1_DIR=/tmp/m1 FLUJO_DIR=/tmp/out/out
python perfil8.py
python contraste8.py
python sensibilidad8.py
python -m pytest -q test*.py
```
