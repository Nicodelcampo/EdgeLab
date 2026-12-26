# IBS_US2 — Comprar Dow y Russell cuando cierran en el piso del día (futuros)

Estado: SANA · evidencia: confirmada (GENERADO por `python -m edgelab estrategias IBS_US2 --write`; se edita `config/estrategias.json`)

El día cerró pegado al mínimo: se compra el cierre y se vende cuando un cierre queda en la mitad de arriba.

## La regla

- **Mercados:** YM, RTY, con el costo de MYM, M2K.
- **Señal `IBS_CIERRE`:** La compra de IBS_US2 el mismo día: con lo que se sabe a las `hora`. Parámetros: tope = 0.1, hora = 16:58, rango = sesion.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 16:59 NY del mismo día de la señal.
- **Salida:** a mercado a las 16:59 NY, el primer día con IBS mayor que 0.5 a esa hora (rango de la sesión completa, hasta el cierre del minuto anterior), o al cumplir 10 sesiones desde la señal. No abre otra mientras está adentro.
- **Stop:** no lleva.
- **No se opera** si dentro de las 10 sesiones que puede durar cae un cambio de contrato o un hueco de datos, aunque hubiera salido antes.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 163 | 1.1 | +0.090 | 0.029 | +0.061 | — | 0.7 | +0.244 / -0.111 | +0.003 | -0.070 | — | +0.053 | 0.429 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: pierde en años pares o impares.
- Punto flojo: vive de sus 10 mejores días.
- Punto flojo: no le gana a otras fechas.
- La regla confirmada decide y compra con el mismo cierre de las 16:59: así no se puede operar. Esta es la versión ejecutable más parecida, decide con lo visto hasta las 16:58.
- El número confirmado (+0,125) es por día activo y no por operación: no se compara con el neto de acá.
- La lectura que la confirmó contaba sólo las que salían antes del fin del bloque o del cambio de contrato, que son las ganadoras: está inflada y falta remedirla (docs/incidents/HISTORIAL_CORTADO_SOLO_DESC_2026-12-26.md).

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `IBS_US2.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad IBS_US2 archivo.csv`.
