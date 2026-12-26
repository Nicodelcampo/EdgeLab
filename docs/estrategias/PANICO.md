# PANICO — Comprar cuando coinciden la caída y el miedo caro

Estado: SANA · evidencia: no concluye en REP y HOLDOUT juntos (ya gastados); pierde ahí desde 2020 (GENERADO por `python -m edgelab estrategias PANICO --write`; se edita `config/estrategias.json`)

Tres o más razones de caída y dos o más de miedo al cierre: compra 18:05 y sale 15:55.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `PANICO`:** Al cierre de ayer coinciden `caidas` motivos de caída o más y `miedos` motivos de miedo o más. Parámetros: caidas = 3, miedos = 2.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:05 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 441 | 4.6 | +0.231 | 0.031 | +0.201 | +0.210 | 2.8 | +0.215 / +0.184 | +0.228 | +0.071 | +0.204 | +0.190 | 0.003 |

## Fallas y cuidados

- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.
- 2022 y 2023 pierde.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `PANICO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad PANICO archivo.csv`.
