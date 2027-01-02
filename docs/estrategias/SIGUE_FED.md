# SIGUE_FED — La noche siguiente a la Fed, a favor

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias SIGUE_FED --write`; se edita `config/estrategias.json`)

Metales y monedas siguen de noche lo que hicieron tras el comunicado.

## La regla

- **Mercados:** GC, SI, HG, 6E, 6B, con el costo de MGC, SI, HG, 6E, 6B.
- **Señal `SIGUE_FED`:** La noche siguiente a la decisión de la Fed, a favor del movimiento de `a` a `b` de ese día. Parámetros: a = 13:55, b = 15:55.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55. Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:30 NY.
- **Salida:** a mercado a las 08:20 NY.
- **Stop:** 1.0 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 376 | 2.6 | +0.196 | 0.057 | +0.138 | +0.141 | 1.9 | +0.089 / +0.190 | +0.102 | -0.016 | +0.136 | +0.113 | 0.003 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.
- En las monedas casi no gana.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `SIGUE_FED.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad SIGUE_FED archivo.csv`.
