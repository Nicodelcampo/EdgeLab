# RUPTURA_PREVIA — Ruptura del rango de los minutos previos a la apertura del Nasdaq

Estado: SANA · evidencia: a favor en HOLDOUT, sin concluir en REP (ya gastados); floja desde 2025 (GENERADO por `python -m edgelab estrategias RUPTURA_PREVIA --write`; se edita `config/estrategias.json`)

El rango de 09:00 a 09:15 se rompe con la apertura; sólo cuando acompañan dos de tres contextos y con stop corto.

## La regla

- **Mercados:** NQ, con el costo de MNQ.
- **Señal `CONTEXTO_RUPTURA`:** Al menos `minimo` de tres contextos, conocidos a la `hora` (minuto de Nueva York; 570 = 09:30): ayer fue de ida y vuelta (tocó su media de 15 minutos más que la mediana), el VIX no saltó (cambio bajo el percentil 60) y la noche fue para el lado de la ruptura (más de `noche` ATR). El tercero depende del lado: devuelve `lados` (compra, venta). Parámetros: minimo = 2, noche = 0.1, memoria = 250, hora = 570.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** disparador `ruptura_rango` desde las 09:30 NY: Primer cierre de `vela` minutos fuera del rango de los primeros `rangos` minutos de la ventana: uno por rango y sólo si llega antes de `hasta` minutos. Pide salir con `salida_vwap` cierres seguidos del otro lado del VWAP de la ventana (0 = nunca). `antes`: el rango arranca esos minutos antes de la ventana y una ruptura ya hecha al abrirla se opera con su primera vela. `veces`: rupturas nuevas que se toman por rango (hay que volver adentro o cruzar al otro lado). Parámetros: rangos = 15, vela = 15, hasta = 330, salida_vwap = 2, antes = 30, veces = 1. Entra en la apertura del minuto siguiente, hasta 2 por sesión y de a una.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** 0.15 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 430 | 9.3 | +0.373 | 0.048 | +0.325 | +0.386 | 2.9 | +0.395 / +0.236 | +0.325 | +0.130 | +0.210 | +0.313 | 0.003 |

## Fallas y cuidados

- Antes de 2020 pierde neta: el costo se comía la ventaja. El número es de 2020 en adelante y esa fecha se eligió mirando.
- Gana pocas veces y con stop corto: el deslizamiento en la apertura no está medido.
- Desde 2025 rinde menos de la mitad y casi toda la ganancia son tres días: va a papel antes que a una cuenta.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `RUPTURA_PREVIA.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad RUPTURA_PREVIA archivo.csv`.
