# METALES_02 — Metales: en contra del golpe de la reapertura (0,2)

Estado: SANA · evidencia: pista de DESC (GENERADO por `python -m edgelab estrategias METALES_02 --write`; se edita `config/estrategias.json`)

Entre 18:06 y 20:00 el precio se aparta del de 18:05: entra en contra y sale 02:00.

## La regla

- **Mercados:** GC, SI, HG, con el costo de MGC, SIL, MHG.
- **Señal `SIEMPRE`:** Activa en todas las sesiones (o en los días de semana indicados, 0=lun..4=vie); útil para ventanas horarias puras como Oro Overnight. Parámetros: lado = 1, dias = None.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** disparador `golpe_contra_apertura` desde las 18:05 NY: El precio se aleja `atr` unidades de la primera apertura de la ventana: se opera de vuelta. Sólo el primer golpe; si una vela pasa los dos lados, no opera. Parámetros: atr = 0.2, hasta = 115, espera_apertura = 5. Entra en la apertura del minuto siguiente, hasta 1 por sesión y de a una.
- **Salida:** a mercado a las 02:00 NY.
- **Stop:** no lleva.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = una U)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1015 | 8.0 | +0.067 | 0.043 | +0.024 | +0.027 | 1.6 | -0.004 / +0.055 | +0.039 | +0.001 | +0.023 | +0.010 | — |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: pierde en años pares o impares.
- El oro solo casi no gana; la plata concentra casi todo en 2026.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `METALES_02.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad METALES_02 archivo.csv`.
