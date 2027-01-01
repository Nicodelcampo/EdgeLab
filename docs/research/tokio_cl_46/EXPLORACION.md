# Tokio y CL · tanda 46

Estado: EXPLORACION. Sólo DESC. [Plan previo](IDEAS.md). Las dos hipótesis nacen de resultados anteriores en las mismas fechas. Intervalos descriptivos del 95% por 10.000 remuestreos de meses, sin corrección por búsqueda. Ninguna incorporación a la canasta.

## Tokio · la ventana importa

[Resultados anuales](TOKIO46.csv) y [observaciones](TOKIO_DIAS46.csv). USDJPY PUT, vencimiento relativo 300 s, pago supuesto 90% (equilibrio 52,63%). Por fecha promediamos cuatro entradas a 1, 2, 3 y 6 segundos de la señal. Cada empate o demora sin una punta válida de antigüedad máxima 5 s pierde la unidad. Por eso 20 faltantes de 1.668 escenarios penalizan sólo su escenario. Antes se descartaban 13 fechas incompletas o se perdía toda la fecha. Reproducimos el +19,93% de 45 en las 404 completas al medio.

| 417 pagos SDK a 00:55 UTC | Acierto | Retorno por unidad | Intervalo | Peor demora por día |
|---|---:|---:|---:|---:|
| Medio Dukascopy | 62,47% | +18,69% | +10,30 a +26,97% | +2,52% |
| Medio menos 0,5 pip | 56,77% | +7,87% | −1,56 a +17,27% | −10,24% |
| Bid inicial contra ask final | 57,85% | +9,92% | +0,97 a +18,86% | −7,51% |

Puntas es una prueba de sensibilidad entre fuentes. No conocemos la liquidación del operador. Con puntas se pierde en 2020, 2021 y 2022. Los pagos adelantados rinden +5,64% en 125 fechas, los nominales +11,76% en 292. Se clasificó como nominal el último día natural del mes o los días 5, 10, 15, 20 y 25. En 1.063 fechas sin pago a la misma hora el retorno fue −16,35%. La frecuencia en DESC está limitada por los recortes, no equivale a disponibilidad real.

### Control de reloj agregado tras observar faltantes

En pagos faltaron 120 escenarios a 00:50 y 153 a 01:00 frente a 20 a 00:55. [Contraste](PARES46.csv) sólo en las 303 fechas con tres ventanas completas, 295 de ellas con control completo de igual trimestre, año y día semanal. Se promedian los controles de cada fecha y pueden reutilizarse. La completitud se conoce después, por eso este filtro sólo sirve para diagnóstico.

| Puntas | 00:50 | 00:55 | 01:00 |
|---|---:|---:|---:|
| Pago | −16,92% | +14,48% | −1,30% |
| Control | −17,26% | −14,73% | −11,81% |

Restando la media de las ventanas vecinas y luego el mismo contraste del control quedan +23,79 puntos porcentuales (intervalo +10,93 a +36,74). Es una diferencia, no un retorno operable. Compatible con reversión localizada tras el fixing, sin identificar quién negocia. Priorizar observaciones en demo con la [plantilla existente](../patas_y_binarias_20261231/DEMO41.csv), sólo 300 s, mercado regular separado de OTC, incluidos rechazos, pago, latencia y vencimiento reales. No se accedió a una plataforma.

## Crudo · desplazamiento sin dirección previa fiable

[Medias](CL46.csv) y [pares diarios](CL_DIAS46.csv). Primeros cuatro días calendario contra días 5 a 25 del mismo mes y día semanal. Se requiere apertura 03:30 y 09:30 NY, cierre 09:29 y 15:59, dirección previa distinta de cero, rango positivo y alguna operación del conjunto. Último requisito conocido ex post, por eso la comparación de continuidad tampoco es un backtest autónomo. Hay 55 pares recientes en vez de los 61 de la tanda 45. CL con multiplicador y costos adversos MCL, sin cotización del micro. Las 16 reglas reciben igual peso, cero al estar inactivas.

Desde 2023 el desplazamiento absoluto de 09:30 a 16:00 dividido por el rango fue 51,96% contra 42,79% (+9,17 puntos, intervalo +1,63 a +16,49). Antes era 46,96% contra 47,39% en 248 pares. La amplitud reciente aumentó 0,23 USD por barril, con intervalo que incluye cero. Continuó la dirección previa en 47,27% de las fechas recientes. Seguirla dio −16,33 USD brutos y −23,68 netos por fecha, frente a +5,25 netos antes de 2023.

El conjunto reciente dio +21,84 USD brutos y +14,85 netos por fecha contra −14,16 netos en controles. Sin sus cinco mejores fechas cae a −1,35. En el período anterior pasa de +4,52 a −1,43. No escalar. El siguiente contraste debe separar el valor de esperar una ruptura del efecto de exposición a pocos días extremos con controles de igual duración y riesgo, sin usar el rango futuro como señal.

## Reproducción

Preparar EDGELAB_DATOS y TICKS45 como en la [tanda 45](../petroleo_45/EXPLORACION.md). En esta carpeta ejecutar python medir.py, luego python pares.py y python -m pytest -q test_46.py. Conservar CL_OPS45.csv.gz. No descargar ni leer reservas.
