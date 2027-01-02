# Funding entre Hyperliquid y Binance: cerrado

Estado: NO. Revisión de lo publicado en la rama `gemini/ticks-forex-y-binarias-20261230` y de las tandas 55 a 60 de Codex. Acá no se abrió ningún dato sellado: las lecturas las hizo Antigravity y quedan gastadas.
Frecuencia: 67 operaciones corregidas en la regla S1, contra 118 publicadas.
Lectura en dos preguntas:
- **Pregunta 1, ¿gana neto?** No con una orden real: con el libro de órdenes, 100 USD a mercado dan −8,12 pb por operación.
- **Pregunta 2, ¿de dónde sale lo publicado?** En buena parte de pagos omitidos en la pata de Binance.

## El error (K87)
`altcoins_holdout.py`, líneas 139 y 140, redondea cada pago a 8 horas y se queda con el último. En las monedas que cobran cada 1 o 4 horas tira el resto: 30.137 de 77.742 pagos, en 41 de 60 archivos.

| | Publicado | Con todos los pagos |
|---|---:|---:|
| S1, 12 tramos | +20 pb (118 operaciones) | +4,75 pb (67) |
| S1, 24 tramos | | −7,25 pb |
| Todas, 12 tramos | +21,96 pb | +15,36 pb |
| Todas, 24 tramos | | +3,36 pb |

`CONFIRMA_HOLDOUT=True` no vale. En las 23 monedas grandes la diferencia existe, pero rinde 1 a 4 % por año sobre el capital. Codex probó además esperar en el libro, cancelar y volver a poner, umbral adaptable, funding con dirección y filtro de interés abierto: nada operable. Su mejor tanda son 8 operaciones en 11 meses, −11,9 pb sin PUMP ni ZEC.

## Qué queda para que no se repita
`edgelab.sdk.funding` suma todos los pagos entre dos horas y falla si falta alguno. `tests/test_funding_sin_perder_pagos.py` reproduce el error y frena al script que lo repita, incluido el original cuando se una esa rama.

**No repetir** esta diferencia de funding ni sus variantes. Lo de CRIPTO_COMBO no está afectado: sus archivos diarios suman todos los pagos.
