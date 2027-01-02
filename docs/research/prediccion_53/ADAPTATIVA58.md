# ALL con elección de ejecución antes de la entrada
Estado: EXPLORACION. Tanda 58, 2027-01-02. No promover.

## Decisión
El resultado depende de INIT. La intensidad del funding no mejora la media del control global. Mantener la variante archivada hasta conseguir costos históricos sincronizados y precios de oráculo por pago. Evitar ajustar umbrales sobre estos mismos datos.

|Regla|Taker / pasiva / omitir|Ejecuciones esperadas|Bruto bp|Neto bp|Neto con 4 bp extra|
|---|---|---:|---:|---:|---:|
|Adaptativa|37 / 83 / 187|40,26|3,803|0,580|0,055|
|Media global|52 / 96 / 159|55,77|4,980|0,680|-0,046|
|Taker siempre|307 / 0 / 0|307|26,079|-6,857|-10,857|
|Pasiva siempre|0 / 307 / 0|12,06|1,025|0,013|-0,144|
|Abstención|0 / 0 / 307|0|0|0|0|

Medias por oportunidad incluyendo ceros, en puntos básicos sobre nominal inicial de una pata. Son escenarios de costo y ejecución, sin órdenes. No equivalen al rendimiento sobre capital. Hay 307 oportunidades en diez meses DESC con actividad, tras 45 observaciones iniciales. La regla produciría unas cuatro ejecuciones por mes observado. No proyectar a un año continuo.

## Método
Los flujos de ALL demorada están congelados en la tanda 54. Cada fecha usa únicamente operaciones con siete días completos y cierre estrictamente anterior. Tras al menos 40 cierres, se estima el bruto en dos grupos del diferencial absoluto medio de tres bloques con retraso de ocho horas. Se separan en 6 bp y se agregan 20 observaciones equivalentes a la media global. El grupo alto tiene sólo 20 decisiones. La comparación global elimina la separación. Se conservan solapamientos, filtro de cobertura futura y recorte mensual del conjunto original. No es validación independiente.

Al pronóstico se resta una salida taker estimada al costo de entrada. Se elige el mayor valor entre cero, el remanente menos entrada taker y la probabilidad pasiva por el remanente menos su costo condicional dentro del producto. Una sola ventana de diez segundos. HL pasiva y BN taker con recotización 500 ms. Salida siempre taker, escalada por nocional final sólo al calcular resultados. En la captura 0 se estima 71/797 y 7,90 bp. En la 1 se evalúa 31/789 y 9,29 bp. Un costo faltante de ejecución en cada captura se sustituye por el mayor observado en ella. La tasa de cruce se usa como probabilidad, sin controlar dependencia entre ejecución y retorno.

Las capturas de 2027 son posteriores a los retornos y representan escenarios externos, no precios que se conocieran al entrar. Usar una única foto por moneda para taker puede favorecer la selección. Con 16 bp uniformes por extremo al decidir, manteniendo el mismo costo de evaluación, el neto cae a -0,354. Usar tasas de la segunda captura por moneda y lado en vez de agrupar da +0,708 frente a +0,944 del control global. Sólo hay dos ventanas breves de una sesión.

## Dependencia de extremos
Adaptativa +0,334 bp en 2025 y +0,914 en 2026. Sin su mejor operación queda -0,742 y sin tres -1,556. El control global sin su mejor operación queda -0,659. Aplicar extremos adversos intravela al funding HL en evaluación lleva la adaptativa a -1,324. Las sensibilidades son posteriores y no cambian el selector.

INIT del 11 de febrero de 2026 aporta +405,13 bp por sí sola. Para sus 168 pagos HL, sustituir sólo el cierre de bloque de ocho horas por el [índice horario de Binance](https://data.binance.vision/data/futures/um/monthly/indexPriceKlines/INITUSDT/1h/INITUSDT-1h-2026-02.zip) cambia el aporte de funding HL de +2201,67 a +2256,53 bp. El aporte BN es -1782,20. El neto del evento subiría a +459,99 y la media a +0,759 manteniendo todas las decisiones. Es un índice de otra bolsa y no verifica el oráculo real. La concentración persiste.

Desde raíz con PYTHONPATH=. ejecutar senal58.py con el zip privado de la tanda 53, adaptar58.py con los CSV incluidos e init58.py con el zip privado y el índice horario. resumen58.csv conserva escenarios y meses. decisiones58.csv registra predicciones, acciones y contribuciones.
