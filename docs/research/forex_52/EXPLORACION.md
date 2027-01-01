# Tanda 52 · buscar otras fechas para binarias

Estado: EXPLORACION. [Diseño inicial y seguimientos](IDEAS.md). Sólo DESC ya explorado. Sin abrir REP ni HOLDOUT. Simulaciones sobre datos Dukascopy, sin confirmación de contrato o liquidación de una plataforma. No agregar a la canasta.

## Relevo

El 1 de enero de 2027 se verificaron 177 puntas de rama en GitHub. La última de Antigravity seguía siendo [d770408a](https://github.com/Nicodelcampo/EdgeLab/commit/d770408a), ya integrada en la tanda 49. El inventario propio de Kaggle paginado mostró 71 referencias y las mismas fechas de actualización que en 51. Se respetó el descarte de [brecha triangular por nivel](https://github.com/Nicodelcampo/EdgeLab/blob/d770408a/docs/research/e0_lag_triangular_ticks_desc_20261231/EXPLORACION.md). Aquí se evalúa presión por cambios de precio.

## Ocho señales principales

[Eventos](EVENTOS52.csv), [controles y cortes](RESULTADOS52.csv). Retorno por unidad con pago supuesto 90% y medio pip adverso al precio medio. Empate o falta después de una señal pierden. Londres compara las dos patas antes de decidir y toma el primer tick posterior a las demoras de 1 a 4 segundos. El vencimiento se calcula desde la hora de entrada solicitada. Cuatro escenarios promediados por fecha. Cierres usan aperturas M1, con señal completa un minuto antes del horario y entrada uno después. Las horas siguen [JPX](https://www.jpx.co.jp/english/corporate/news/news-releases/1030/20230920-01.html) y [ASX](https://www.asx.com.au/markets/market-resources/trading-hours-calendar/cash-market-trading-hours).

| Señal | Fechas | Plazo corto | Plazo largo |
|---|---:|---:|---:|
| GBPJPY 08:00 Londres confirmado por EURGBP | 179 | 30 s −21,45% | 180 s −3,41% |
| GBPJPY 09:00 Londres confirmado por EURGBP | 137 | 30 s −24,07% | 180 s −8,12% |
| Reversión AUDJPY en cierre de Sídney | 823 | 5 min −15,27% | 15 min −7,65% |
| Reversión AUDJPY en cierre de Tokio | 710 | 5 min −12,76% | 15 min −3,13% |

[Unión en 25 meses](UNION52.csv) y [mes a mes](MESES52.csv). Usar USDJPY filtrado de la tanda 51 en días de pago, una sola candidata el resto. Las ocho restaron unidades. Tokio a 15 min habría subido la mediana de 6 a 14 días operados. Sus 194 días adicionales perdieron 7,8 unidades (−4,02% por evento) y empeoraron 15 de 25 meses. El promedio combinado positivo de 5,65% se debe a la base. No confundir con una mejora.

## Pista posterior · el horario anterior

[Comparación de relojes](RELOJ52.csv). La bolsa japonesa cambió el cierre de 15:00 a 15:30 JST el 05/11/2024. En el período posterior, el resultado más interesante sigue en la hora antigua. No hay evidencia de que el efecto siga a la subasta. Este hallazgo fue elegido después de observar varias comparaciones, sin corrección estadística por búsqueda. Los intervalos se estiman con 10.000 remuestreos de meses y son descriptivos.

Regla exploratoria: si AUDJPY, EURJPY y GBPJPY se mueven en la misma dirección entre aperturas de 14:45 y 14:59 JST, y AUDJPY se desplaza al menos dos pips y alcanza el percentil 75 de su movimiento absoluto de los 60 días DESC anteriores (mínimo 30), simular la reversión en AUDJPY a las 15:01 JST (06:01 UTC) por 15 minutos. PUT tras subida, CALL tras caída. Los huecos de DESC cambian el umbral respecto a un historial continuo.

[Transferencia](TRANSFERENCIA52.csv) y [fechas](FECHAS52.csv). Antes del cambio, −2,47% en 263 fechas. Después, 43 aciertos de 65 (66,15%), +25,69% al 90%, +19,08% al 80%, +19,85% cruzando puntas, +16,92% demorando un minuto y +20,33% al quitar cinco aciertos. Al mismo tiempo GBPJPY dio +16,92% y EURJPY −0,62%. En el cierre nuevo, con la misma exigencia de intensidad, AUDJPY dio +8,57% en 56 fechas. En 2025 la hora antigua rindió +35,71% en 35 eventos pero en 2026 quedó en equilibrio en 19. [Bloques previos](RACHAS52.csv) de 65 eventos: su máximo anterior fue +11,08%. Las ventanas se superponen y no constituyen réplicas.

[Aporte incremental](APORTE52.csv). En los 13 meses cubiertos desde el cambio, ya había 69 fechas USDJPY y 22 coincidían. Las 43 adicionales habrían aportado 10,2 unidades, 8,3 con una barra de demora o cruzando puntas. Cinco meses perdieron con las nuevas fechas. Mediana conjunta 8 días, P10 de 7 frente al diagnóstico de 12 y 8. Muestra pequeña, 2026 parcial y filtros posteriores. Priorizar comprobar con ticks recientes de AUDJPY y disponibilidad de 15 minutos a esa hora antes de pensar en otra validación.

## Reproducción

Definir CLIP50 con los recortes de la tanda 50, AUD51 con el M1 de AUDJPY y M152 con EURJPY, GBPJPY y AUDUSD en archivos SIMBOLO_m1_jforex.parquet de [Kaggle](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-dukascopy-m1-20261222). Desde esta carpeta ejecutar en orden python medir52.py, python contraste52.py, python seguir52.py, python aporte52.py y python -m pytest -q test_52.py. Las columnas hora de RELOJ están en minutos desde medianoche japonesa. Los meses de DESC no representan un calendario continuo.
