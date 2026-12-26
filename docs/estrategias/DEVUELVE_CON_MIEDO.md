# DEVUELVE_CON_MIEDO — Al revés del último rato de ayer, sólo con el VIX alto

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias DEVUELVE_CON_MIEDO --write`; se edita `config/estrategias.json`)

La misma regla que DEVUELVE, prendida sólo si el VIX cerró arriba de 22: con miedo el empujón del cierre se devuelve; sin miedo, no.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `DEVUELVE`:** Al revés del movimiento del cierre de ayer, si pasó de `umbral` ATR. Parámetros: umbral = 0.14.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Filtro `MIEDO`:** sólo opera si esto se cumple. El VIX del último cierre conocido antes de abrir la sesión está por encima de `desde` y no pasa de `hasta`. Pensada para usarse como `filtro` de otra señal. Parámetros: desde = 22.0, hasta = 1000000000.0.
- **Entrada:** a mercado a las 09:31 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 379 | 4.0 | +0.168 | 0.028 | +0.140 | — | 2.2 | +0.082 / +0.290 | +0.193 | +0.020 | +0.134 | +0.131 | 0.003 |

## Fallas y cuidados

- Reemplaza a DEVUELVE, no se suma: son las mismas operaciones filtradas.
- Incluye las de REVERSION_DE_DIA con miedo.
- Las compras hacen casi toda la ganancia; las ventas solas no llegan a t 1.
- Opera en rachas: hay años con una o dos señales.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `DEVUELVE_CON_MIEDO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad DEVUELVE_CON_MIEDO archivo.csv`.
