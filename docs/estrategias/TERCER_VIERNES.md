# TERCER_VIERNES — Vender el Nasdaq la mañana del vencimiento

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias TERCER_VIERNES --write`; se edita `config/estrategias.json`)

Las opciones se liquidan a la apertura: vende 09:31 y cierra 11:00.

## La regla

- **Mercados:** NQ, con el costo de MNQ.
- **Señal `TERCER_VIERNES`:** Vencimiento mensual con liquidación a la apertura. El placebo son los otros viernes. Parámetros: lado = 1. Se opera **al revés** del lado de la señal.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 09:31 NY.
- **Salida:** a mercado a las 11:00 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 71 | 0.7 | +0.090 | 0.036 | +0.054 | +0.060 | 1.4 | +0.058 / +0.050 | +0.130 | -0.031 | +0.047 | +0.045 | 0.030 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.
- Una operación por mes.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `TERCER_VIERNES.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad TERCER_VIERNES archivo.csv`.
