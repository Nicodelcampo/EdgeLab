# IBS_SESION — Comprar los índices a las 18:05 si el cierre quedó en el piso, y salir antes del plano

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias IBS_SESION --write`; se edita `config/estrategias.json`)

La misma idea que IBS_US2 en una sola sesión, apta para cuentas que exigen terminar planas.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `IBS10`:** (sin descripción) Parámetros: tope = 0.1, cierre = apertura_1555.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55. Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:05 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** 1.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 814 | 5.7 | +0.071 | 0.026 | +0.045 | — | 1.4 | +0.045 / +0.046 | +0.002 | -0.007 | +0.048 | +0.037 | 0.057 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.
- Punto flojo: no le gana a otras fechas.
- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `IBS_SESION.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad IBS_SESION archivo.csv`.
