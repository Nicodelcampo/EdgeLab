# C2VZ — Comprar la noche cuando el miedo está caro (C2VZ_GLOBEX)

Estado: SANA · evidencia: pista de DESC (GENERADO por `python -m edgelab estrategias C2VZ --write`; se edita `config/estrategias.json`)

Volatilidad implícita cara contra la realizada: se compra 18:05 y se sale 09:25.

## La regla

- **Mercados:** ES, NQ, YM, RTY, con el costo de MES, MNQ, MYM, M2K.
- **Señal `C2_VZ`:** (sin descripción) Parámetros: umbral = -1.0.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo entre 09:30 y 15:55. Se reinicia después de un hueco de más de 5 días.
- **Entrada:** a mercado a las 18:05 NY.
- **Salida:** a mercado a las 09:25 NY.
- **Stop:** 0.5 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1287 | 17.8 | +0.112 | 0.077 | +0.035 | — | 1.1 | +0.047 / +0.025 | +0.064 | -0.014 | +0.035 | +0.009 | 0.037 |

## Fallas y cuidados

- Punto flojo: t menor que 2.
- Punto flojo: vive de sus 10 mejores días.
- El costo se come casi todo lo que gana en bruto.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `C2VZ.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad C2VZ archivo.csv`.
