# YEN_PAGO — Comprar yenes después del pago de los importadores

Estado: SANA · evidencia: HOLDOUT casi nada (REP y HOLDOUT ya gastados) (GENERADO por `python -m edgelab estrategias YEN_PAGO --write`; se edita `config/estrategias.json`)

Los importadores japoneses compran dólares en el fix de Tokio; después el yen se recupera.

## La regla

- **Mercados:** 6J, con el costo de 6J.
- **Señal `PAGO_JAPON`:** Día de pago de los importadores japoneses: el `dia` del mes (o el hábil anterior) y el último hábil, en fecha de Tokio, que es la de la sesión. `bancos`: hábil según los feriados bancarios de Japón; sin eso, de lunes a viernes y el calendario de EE. UU. Parámetros: dia = 25, bancos = True.
- **Unidad (U):** media de las 20 sesiones previas del rango verdadero de la sesión completa (18:00 a 16:59, contando el cierre anterior). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 09:55 de Asia/Tokyo.
- **Salida:** a mercado a las 02:00 NY.
- **Stop:** 0.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 224 | 1.7 | +0.218 | 0.057 | +0.161 | +0.184 | 3.7 | +0.170 / +0.154 | +0.126 | +0.082 | +0.135 | +0.132 | 0.003 |

## Fallas y cuidados

- La R es el stop: medio rango medio de 20 sesiones. +0,184 R son +0,092 rangos.
- Desde 2020 rinde menos (+0,072 rangos netos): necesita varias patas al lado.
- REP leído el 2026-12-26: +0,131 R, p 0,12. Suma, pero no concluye; no se ajusta mirando REP. HOLDOUT sin leer.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `YEN_PAGO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad YEN_PAGO archivo.csv`.
