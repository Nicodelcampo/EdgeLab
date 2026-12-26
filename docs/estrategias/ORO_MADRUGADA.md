# ORO_MADRUGADA — Oro: seguir lo que hizo Shanghái

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias ORO_MADRUGADA --write`; se edita `config/estrategias.json`)

A favor del movimiento de la sesión asiática, desde las 15:05 de Shanghái hasta las 16:30 NY.

## La regla

- **Mercados:** GC, con el costo de MGC.
- **Señal `SIGUE_ASIA`:** A favor de lo que se movió de las `desde` (NY) al `cierre` en `zona`, si pasó de `umbral` rangos de sesión. Parámetros: umbral = 0.3, desde = 19:00, cierre = 15:00, zona = Asia/Shanghai.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 15:05 de Asia/Shanghai.
- **Salida:** a mercado a las 16:30 NY.
- **Stop:** 0.75 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 390 | 4.6 | +0.111 | 0.046 | +0.065 | +0.065 | 1.6 | +0.079 / +0.052 | +0.135 | -0.000 | +0.064 | +0.052 | 0.003 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `ORO_MADRUGADA.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad ORO_MADRUGADA archivo.csv`.
