# Tanda 51 · frecuencia, potencia y AUDJPY

Estado: EXPLORACION. [Plan previo y ampliaciones](IDEAS.md). Datos DESC ya usados. Sin abrir reservas ni ejecutar órdenes. No se encontró una ampliación de frecuencia que conserve rentabilidad. [Ejecución y condiciones de cinco plataformas](PLATAFORMAS.md).

## Qué se gana y qué se pierde al agregar días

[Frecuencia](FRECUENCIA51.csv) y [serie mensual](MESES51.csv). Pago hipotético 90%, medio de Dukascopy deteriorado 0,5 pip, empates y precios ausentes perdidos. Apuesta total unitaria por día, repartida si coinciden señales. Los meses de DESC no forman una serie continua. La mediana se calcula en los meses con datos, incluidos los que no generan señales. No anualizar.

| Regla | Fechas / meses cubiertos | Días al mes, mediana | P10 | Meses negativos | Retorno por día activo |
|---|---:|---:|---:|---:|---:|
| AUDJPY M1, sólo pagos | 417 / 74 | 6 | 5 | 28 | +17,55% |
| AUDJPY M1, todos los días | 1.480 / 74 | 20 | 18 | 43 | −2,56% |
| USDJPY ticks, pagos y spread ≤1 pip | 136 / 25 | 6 | 4,4 | 7 | +19,45% |
| Reversiones en no pagos | 185 / 25 | 8 | 4,4 | 17 | −16,38% |
| Unión de las dos anteriores | 321 / 25 | 13 | 10 | 10 | −1,20% |

El objetivo de 12 días de mediana y 8 en P10 fue un diagnóstico de esta tanda. El [mínimo general](../../../config/necesidades.json) es 4 operaciones mensuales y 100 en REP o potencia de al menos 50%. No se verificó REP. Las tres reversiones tras 30 s en no pagos perdieron por separado, entre −15,18% y −17,06%. En AUDJPY, reversiones de la apertura y reinicio de Tokio perdieron 17,27% y 25,45%. La divergencia AUDJPY frente a USDJPY fuera de pagos perdió 15,12% en 535 fechas y la inversa 14,41%. [Comparaciones](CONTRASTE51.csv). No insistir con esas reglas.

## AUDJPY y ejecución

[Resultados](RESUMEN51.csv) y [fechas](DIAS51.csv). PUT en días de pago SDK a las 00:55 UTC, contrato de cinco minutos. [Kaggle M1](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-dukascopy-m1-20261222) contiene AUDJPY aunque no figure en el nombre. Inventario propio paginado, 71 datasets y sin alta desde 50. Fuera de la cuenta se recuperaron [ticks históricos Dukascopy de AUDJPY](https://www.kaggle.com/datasets/sheldonrobinson/dukascopy-forex-audjpy) de 608 fechas elegibles entre enero de 2016 y mayo de 2020, 175 de pago y 433 controles. Son datos antiguos del mismo proveedor, no una validación independiente ni cotizaciones de Quotex. El otro [catálogo HistData](https://www.kaggle.com/datasets/sheldonrobinson/histdata-forex-audjpy) no se mezcló. Se interpretaron las horas de los ticks como UTC tras cotejar el primer precio con M1. La diferencia absoluta mediana y el percentil 95 fueron inferiores a 0,001 pip.

[Escenarios de ticks](AUDTICK51.csv). Primer tick estrictamente posterior a una demora de 1, 2, 3 o 4 s, último precio conocido al vencimiento relativo a esa demora, tolerancia 5 s. Se promedia por día. Es una aproximación de fricción, no una réplica de la plataforma. En las mismas 175 fechas M1 dio +15,09% y ticks +6,67% con medio pip adverso (intervalo descriptivo de −7,65% a +21,60%, 10.000 remuestreos de meses). A 1 s +11,83% y a 4 s +3,14%. El promedio usa cuatro ejecuciones alternativas, no se puede presuponer el mismo suavizado en una cuenta.

Al medio sin penalización +18,34% y cruzando puntas −0,11%. Con medio pip, acierto 56,14%, pago de equilibrio 78,12%, +1,06% a pago 80%, peor demora diaria −8,80%. En 2019 y 2020 parcial el acierto no cubrió 90%. El margen observado no alcanza los cuatro puntos porcentuales sobre equilibrio exigidos en el análisis previo, incluso a 90%. El precio de liquidación y el pago reales son fundamentales. En M1 de 15 minutos la expectativa al 80% es −0,72%. No transferir entre plazos.

## Potencia y decisión

[Potencia binomial](POTENCIA51.csv), prueba unilateral exacta al 5%, un único diseño, pago fijo, días independientes y empates perdidos. Si el acierto real fuese 58% y pagaran 90%, 143 fechas darían aproximadamente 33% de potencia, 417 fechas 70% y el primer tamaño con 80% sería 533. Con pago 80% se requieren 2.551. Con 60% y pago 90% serían 286. Celdas vacías indican que no alcanzó en 10.000. La dependencia temporal y la selección previa pueden exigir más evidencia. Los pares y las demoras coincidentes no suman potencia independiente. No se ha demostrado sostenibilidad ni se recomienda dinero real.

## Reproducción

Definir AUD51 con AUDJPY_m1_jforex.parquet del dataset M1 y archivos AUDJPY_AAAAMMDD.csv.zg de fechas DESC listadas por FX_DIAS47 hasta mayo de 2020. Admite el envoltorio zip de Kaggle. Conservar CLIP50 y TICKS45 de 50. Ejecutar python medir51.py, python frecuencia51.py (scipy), python seguimiento51.py, python demo51.py y python -m pytest -q test_51.py. Para una consulta nueva ejecutar deriv51.py con websockets desde un directorio vacío, sin credenciales ni compra de contratos. Las dos consultas guardadas sólo documentan condiciones del 1 de enero. La primera registra códigos y la segunda los mensajes.
