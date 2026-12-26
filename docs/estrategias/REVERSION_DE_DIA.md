# REVERSION_DE_DIA — Al revés del día de ayer si fue exagerado

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias REVERSION_DE_DIA --write`; se edita `config/estrategias.json`)

Reversión del movimiento de la víspera, de 09:31 a 15:55.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `REVERSION_DE_DIA`:** Sobreventa ayer (IBS < 0,10, o 2 motivos de caída y 1 de miedo) y además cayó más de `umbral` ATR en el cierre. Parámetros: umbral = 0.14.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 09:31 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 487 | 3.4 | +0.153 | 0.034 | +0.119 | +0.197 | 2.2 | +0.059 / +0.186 | +0.167 | +0.027 | +0.112 | +0.108 | 0.003 |

## Fallas y cuidados

- Punto flojo: no reproduce lo publicado.
- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `REVERSION_DE_DIA.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad REVERSION_DE_DIA archivo.csv`.
