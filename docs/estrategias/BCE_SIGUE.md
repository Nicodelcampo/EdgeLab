# BCE_SIGUE — Seguir a la divisa después del BCE

Estado: SANA · evidencia: pista débil de DESC, sin réplica (GENERADO por `python -m edgelab estrategias BCE_SIGUE --write`; se edita `config/estrategias.json`)

Después de la conferencia del Banco Central Europeo, los fondos lentos tardan horas en ajustar sus divisas. Si el euro o la libra ya se movieron 0,25 rangos de 07:40 a 09:30, se sigue ese lado hasta 15:55.

## La regla

- **Mercados:** 6E, 6B, con el costo de 6E, 6B.
- **Señal `BCE_SIGUE`:** Día de conferencia del BCE: seguir lo que la divisa se movió de `desde` a `hasta` (Nueva York), si fue de `umbral` rangos medios o más. Parámetros: umbral = 0.25, desde = 07:40, hasta = 09:30.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 09:31 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** 0.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 105 | 0.7 | +0.304 | 0.054 | +0.250 | — | 2.3 | +0.289 / +0.207 | +0.283 | -0.019 | +0.238 | +0.223 | 0.003 |

## Fallas y cuidados

- Punto flojo: vive de sus 10 mejores días.
- La R es el stop: medio rango medio de 20 sesiones.
- Opera poco: 8 conferencias por año (12 hasta 2014) y sólo las que mueven el precio lo suficiente.
- Es la mejor de 17 reglas miradas en la misma tanda.
- En Inglaterra, Australia y Suiza la misma regla dio el mismo signo en conjunto, sin alcanzar el corte fijado (t 1,27 contra 1,65).
- No se repitió en cuatro divisas nuevas con seis bancos centrales: neto −0,006 rangos en 138 días.
- REP y HOLDOUT sin leer.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `BCE_SIGUE.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad BCE_SIGUE archivo.csv`.
