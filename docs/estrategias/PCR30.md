# PCR30 — Comprar cuando se compran muchos puts (SPY)

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias PCR30 --write`; se edita `config/estrategias.json`)

Relación entre puts y calls de SPY en su 20 % más alto del año.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `OPCIONES`:** Medida diaria de opciones al cierre de la víspera en su percentil `desde` o más de un año: `skew25` y `pcr_30` (SPY), `qqq_prima` (QQQ). `memoria`: el percentil se arma con las sesiones del mercado (`sesiones`) o con la serie diaria completa (`serie`). Parámetros: columna = pcr_30, desde = 0.8, memoria = sesiones.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55. Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:30 NY.
- **Salida:** a mercado a las 16:35 NY.
- **Stop:** 1.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1160 | 14.5 | +0.082 | 0.031 | +0.051 | +0.049 | 1.7 | +0.059 / +0.046 | +0.061 | +0.006 | +0.050 | +0.041 | 0.070 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: no le gana a otras fechas.
- Necesita el dato diario de opciones: en vivo hoy no hay quien lo traiga.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `PCR30.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad PCR30 archivo.csv`.
