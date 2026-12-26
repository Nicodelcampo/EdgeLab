# NOCHE_ARRIBA_CON_MIEDO — Noche arriba y día abajo, sólo con el VIX sobre su media

Estado: SANA · evidencia: no concluye: REP y HOLDOUT juntos +0,194 R por día (p 0,12), con +0,601 en REP y −0,003 en HOLDOUT; el filtro de VIX se eligió mirando DESC (GENERADO por `python -m edgelab estrategias NOCHE_ARRIBA_CON_MIEDO --write`; se edita `config/estrategias.json`)

La misma regla que NOCHE_ARRIBA, prendida sólo si el VIX cerró en su media de 10 o arriba: compra 18:05 y sale cuando un cierre queda arriba.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `NOCHE_ARRIBA_CON_MIEDO`:** NOCHE_ARRIBA sólo si el VIX cerró ese mismo día al menos en `veces` su media de 10: el VIX cierra 16:15, se opera desde las 18:05. Parámetros: noche = 0.3, dia = 0.3, veces = 1.0.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:05 NY de la sesión siguiente.
- **Salida:** a mercado a las 15:55 NY, el primer día con IBS mayor que 0.7 a esa hora (rango desde las 09:30, hasta el cierre del minuto anterior), o al cumplir 5 sesiones desde la señal. No abre otra mientras está adentro.
- **Stop:** no lleva.
- **No se opera** si dentro de las 5 sesiones que puede durar cae un cambio de contrato o un hueco de datos, aunque hubiera salido antes.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 223 | 1.6 | +0.428 | 0.035 | +0.393 | +0.387 | 3.7 | +0.313 / +0.493 | +0.523 | +0.174 | +0.394 | +0.381 | 0.003 |

## Fallas y cuidados

- Es de la familia «los índices rebotan»: sumada con IBS, PANICO, DEVUELVE, REVERSION_DE_DIA y NOCHE_ARRIBA es una sola apuesta, no varias.
- Es NOCHE_ARRIBA con menos días: no sumarlas. REP y HOLDOUT ya se gastaron, con y sin filtro.
- En EMD el filtro no mejora.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `NOCHE_ARRIBA_CON_MIEDO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad NOCHE_ARRIBA_CON_MIEDO archivo.csv`.
