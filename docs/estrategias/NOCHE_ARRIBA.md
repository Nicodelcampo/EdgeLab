# NOCHE_ARRIBA — Noche arriba y día abajo: comprar

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias NOCHE_ARRIBA --write`; se edita `config/estrategias.json`)

La noche subió y el día la deshizo: compra 18:05 y sale cuando un cierre queda arriba.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `NOCHE_ARRIBA`:** La noche subió más de `noche` ATR y el día cayó más de `dia`; se conoce a las 15:55. Parámetros: noche = 0.3, dia = 0.3.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:05 NY de la sesión siguiente.
- **Salida:** a mercado a las 15:55 NY, el primer día con IBS mayor que 0.7 a esa hora (rango desde las 09:30, hasta el cierre del minuto anterior), o al cumplir 5 sesiones desde la señal. No abre otra mientras está adentro.
- **Stop:** no lleva.
- **No se opera** si dentro de las 5 sesiones que puede durar cae un cambio de contrato o un hueco de datos, aunque hubiera salido antes.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 338 | 2.4 | +0.349 | 0.034 | +0.315 | +0.275 | 4.0 | +0.268 / +0.372 | +0.368 | +0.162 | +0.315 | +0.303 | 0.003 |

## Fallas y cuidados

- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.
- Lo publicado incluye EMD.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `NOCHE_ARRIBA.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad NOCHE_ARRIBA archivo.csv`.
