# TESTIMONIO — Comprar el día que el jefe de la Fed declara en el Congreso

Estado: SANA · evidencia: pista de DESC; REP y HOLDOUT gastados en la canasta de 15, que no concluye (GENERADO por `python -m edgelab estrategias TESTIMONIO --write`; se edita `config/estrategias.json`)

Prima por el evento.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `CALENDARIO_FLUJO`:** Eventos institucionales de calendario aún no medidos intradía: `vix_expiry`, `fomc_minutes`, `fed_testimony`, `russell_recon`, `rebal_trim`. Parámetros: tipo = fed_testimony, lado = 1.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55. Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:30 NY.
- **Salida:** a mercado a las 16:35 NY.
- **Stop:** 1.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 125 | 1.3 | +0.144 | 0.031 | +0.113 | +0.113 | 1.9 | +0.135 / +0.093 | +0.127 | -0.048 | +0.111 | +0.103 | 0.115 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.
- Punto flojo: no le gana a otras fechas.
- Son 37 días en total.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `TESTIMONIO.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad TESTIMONIO archivo.csv`.
