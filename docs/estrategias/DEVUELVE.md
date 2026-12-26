# DEVUELVE — Al revés del movimiento del último rato de ayer

Estado: SANA · evidencia: pista de DESC (GENERADO por `python -m edgelab estrategias DEVUELVE --write`; se edita `config/estrategias.json`)

Lo que el índice corrió antes del cierre se devuelve al día siguiente, de 09:31 a 15:55.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `DEVUELVE`:** Al revés del movimiento del cierre de ayer, si pasó de `umbral` ATR. Parámetros: umbral = 0.14.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 09:31 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1546 | 10.8 | +0.092 | 0.037 | +0.055 | +0.079 | 2.0 | +0.046 / +0.066 | +0.086 | +0.015 | +0.053 | +0.043 | 0.003 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `DEVUELVE.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad DEVUELVE archivo.csv`.
