# Tanda 47 · Tokio y petróleo

Estado: EXPLORACION. [Plan en dos etapas](IDEAS.md). Sólo DESC ya usado en 45 y 46. Los cortes temporales se eligieron conociendo los años negativos. Los intervalos son descriptivos al 95% con 10.000 remuestreos mensuales, sin corrección por búsqueda. No se incorpora una estrategia ni se abren reservas.

## Tokio · separar efecto de calendario y retorno absoluto

USDJPY PUT 00:55 UTC, 300 segundos relativos desde la entrada, pago supuesto de 90%. Igual peso por fecha y por demora de 1, 2, 3 y 6 s. Empates o ausencia de punta válida en 5 s pierden ese escenario. Puntas significa comparar bid inicial con ask final de Dukascopy como estrés. La plataforma de binarias puede tener otras cotizaciones, otros vencimientos o no ofrecer ese pago.

| Años DESC | Pagos | Medio | Puntas | Sin pago del mismo mes, puntas | Diferencia |
|---|---:|---:|---:|---:|---:|
| 2016–19 | 160 | +24,39% | +16,97% | −5,95% | +22,92 pp |
| 2020–22 | 114 | +4,17% | −7,08% | −34,46% | +27,37 pp |
| Desde 2023 | 143 | +23,90% | +15,59% | −14,07% | +29,67 pp |

[Desglose](FX47.csv) y [control mensual posterior](ATRIBUCION47.csv). De la caída de 24,05 puntos desde 2016–19 hasta 2020–22, 20,22 ya aparecen al medio y 3,83 son penalización adicional por puntas. La fricción terminó de volver negativo el resultado. El contraste con no pagos no desapareció. Usando sólo fechas completas en el tramo malo, el diferencial sigue en +24,29 puntos y el retorno en pagos queda en −7,18%. La referencia contemporánea promedia controles del mismo mes por fecha de pago, puede reutilizar fechas y usa información posterior. No es una señal ni demuestra el origen económico.

### Filtros conocidos antes de entrar

En 2020–22, exigir subida del medio desde 00:50 hasta 00:54:59 dio −5,00% en 46 días, spread máximo de 0,5 pip al final dio −11,86% en 90 y ambos juntos −21,76% en 34. La combinación pasa a +28,53% en 34 días desde 2023. Faltó cambio previo en 42 de 417 días de pago, 23 de ellos en 2020–22. Sólo se excluyen del filtro que lo requiere. [Datos diarios](FX_DIAS47.csv).

[Prueba posterior](REGIMEN47.csv) y [secuencia diaria](REGIMEN_DIAS47.csv). Exigir retorno PUT al medio no negativo en los últimos 60 controles DESC liquidados deja 138 de 394 pagos con historial. Media +12,90% contra +9,23% sin filtro, pero conserva 7 fechas en 2020–22 con −52,50% y elimina 100 fechas recientes que rindieron +15,90%. Invertir a CALL en controles con historial negativo dio −14,50% en 655 fechas. No usar estos filtros. Los 60 controles disponibles pueden atravesar huecos de partición. El pago del 90% es hipotético. Priorizar observación prospectiva en demo con la plantilla de 41.

## CL · primera ruptura del rango de apertura

[Contraste](CL47.csv) y [operaciones](CL_DIAS47.csv). Reloj NY. Primer cierre fuera del rango de 09:30 a 09:59 hasta 11:59, apertura siguiente y salida al cierre del minuto 120. La dirección previa compara apertura 03:30 y cierre del minuto 09:29. Un micro equivalente sobre CL, costo adverso MCL de USD 7,351, sin stops. Igual exposición absoluta y duración, sin garantizar igual pérdida máxima intradía. Se excluyen empalmes SDK. La dirección al azar es su esperanza teórica.

Días 1–4 desde 2023, 63 sesiones, 62 rupturas y 61 comparables con dirección previa. La ruptura dio +4,34 USD brutos y −3,01 netos por operación comparable (intervalo −23,30 a +16,34). Seguir la dirección anterior en ese mismo momento dio −0,02, invertir la ruptura −11,70 y elegir al azar −7,35 netos. Las 62 rupturas rindieron −2,77 netos. En los días 5–25 el resultado comparable fue −13,50. La ventaja relativa del inicio de mes no cubre el costo. En todo el histórico, +1,49 en 312 pares cae a −3,44 sin las cinco mejores fechas.

[Horizontes posteriores](CURVA47.csv) y [fechas](CURVA_DIAS47.csv). En 56 pares recientes con las cuatro salidas disponibles, 30, 60, 120 y 240 minutos dieron respectivamente −10,23, −2,76, −3,32 y −3,58 USD netos. Esta selección exige datos futuros y sirve sólo para diagnóstico. No repetir ajustes de duración sobre esta ruptura. La prueba no descarta otros tipos de entrada.

## Reproducción

Preparar EDGELAB_DATOS y TICKS45 según la tanda 45. Conservar TOKIO_DIAS46.csv. Ejecutar en esta carpeta python medir47.py, python seguimiento47.py, python atribucion47.py y python -m pytest -q test_47.py. En ATRIBUCION47 la serie acierto contiene retornos por puntas, no tasas de acierto.
