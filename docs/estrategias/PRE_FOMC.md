# PRE_FOMC — Comprar la víspera de la decisión de la Fed

Estado: SANA · evidencia: pista de DESC (GENERADO por `python -m edgelab estrategias PRE_FOMC --write`; se edita `config/estrategias.json`)

Los índices suben en las horas previas al comunicado. Sale 13:55, antes de las 14:00.

## La regla

- **Mercados:** ES, NQ, YM, con el costo de MES, MNQ, MYM.
- **Señal `PRE_FOMC`:** (sin descripción) Parámetros: ninguno.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55. Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:30 NY.
- **Salida:** a mercado a las 13:55 NY.
- **Stop:** 1.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 213 | 1.5 | +0.085 | 0.033 | +0.052 | — | 1.2 | +0.112 / -0.004 | +0.052 | -0.044 | +0.051 | +0.041 | 0.132 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: pierde en años pares o impares.
- Punto flojo: vive de sus 10 mejores días.
- Punto flojo: no le gana a otras fechas.
- Con el calendario corregido perdió fuerza: pocas fechas por año.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `PRE_FOMC.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad PRE_FOMC archivo.csv`.
