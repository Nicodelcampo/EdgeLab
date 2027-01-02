# EdgeLab · Auditoría de Antigravity y seguimiento 53–60

Estado: EXPLORACION. Corte del 2 de enero de 2027. Ninguna de estas variantes se incorpora a la canasta. Las mediciones históricas de Codex usan DESC y no vuelven a abrir REP ni HOLDOUT.

## Alcance y decisiones

El punto de partida es la [entrega de Antigravity a0b57119](https://github.com/Nicodelcampo/EdgeLab/tree/a0b57119/docs/research/e0_cripto_hl_binance_altcoins_desc_20270101). Se conserva en su rama la versión examinada. Esta carpeta agrupa el trabajo de Codex desde que retomó esa entrega. Los supuestos están en [IDEAS.md](IDEAS.md) y los costos compartidos en [edgelab/costos.py](../../../edgelab/costos.py) y [su configuración](../../../config/costos/costos_canonicos.json).

|Tanda y ficha|Código|Datos y resultados centrales|Decisión|
|---|---|---|---|
|[53 · auditoría](EXPLORACION.md) · dd9d0924|auditar53.py, datos53.py, btc53.py|pagos.csv, operaciones.csv, muestra.csv|Revisar agrupamiento de pagos. Suspender confirmación de ALL y S1. BTC15 tiene riesgo de liquidación dispar.|
|[54 · flujo y profundidad](AUDITORIA54.md) · b36200a2|flujos54.py, libros54.py|flujos.csv, libros.csv, balance.csv|Doble taker negativo con la muestra de costos.|
|[55 · orden pasiva](MAKER55.md) · 8c3a82bf|cola55.py, lados55.py, maker55.py|cola.csv, lados.csv, escenarios55.csv|Sensibilidad a la cobertura y a TURBO.|
|[56 · reloj](RELOJ56.md) · 60e7deb2|reloj56.py, medir56.py, proxy56.py|cobertura56.csv, costo56.csv, proxy56.csv|El costo de cubrir ya empeoró al cruce.|
|[57 · cancelar y recotizar](CANCELAR57.md) · e1ca7f8f|cancelar57.py, resumen57.py|capturas57/, decimales57.json, eventos57.csv, resumen57.csv|Ahorro pareado de 0,93 bp, con 53 cruces perdidos a 500 ms.|
|[58 · selector de ejecución](ADAPTATIVA58.md) · 3babe41d|senal58.py, adaptar58.py, init58.py|senal58.csv, decisiones58.csv, init58.csv, resumen58.csv|Sin INIT la media es negativa.|
|[59 · relativo y Bybit](RELATIVO59.md) · 91778ac2|bybit59.py, relativo59.py, control59.py, contraste59.py|bybit59.csv.gz, eventos59.csv.gz, control59.csv, contraste59.csv, resumen59.csv|Pista de 40 giros extremos, sensible a tres operaciones.|
|[60 · interés abierto y volumen](CONTEXTO60.md)|fuentes60.py, contexto60.py, placebo60.py|fuentes60.csv, eventos60.csv, resumen60.csv, placebo60.csv|Ocho entradas. Sin las dos mejores, −11,91 bp por operación.|

## Alcance de la reproducción

El [archivo privado de Kaggle](https://www.kaggle.com/datasets/nicolasbuttaro/edgelab-hl-binance-funding-audit-20270101) es necesario para reconstruir los paneles originales. Se usa el directorio hl_binance_alt_cache del ZIP. No publicar credenciales ni redistribuir particiones reservadas. Los estudios guardan sus tablas derivadas. Las mediciones de profundidad son calibraciones puntuales posteriores a los retornos y no prueban ejecución histórica. La tanda 56 conserva el costo por evento, sin el flujo WebSocket original. La 57 incluye las dos capturas públicas sin identificadores de usuarios, comprimidas en JSONL. El lector admite ambas representaciones. Las referencias externas y las reservas de los otros agentes permanecen separadas.

Comandos desde la raíz del repositorio en el entorno Python del proyecto. Usar una copia de trabajo para regenerar las tablas porque los scripts escriben en la carpeta de estudio.

```bash
export PYTHONPATH=.
D=docs/research/prediccion_53
(cd "$D" && sha256sum -c SHA256SUMS)
python -m pytest -q "$D"
python "$D/cancelar57.py" "$D/capturas57/c57b" "$D/capturas57/c57c"
python "$D/resumen57.py"
python "$D/adaptar58.py"
python "$D/contexto60.py"
python "$D/placebo60.py"
```

SHA256SUMS fija el contenido de los archivos de esta serie en el cierre de la tanda 60, salvo el propio inventario. Si se edita un estudio, revisar diferencias antes de actualizarlo.
