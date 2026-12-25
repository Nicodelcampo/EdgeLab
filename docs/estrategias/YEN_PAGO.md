# YEN_PAGO — Comprar yenes después del pago de los importadores

Estado: FALTA DATO · evidencia: pista de DESC (GENERADO por `python -m edgelab estrategias YEN_PAGO --write`; se edita `config/estrategias.json`)

Los importadores japoneses compran dólares en el fix de Tokio; después el yen se recupera.

## La regla

- **Mercados:** 6J, con el costo de 6J.
- **Señal `PAGO_JAPON`:** Día de pago de los importadores japoneses: el `dia` del mes (o el hábil anterior) y el último hábil, en fecha de Tokio, que es la de la sesión. Parámetros: dia = 25.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 09:55 de Asia/Tokyo.
- **Salida:** a mercado a las 02:00 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Fallas y cuidados

- FALLA: falta 6J_M1_nonadj_utc.parquet
- El número publicado sale de USDJPY al contado, no del futuro 6J.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `YEN_PAGO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad YEN_PAGO archivo.csv`.
