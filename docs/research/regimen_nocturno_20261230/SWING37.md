# Los lunes y la apertura siguiente

EdgeLab · Tanda 37 · Swing en índices · 130 meses DESC de enero de 2008 a septiembre de 2026

**Seguir en simulación la pareja con salida de los lunes a las 09:30.** La canasta produjo USD 18.053 netos con una caída máxima de USD 3.352 entre marcas diarias. La mejora frente a la pareja depende del período desde 2022. Falló el requisito previo de aportar en las tres épocas. No pasar a validación ni a dinero real.

## Qué cambia al operar los lunes

Se mantiene la compra del mínimo de siete cierres o IBS inferior a 0,10 con prima nocturna positiva. La prima es el promedio de los 60 retornos previos de 18:30 a 09:30, sin la noche de la señal. El IBS indica dónde quedó el cierre dentro del rango desde las 09:30, con cero en el mínimo. La base sale al recuperar IBS superior a 0,50 o después de tres ruedas. Se opera a las 15:55 de Nueva York con la información disponible hasta las 15:54.

Si el lunes cierra por debajo del viernes, IBS es inferior a 0,50 y la prima es cero o negativa, comprar un micro del índice elegible a las 15:55. **Cerrar únicamente esa posición adicional a las 09:30 de la siguiente rueda.** No reabrir ese mercado en el día de salida. Sin stop. Hasta una posición por índice en ES, NQ, YM y RTY. Si hay competencia por capacidad se priorizan los mínimos con prima positiva, después IBS extremo y por último el lunes. Se conserva el calendario de la tanda 35, con exclusión de empalmes, días cortos y cruces de bloques.

| Con cuatro plazas | Operaciones | Ops/mes | Neto USD | Caída diaria USD | Sharpe |
|---|---:|---:|---:|---:|---:|
| Pareja original | 511 | 3,93 | 11.832 | 5.469 | 0,66 |
| Cuatro señales de la tanda 35 | 734 | 5,65 | 11.936 | 6.452 | 0,55 |
| Pareja y lunes de prima no positiva con salida IBS | 575 | 4,42 | 20.094 | 6.190 | 0,70 |
| Pareja y todos los lunes bajistas con salida IBS | 664 | 5,11 | 20.600 | 5.215 | 0,59 |
| Hasta un lunes adicional con salida IBS | 551 | 4,24 | 15.857 | 5.741 | 0,65 |
| Lunes adicional hasta las 15:55 siguientes | 579 | 4,45 | 15.235 | 6.710 | 0,65 |
| Lunes adicional hasta las 09:30 siguientes | 579 | 4,45 | 18.053 | 3.352 | 0,76 |

La última comparación conserva exactamente las entradas y las plazas ocupadas de la salida a las 15:55 siguientes. Salir a la apertura ahorró USD 2.818 de pérdida diurna. En la versión con salida IBS, mantener más allá de la primera rueda aportó USD 5.293. Sin las entradas del 7 de abril de 2025, esa prolongación perdió USD 1.215. Limitar a un solo lunes dejó apenas USD 29 netos en esa pata al quitar dicha fecha. Reservar un cupo para futuros mínimos redujo la frecuencia a 4,30 y la caída apenas cambió, de USD 6.190 a USD 6.179.

## Cuánto depende de unas pocas fechas

La estrategia con salida a las 09:30 sumó 72 operaciones nuevas, de las cuales 71 fueron lunes adicionales, y desplazó cuatro operaciones que perdían USD 697 en total. El incremento neto de la cartera fue de USD 6.221. La pata del lunes explica USD 5.283 y las demás diferencias provienen de cambios en la ocupación de plazas.

| Época | Entradas adicionales del lunes | Media en puntos básicos de nominal | Aporte de la cartera frente a la pareja, USD |
|---|---:|---:|---:|
| 2008–2017 | 27 | −19,16 | −46 |
| 2018–2021 | 6 | −9,43 | −175 |
| Desde 2022 | 38 | +63,69 | +6.442 |

- Los 71 lunes operados por instrumento corresponden a **44 fechas**. La pata ganó USD 332 en ES, 2.911 en NQ, 542 en RTY y 1.498 en YM. El resultado simultáneo de índices correlacionados no ofrece cuatro confirmaciones independientes.
- Sin el 7 de abril de 2025, la ventaja de la cartera sobre la pareja fue USD 3.909. Sin sus cinco mejores fechas incrementales quedaron USD 748. Al excluir las cinco mejores fechas propias de la pata lunes quedaron apenas USD 72. La canasta completa sin sus cinco mejores fechas de entrada conservó USD 10.476. Son tres preguntas distintas.
- Los lunes superaron en 33,44 puntos básicos el retorno medio de otras noches elegibles del mismo mes, mercado y signo de prima. La prueba unilateral de signos por mes dio p = 0,0735. Ese control incluye otros días de la semana. El intervalo descriptivo del incremento medio mensual de la cartera fue de USD 11 a 99 con 10.000 remuestreos de meses. La selección posterior, la dependencia temporal y la concentración reciente impiden interpretarlo como validación.
- Se probaron 16 configuraciones iniciales con topes de dos y cuatro, dos controles posteriores y una salida adicional. Con dos plazas la regla inicial sólo alcanzó 3,28 operaciones mensuales. La salida a las 09:30 se eligió después de observar la descomposición. No se eligió una fecha de inicio favorable.

## Ejecución y riesgo

Hay 579 operaciones completas en 312 fechas, 2,40 fechas mensuales. Otros 14 horizontes incompletos consumen capacidad y se excluyen del resultado. Se proyectan 169 operaciones en 38 meses REP sólo por calendario. La estimación neta fue USD 31,18 por operación y USD 29,74 con fricción adversa. Se cotejaron entrada y apertura de las 71 operaciones del lunes con M1. Demorar un minuto ambas puntas dejó USD 5.257 en esa pata. En la base la demora sólo afecta la entrada.

La caída usa el valor de la cartera a las 15:55, con los lunes ya liquidados a la apertura. La peor rueda perdió USD 2.122. Al sumar mínimos intradiarios que pueden ocurrir a distintas horas, la pérdida máxima respecto de picos de cierre llega a USD 3.932. No representa la pérdida máxima frente a picos intradía. El Sharpe anualiza sumas mensuales de puntos básicos sobre nominal por mes de entrada. Los contratos tienen tamaños distintos y se aproximan micros con precios de futuros grandes. No se modelan margen, swaps de CFD, límites de firma ni retiros.

**Decisión de seguimiento.** Registrar en paralelo la pareja sin lunes y la versión de apertura a igual capacidad. Separar el resultado de cada nueva fecha y revisar el deslizamiento a las 09:30. Resolver huecos M1 antes de una decisión sobre reservas. REP, HOLDOUT y terminal permanecen cerrados.

## Reproducción

En el entorno de EdgeLab con requirements/calendarios-swing.txt, desde esta carpeta ejecutar en orden python lunes37.py, python partes37.py y python apertura37.py. El último reutiliza COTEJO37.csv. Para volver a extraer precios, usar M1_DIR con los cuatro parquet no ajustados y python apertura37.py --m1. Se incluyen los tres planes previos, operaciones y marcas. El recuento independiente se obtiene desde la raíz.

```sh
python -m edgelab encaje --cuenta swing_prop --periodo-a5 2008-01 2026-09 --ops-desc docs/research/regimen_nocturno_20261230/APERTURA_OPS.csv.gz
```
