# ENERGIA_AL_REVES — Petróleo y gas al revés de ayer, con volatilidad alta

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias ENERGIA_AL_REVES --write`; se edita `config/estrategias.json`)

Si ayer el petróleo o el gas se movió fuerte y su propia volatilidad está alta, hoy devuelve una parte de 09:31 a 15:55. Con volatilidad baja no pasa.

## La regla

- **Mercados:** CL, NG, con el costo de CL, NG.
- **Señal `AYER_AL_REVES`:** Al revés de lo que hizo ayer de 09:31 a 15:55, si pasó de `umbral` desvíos de sus últimas `memoria` sesiones. Parámetros: umbral = 0.75, memoria = 60.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Filtro `VOLATILIDAD_PROPIA`:** sólo opera si esto se cumple. El rango medio de 20 sesiones, contra el precio, está en su percentil `desde` o más de `memoria` sesiones. Pensada para usarse como `filtro` en cualquier mercado. Parámetros: desde = 0.7, hasta = 1.01, memoria = 250.
- **Entrada:** a mercado a las 09:31 NY.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 360 | 4.5 | +0.063 | 0.018 | +0.045 | — | 1.7 | +0.045 / +0.044 | +0.034 | +0.004 | +0.042 | +0.035 | 0.005 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Salió de un mapa de 7.680 celdas: lo esperable es cerca de +0,01, no lo medido.
- No se confirmó en gasolina; Brent se mueve igual que el petróleo y no cuenta como prueba.
- Un solo día (9/3/2026) hace el 20 % de la ganancia.
- Hasta 2013 no ganaba.
- El stop no tiene un valor claramente mejor; sin stop, el peor día perdió 2 rangos medios.
- El micro del gas no tiene costo medido: el gas está calculado con el contrato grande.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `ENERGIA_AL_REVES.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad ENERGIA_AL_REVES archivo.csv`.
