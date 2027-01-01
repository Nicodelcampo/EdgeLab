# Tanda 50 · binarias en Forex y contexto del crudo

Estado: EXPLORACION. [Plan y ampliación](IDEAS.md). Sólo DESC, misma selección de 520 fechas de 49 en 25 meses de marzo de 2023 a julio de 2026. No es una confirmación independiente. Intervalos descriptivos al 95% por 10.000 remuestreos de meses sin ajuste por búsqueda. No promover a dinero real.

## Datos disponibles

Catálogo privado de Kaggle consultado por actualización con paginación, 71 entradas. Para esta prueba, archivos mensuales de ticks con hora UTC en nanosegundos, bid y ask de [GBPJPY](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-forex-gbpjpy-ticks-2326-20261231), [EURGBP](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-forex-eurgbp-ticks-2326-20261231) y [EURJPY](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231). Cada conjunto tiene 45 meses de ticks y 45 S1. Se extrajeron sólo ventanas DESC de 25 meses por par, 75 archivos en total. No figuraba AUDJPY en ticks. USDJPY reutiliza los recortes de 41. En octubre de 2024 hubo 189 ticks cruzados el día 10, sin efecto en las cuatro demoras principales. Invalidaron la demora 27 s en 30 y 300 s y la de 4 s en 30 s. No se sustituyen por otros precios.

## Tokio

PUT en pagos SDK a 00:55 UTC. [Tabla completa](FX50.csv), [operaciones](EVENTOS50.csv.gz), [detalle anual](ANUAL50.csv). Cada fecha aporta el promedio de cuatro demoras de 1, 2, 3 y 6 segundos, con vencimiento relativo. Se toma la última cotización ya conocida con antigüedad máxima 5 s. Empate o ausencia pierde. Retorno por unidad al 90% de pago. Medio se refiere al punto medio de Dukascopy, medio05 le exige superar 0,5 pip adicional. Puntas compara bid inicial contra ask final como estrés. Ninguna de estas convenciones se verificó en una plataforma de binarias.

| Par y plazo | Fechas | Medio | Medio05 | Puntas |
|---|---:|---:|---:|---:|
| GBPJPY 5 s | 143 | +15,9% | −5,0% | −71,8% |
| GBPJPY 30 s | 143 | +28,88% | +17,59% | −26,26% |
| GBPJPY 300 s | 143 | +15,3% | +10,6% | −3,0% |
| EURGBP 300 s | 143 | +4,6% | −36,2% | −53,5% |
| EURJPY 30 s, posterior | 143 | +29,55% | +16,59% | −0,35% |
| USDJPY 30 s, posterior | 143 | +18,58% | +0,65% | −6,99% |

En 377 controles sin pago GBPJPY a 30 s dio +2,56% al medio y −13,69% con medio pip adverso. Con medio pip en pagos, intervalo +4,97 a +29,64%, pero la peor demora por fecha dio −13,64%. Demorando entre 7 y 15 segundos baja a +4,67% y entre 16 y 30 a −4,78%. Requiere verificar precios reales y si existe vencimiento de 30 s. Se ensayaron inicialmente 12 señales en dos pares, además de controles y comparaciones conocidas. Se agregaron luego cuatro combinaciones cortas en EURJPY y USDJPY. No contar segundos ni pares como observaciones independientes.

### Filtro previo en el fixing de 300 segundos

Spread de hasta un pip a 00:54:59 UTC. [Sensibilidad](MARGEN50.csv) y [segundos](SEGUNDOS50.csv). GBPJPY no tuvo días de pago que cumplieran el filtro. Con puntas:

| Par | Sin filtro | Con filtro | n | Intervalo con filtro | Peor demora diaria |
|---|---:|---:|---:|---:|---:|
| USDJPY | +15,59% | +18,75% | 136 | +5,67 a +31,71% | +6,18% |
| EURJPY | +7,62% | +16,47% | 73 | +0,59 a +32,46% | +1,51% |

USDJPY conserva +12,04% promedio a 16–30 s con filtro, aunque la peor demora en esa banda pierde 20,37%. Sólo excluye siete fechas. En EURJPY filtrado el promedio a 16–30 s es −3,53% y 2025 fue negativo incluso con las demoras principales. No generalizar el filtro ni sumar riesgo correlacionado.

## Londres

Revertir a 08:01 local un movimiento de los primeros 59 segundos mayor a dos pips y dos spreads no cubrió el pago al medio en ninguno de los tres vencimientos. A 300 s dio −3,1% en GBPJPY (230 fechas) y −4,4% en EURGBP (85). Con puntas, −21,3% y −32,9%. La tabla incluye continuación y el mismo test a 09:01. No aplicar.

## CL

[Desglose](CL50.csv) y [fechas](CL_DIAS50.csv). Mismas operaciones de 49, precio CL con costos adversos MCL. USD por operación en los días 1–4 desde 2023. OVX de la rueda anterior por encima de 30 dio +20,89 (49 casos), +2,13 sin las cinco mejores y −3,93 antes de 2023. OVX menor o igual a 30 dio +2,15 en 14 casos recientes. Con inventarios planos o en descenso en cuatro semanas dio +26,46 en 32, pero −1,65 sin cinco mejores. El aumento de stock dio +6,68 en 31. La curva EIA cubre sólo 23 fechas recientes y el empalme previo 34. Ninguno de estos cortes identifica una causa estable. Los controles son días 5–25 en cada estrato. Las series históricas revisables no certifican disponibilidad punto en el tiempo.

## Reproducción

Definir TICKS45 y EDGELAB_DATOS de 49. Para cada archivo ticks_AAAAMM.parquet requerido por dias() ejecutar python recortar50.py archivo destino, con destinos existentes gbpjpy, eurjpy y eurgbp bajo CLIP50. Ejecutar python fx50.py y luego python robustez50.py. Para python cl50.py instalar xlrd, definir OVX50 con el CSV CBOE de la tanda 13 y EIA50 con [WCESTUS1.xls](https://www.eia.gov/dnav/pet/hist_xls/WCESTUS1w.xls), [RCLC1.xls](https://www.eia.gov/dnav/pet/hist_xls/RCLC1d.xls) y [RCLC2.xls](https://www.eia.gov/dnav/pet/hist_xls/RCLC2d.xls). Stock con diez días de rezago. Curva F1 menos F2 hasta 5 de abril de 2024, rezago de un día y antigüedad adicional máxima de cinco días. El salto ajustado del último empalme es aproximado y se limita a 35 días adicionales. Ejecutar python demo50.py y python -m pytest -q test_50.py.

[Agenda de demo](DEMO50.csv) para observación, sin órdenes. Registrar todos los avisos, también los que no se ofrecen, se rechazan o no cumplen spread. Distinguir regular y OTC. Completar precios, pago y tiempos efectivos antes de evaluar la transferencia de la hipótesis.
