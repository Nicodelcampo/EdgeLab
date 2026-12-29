# Nasdaq al cierre y tensión previa en opciones

Estado: EXPLORACION · Tanda 14 · Sólo DESC, enero de 2012 a septiembre de 2026.

**La mejor pista para complementar la canasta es el cierre del Nasdaq cuando queda libre.** La ventaja reciente se reduce casi a cero antes de 2020. Ninguna de las 405 comparaciones recientes superó el ajuste por pruebas múltiples. Mantener en investigación sin consumir REP ni HOLDOUT.

## Decisión para cuentas prop

Simulé la base histórica de cuatro reglas y la misma base con nuevas operaciones. En 90 ruedas, para Lucid Flex 50K con consistencia de evaluación del 50 % y reteniendo la mitad de la ventaja media, resultó lo siguiente.

| Adición | Cobró al menos una vez | Caja media USD | Cuentas perdidas por trayectoria |
|---|---:|---:|---:|
| Ninguna | 15,13 % | −36,65 | 0,89 |
| Cierre libre de Nasdaq, 1 MNQ | 18,53 % | −11,05 | 0,98 |
| Cierre libre de Nasdaq, 2 MNQ | 21,95 % | +15,09 | 1,21 |
| Trío de mañana y cierre libre, 2 MNQ al cierre | 22,24 % | −6,36 | 1,44 |

Con dos MNQ al cierre y sin el trío, **78,06 % termina con caja negativa y la mediana es −195,20 USD**. Reteniendo el 30 % en vez de la mitad, la caja media baja a −80,48. Si la ventaja bruta del cierre desaparece y se mantiene el 50 % en la base, todavía cobra el 17,36 %, pero la media cae a −49,57. Parte de la aceleración sale de asumir más riesgo. A 42 ruedas, la probabilidad simulada pasa de 1,05 % a 2,44 % con dos MNQ al 50 %.

Bajo el mismo supuesto de 50 % y a 90 ruedas, Lucid con consistencia del 40 % pasa de 11,89 % a 18,14 % con dos MNQ, caja media −5,58. FTMO Futures Growth 50K pasa de 5,06 % a 8,60 %, caja media −351,17. Los escenarios no justifican comprar evaluaciones ni aumentar tamaño.

## Señal de cierre

A las 15:00 NY comparar la apertura de ese minuto con la de las 09:30. Si el último cierre diario del VIX supera 22 o VIX9D supera VIX, seguir el movimiento a las 15:02, salir a las 15:55 o por stop. Omitir si hay MNQ abierto en la base a las 15:02. Un micro para las métricas siguientes. Los dos cierres diarios anteriores tienen que estar disponibles en DESC. El segundo es un requisito de comparabilidad heredado, no un predictor.

| Selección desde 2020 | Operaciones | Neto USD por op. | Adverso | Demora 1 min | Saldo sin 5 mejores fechas |
|---|---:|---:|---:|---:|---:|
| Nasdaq sin descontar solapes | 293 | 24,32 | 23,32 | 22,26 | 4.345,96 |
| Nasdaq libre | 214 | 20,97 | 19,97 | 18,45 | 1.707,91 |
| Sólo ventas libres | 107 | 33,08 | 32,08 | 31,87 | 1.673,09 |
| Trío de mañana | 322 | 12,21 | 10,90 | 11,43 | 667,61 |
| Trío y cierre libre | 536 | 15,71 | 14,52 | 14,23 | 3.814,98 |
| Trío y sólo ventas libres | 429 | 17,41 | 16,18 | 16,52 | 3.878,45 |

El cierre libre aporta 122 fechas nuevas y suma 1.092,47 USD en 66 fechas perdedoras de la base. Correlación diaria cercana a cero y +0,054 en fechas comunes. Solo da 4,65 operaciones por mes y 65,1 proyectadas en 14 meses. El trío junto con el cierre alcanza 11,65 al mes, 163 proyectadas y 23 meses positivos de 46. La versión con sólo ventas suma 9,33 al mes y 131 proyectadas. Son combinaciones posteriores a observar la matriz. Agrupar señales correlacionadas no acredita potencia ni sustituye las guardas de confirmación.

## ¿El VIX explica la mejora?

En 2012–2019 el cierre Nasdaq filtrado produjo apenas +0,23 USD netos por operación y −0,77 con fricción adversa, frente a +24,32 y +23,32 recientes. Desde 2020 el lado contrario dio −25,09 y los días descartados −1,61. Las ventas dieron saldo positivo cada año reciente antes de quitar solapes. En el tramo previo ganaron sólo +0,74 USD por entrada.

Se compararon las 133 ventas recientes con días sin filtro activo, mismo año y sentido, según el movimiento absoluto de 09:30 a 15:00. Las diferencias cambian según el control.

