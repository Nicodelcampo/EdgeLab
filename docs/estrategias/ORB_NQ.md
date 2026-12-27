# ORB_NQ — Ruptura del rango de apertura del Nasdaq con contexto

Estado: SANA · evidencia: a favor en HOLDOUT, al borde en REP (ya gastados) (GENERADO por `python -m edgelab estrategias ORB_NQ --write`; se edita `config/estrategias.json`)

Romper el rango de 15 o 60 minutos sólo cuando acompañan dos de tres contextos.

## La regla

- **Mercados:** NQ, con el costo de NQ.
- **Señal `CONTEXTO_RUPTURA`:** Al menos `minimo` de tres contextos, conocidos a la `hora` (minuto de Nueva York; 570 = 09:30): ayer fue de ida y vuelta (tocó su media de 15 minutos más que la mediana), el VIX no saltó (cambio bajo el percentil 60) y la noche fue para el lado de la ruptura (más de `noche` ATR). El tercero depende del lado: devuelve `lados` (compra, venta). Parámetros: minimo = 2, noche = 0.1, memoria = 250, hora = 570.
- **Unidad (U):** media de las 20 sesiones previas del máximo menos el mínimo de la sesión completa (18:00 a 16:59). Se reinicia después de un hueco de más de 5 días.
- **Entrada:** disparador `ruptura_rango` desde las 09:30 NY: Primer cierre de `vela` minutos fuera del rango de los primeros `rangos` minutos de la ventana: uno por rango y sólo si llega antes de `hasta` minutos. Pide salir con `salida_vwap` cierres seguidos del otro lado del VWAP de la ventana (0 = nunca). `antes`: el rango arranca esos minutos antes de la ventana y una ruptura ya hecha al abrirla se opera con su primera vela. `veces`: rupturas nuevas que se toman por rango (hay que volver adentro o cruzar al otro lado). Parámetros: rangos = (15, 60), vela = 5, hasta = 330, salida_vwap = 2, antes = 0, veces = 1. Entra en la apertura del minuto siguiente, hasta 2 por sesión y de a una.
- **Salida:** a mercado a las 15:55 NY.
- **Stop:** 0.4 U desde la entrada; con hueco sale en la apertura.
- **No se opera** la sesión con cambio de contrato, la siguiente, ni la que viene después de un hueco de datos.

## Lo que da en DESC (R por operación; 1 R = la distancia al stop)

| Ops | Ops por mes | Bruto | Costo | Neto | Publicado | t | Años pares / impares | Desde 2019 | Sin 10 mejores días | Un minuto tarde | Costo adverso | p contra otras fechas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 748 | 12.5 | +0.151 | 0.019 | +0.132 | +0.127 | 4.5 | +0.144 / +0.118 | +0.111 | +0.090 | +0.161 | +0.126 | 0.003 |

## Fallas y cuidados

- El REP publicado se midió con un minuto corrido (rango desde 09:31): `docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md`. Acá va con el reloj real.
- Costo de contrato entero: con micros gana algo menos.
- Desde 2025, fuera de DESC, casi no gana: va a papel antes que a una cuenta.

## Para pasarla a NT8

- La vela de estos datos se nombra por su **inicio** y la de NT8 por su **final**: el cierre de la vela 09:44 de acá es la vela 09:45 de NT8.
- Horario de Nueva York, sesión de 18:00 a 17:00, contrato sin ajustar: en NT8 usar `MergeNonBackAdjusted` y no operar los días de cambio.
- Operaciones de referencia: `ORB_NQ.csv.gz`. Exportar las de NT8 con las mismas columnas y correr `python -m edgelab paridad ORB_NQ archivo.csv`.
