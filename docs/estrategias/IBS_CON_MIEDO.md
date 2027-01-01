# IBS_CON_MIEDO — Cierre en el piso con el VIX saltando

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias IBS_CON_MIEDO --write`; se edita `config/estrategias.json`)

IBS del contado menor a 0,3 y VIX 1,1 veces su media: compra 18:05 y sale cuando un cierre queda arriba.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `IBS_CON_MIEDO`:** IBS del contado bajo y VIX al menos `veces` su media de 10 al cierre del mismo día: el VIX cierra 16:15, se opera desde las 18:05. Parámetros: tope = 0.3, veces = 1.1.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:05 NY de la sesión siguiente.
- **Salida:** a mercado a las 15:55 NY, el primer día con IBS mayor que 0.5 a esa hora (rango desde las 09:30, hasta el cierre del minuto anterior), o al cumplir 5 sesiones desde la señal. No abre otra mientras está adentro.
- **Stop:** no lleva.
- **No se opera** si dentro de las 5 sesiones que puede durar cae un cambio de contrato o un hueco de datos, aunque hubiera salido antes.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 409 | 2.9 | +0.234 | 0.034 | +0.200 | +0.230 | 2.7 | +0.154 / +0.247 | +0.133 | +0.070 | +0.200 | +0.189 | 0.007 |

## Fallas y cuidados

- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.
- Lo publicado incluye EMD.
- En SPY, DIA y QQQ 1993-2005 no gana (-0,04). Salir con IBS 0,7 en vez de 0,5 da más en DESC; no se cambió porque se eligió mirando.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `IBS_CON_MIEDO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad IBS_CON_MIEDO archivo.csv`.
