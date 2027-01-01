# Sanidad de datos de EdgeLab

Estado: VIGENTE

Para quien busque «CAILE», «Kaggle» o «sanitización». No encontré una fuente independiente registrada con el nombre CAILE. La referencia identificable es el [control de Claude del 30/12](https://github.com/Nicodelcampo/EdgeLab/commit/7c474a0a) y el ajuste del reloj del día anterior. El origen y la versión del archivo importan. Este control de NT8 no valida por sí solo ticks spot, otros datasets ni cotizaciones del broker.

## Antes de medir

1. Usar `python -m edgelab datos` para el inventario y el informe guardado. El último control original en [salud_datos.json](../config/salud_datos.json) conserva conteos anteriores a K84 en 6J y NKD. La [revisión de 16 futuros](research/petroleo_45/SALUD45.csv) trae 2.865 y 2.864 sesiones, frente a 3.215 y 3.199 originales. Las tres series diarias del informe original no se volvieron a verificar en esta tanda.
2. Preparar una copia de trabajo con meses DESC mediante [preparar.py](research/petroleo_45/preparar.py). M1_DIR apunta al origen y EDGELAB_DATOS a una carpeta nueva. El lector del SDK filtra los bloques después de cargar el archivo. Por eso se recorta antes. Usar `python -m edgelab datos --revisar --mercado CL` o, para el control completo de futuros y series, `python -m edgelab datos --revisar`. En esta rama se imprime el diagnóstico local sin pisar la referencia. Un archivo ausente no equivale a pasar su control.
3. Para futuros usar `edgelab.sdk.senales.cargar(simbolo, ("DESC",))` y comprobar las marcas de empalme. No basta con leer el parquet directamente. Los precios negativos del crudo son posibles. Los ceros exactos se excluyen según el [lector NT8](../edgelab/research/m1_intradia.py). Se conserva la primera fila de cada instante duplicado.
4. K76 corrige 672 minutos en la semana del 18 al 23/10/2020 si la exportación tiene la firma del error. K84 descarta fines de semana por fecha operativa de NY. Usar la convención de apertura del SDK y no desplazar de nuevo una fuente ya corregida.
5. K68 marca los cambios de contrato. En 6J y NKD el lector [cose el salto de la 01:00](incidents/EMPALME_6J_NKD_SIN_PAUSA_2026-12-26.md) dentro de la sesión. Excluir las sesiones marcadas en estas pruebas. El [detector](../edgelab/sdk/salud_datos.py) contrasta las semanas de cambio con el resto y omite los minutos de noticias conocidos. Las semanas sin marca y las sesiones cortas siguen requiriendo atención. El calendario de noticias no cubre todo el inventario de petróleo.
6. Guardar versión, período, descartes, convención temporal y excepciones antes de comparar. En ticks conservar el último dato conocido al instante, comprobar antigüedad y puntas cruzadas, y separar empates y ausencias. Nunca reemplazar datos de plataforma por una simulación de Dukascopy al informar resultados de ejecución.

[Ver resultados y diferencias con la tanda 44](research/petroleo_45/EXPLORACION.md). El control de otra rama no se hereda automáticamente. Los archivos generados de Codex, Claude y Gemini provienen de config/instrucciones_agentes.md.