| Método | Ventas comparables | Diferencia neta USD |
|---|---:|---:|
| Fecha más cercana por tamaño, con reemplazo y sin distancia máxima | 133 | −20,47 |
| Parejas únicas a 10 puntos básicos o menos | 57 | +34,46 |
| Media de todas las fechas a 10 puntos básicos o menos | 83 | +29,42 |

El primer control reutiliza una fecha hasta 17 veces. Los otros dejan fuera buena parte de las caídas. En el último control ES, RTY y YM muestran diferencias de −3,34, −0,38 y +0,89. La evidencia específica del VIX queda abierta. Con caída de al menos 1 % y sin filtro de volatilidad, las 61 ventas libres recientes dieron +4,02 por entrada y saldo negativo sin las cinco mejores fechas.

También se probó el CFD de volatilidad M1 de Dukascopy desde octubre de 2022. Comparando los últimos cierres disponibles en los 30 minutos previos a las 09:30 y a las 15:00, 61 cierres libres con movimiento inverso al Nasdaq dieron +15,08 frente a +69,91 en 15 casos del mismo signo. Muestra muy pequeña. No añadir ese requisito.

## Qué se descartó

La reversión del trío con VIX alto se trasladó a cinco micros más. NQ, ES, petróleo, cobre y plata juntos dieron 500 operaciones, +3,05 USD netos y −0,79 adversos, con saldo −7.187,86 sin las cinco mejores fechas. Antes de 2020 el trío original también pierde, −11,36 por operación. Coinciden las 1.018 observaciones comparables de la tanda 13 y sus resultados. La reconstrucción directa desde M1 añade una entrada en oro del 20 de octubre de 2020 de +7,08, ausente de la tabla de oportunidades anterior.

Con la unión de filtros en los ocho micros, continuación de la mañana, ruptura y barrido fallido dieron respectivamente −3,99, −0,70 y −4,04 por entrada. En divisas y bonos las cuatro reglas matinales con esa unión perdieron. El gas natural estándar mostró +51,53 en 114 reversiones, pero cae a −14,88 demorando un minuto. Se excluyó de las carteras.

## Método y límites

- Se registraron 38.552 señales, con solapamientos entre hipótesis. Cinco reglas, cinco estados de filtrado, 14 mercados y agrupaciones según IDEAS_14. Son 405 comparaciones en cada época. Bootstrap mensual unilateral centrado sobre resultado en unidades de riesgo, 10.000 réplicas y ajuste Benjamini-Hochberg por época. El cierre NQ con unión dio p simple 0,0122 y q ajustado 1. Las pruebas posteriores de lado, emparejamiento, carteras y tamaño añaden selección.
- Las operaciones matinales siguen la primera media hora cuando contradice o confirma 03:00–09:30, o se basan en ruptura o barrido del rango 09:30–09:44. Entrada 10:02 y salida 14:21. Se exigen barras consecutivas en la formación desde 09:30 y precios de entrada, demora y salida. Puede haber minutos ausentes durante la posición. Se excluyen ventanas de roll. Stop por contrato de hasta 240 USD con gasto base, sujeto a saltos. Costos de edgelab.costos. Equivalentes micro sobre precios del futuro principal, también antes de su lanzamiento. Contratos estándar para FX, bonos y gas natural.
- La base de evaluar.py conserva ORB_NQ, TERCER_VIERNES, BCE_SIGUE y TESTIMONIO, con prioridad a la primera señal por contrato y escala histórica de referencia. Simulación con el motor del repo, parámetros de planes sin reverificación comercial, USD 500 para cuotas, una cuenta a la vez, reinversión y bloques de cinco ruedas DESC. Dos semillas de 4.000 trayectorias por escenario. Retención sobre la media neta positiva de cada pata base y sobre el bruto positivo por componente añadido, pagando la fricción completa. El mínimo diario suma excursiones desfavorables aunque no coincidan. No reconstruye la secuencia intradía completa de la firma. Caja es cobros menos gastos y excluye el valor de cuentas aún abiertas.
- No se consultaron precios de REP, HOLDOUT ni terminal. Los escenarios reutilizan DESC y dependen de la persistencia de la media. La próxima comprobación útil es repetir en papel la señal de cierre, registrando también días descartados, solapes y ejecución real, sin optimizar el corte del VIX.

## Reproducción

Con M1_DIR y KAGGLE_DIARIO locales, ejecutar transferencia14.py, matriz14.py, aporte14.py, tamano14.py, reloj14.py, impulso14.py y vecindad14.py. El panel se genera con python tablero14.py salida.html. Los archivos CSV incluyen los resultados negativos, los controles y los escenarios de ventaja cero. No se guardan credenciales ni datos crudos de proveedores.
