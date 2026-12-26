# LECTURA: plan de cuentas en conjunto (25-dic-2026)

Estado: EXPLORACION, sólo días DESC. Escrito antes de medir.

## Pregunta
Con 500, 1.000, 2.000 y 5.000 USD, ¿qué mezcla de Lucid (T+R+Z), HyroTrader (COMBO sola, 12 %), FTMO (T+R+Z, un paso) y capital propio (Núcleo 3P) deja más dólares a 12 y 24 meses, con la mitad de la ventaja?

## Cómo
- **Motores:** los dos `rotacion.py` sin tocar. Ninguno acepta al otro: tienen reglas y calendarios distintos.
- **Unión:** cada cuenta se corre desde cada mes de arranque y se corta en cada mes siguiente (el motor ya permite «la firma cierra el día X»). Eso da lo gastado y cobrado mes a mes, sin escribir reglas de cuenta nuevas. Una suma de cajas decide qué se compra con lo cobrado.
- **Mismo mercado para todas:** bloques de 14 días corridos de las mismas fechas (DESC 2022 a julio 2026): 10 días hábiles para futuros y 14 para cripto. 104 semanas.
- **Ventaja:** la media por día operado de toda la muestra DESC de cada estrategia, por 1, 1/2, 1/4 y 0. **Decide 1/2.**
- **Corregido al calibrar, antes de ver los planes:** la media se fija por día (con los sin operar) y con el peso de los días sorteados; fijarla por día operado daba 21 % de más en Lucid y 20 % de menos en Hyro contra los estudios.
- **Bolsas separadas:** cada cuenta tiene su reserva; lo cobrado va a la caja común. Al agotarse una reserva sólo se repone con cobros.
- **Pase a real en Lucid:** corta todas las cuentas de Lucid y su reserva sin usar vuelve a la caja. La cuenta real vale cero.

## Las 60 combinaciones (15 por capital), cerradas
| N.º | Arranque | Qué se hace con lo cobrado |
|---|---|---|
| 1, 2, 3 | Lucid / Hyro / FTMO sola | guardar |
| 4 | todo capital propio, 15 % de volatilidad | – |
| 5, 6 | Lucid+Hyro / Lucid+Hyro+FTMO | guardar |
| 7 | Lucid | más Lucid, hasta 5 |
| 8, 10, 12, 14 | Lucid / Hyro / Lucid+Hyro / las tres | «crecer»: la firma que falta, 2.ª Lucid, Hyro más grande, 3.ª Lucid, Hyro más grande, 4.ª y 5.ª; lo que sobre de 2.000, a propio |
| 9, 11, 13, 15 | los mismos cuatro | igual, pero la mitad de cada cobro va a propio desde el primero |

| Capital | Lucid sola | Hyro sola | FTMO sola (hasta 3) | Lucid+Hyro | Las tres |
|---:|---|---|---|---|---|
| 500 | 1 cuenta | 10K | 10K | 1 con 300 + 10K con 200 | 1 con 200 + 10K con 150 + 10K con 150 |
| 1.000 | 2 | 25K | 25K | 1 con 500 + 10K con 500 | 1 con 400 + 10K con 300 + 10K con 300 |
| 2.000 | 4 | 50K | 50K | 2 con 1.000 + 25K con 1.000 | 2 con 1.000 + 10K con 500 + 10K con 500 |
| 5.000 | 10 | 100K | 100K | 5 con 2.500 + 50K con 2.500 | 5 con 2.500 + 50K con 1.500 + 50K con 1.000 |

Una cuenta más de Lucid se compra con 500 en caja; Hyro sube de tamaño con 3 veces el precio nuevo en caja, y la vieja se deja: nunca dos con COMBO.

## Elección y recorte
- Se elige con la mitad de los caminos y se informa la otra (al final se informan los 1.000 caminos: la mitad reservada había salido con suerte, hasta 35 % arriba de la otra; la elección no cambia el orden de magnitud). Además se elige con la mitad de los tramos del calendario y se mide en la otra: esa pérdida es el recorte por haber elegido la mejor de 15.
- Golpes sólo al plan elegido y a su rival: precio de lista, 1 de 5 cobros negado, Lucid u Hyro cierran al mes 9, sin 2025-26.
- FTMO se mide, pero no puede ser el paso del día 1: su robot no pasó por demo.

- **Criterio de elección:** ganancia media a 24 meses con 1/2; se informa también quién gana a 12. Pasos de 4 semanas.
- La serie de T+R+Z de FTMO termina en julio de 2025: los 121 días que faltan se completan con la de NQ llevada a su escala (correlación 0,73 a 0,76). Es aproximado.
- Quedan afuera de Lucid la serie de ORB y de Hyro RUPTURA_NY (no se repitió).

## Aviso previo
T+R+Z en Lucid y en FTMO es la misma apuesta. COMBO es otra. Los precios de Lucid son de terceros (su web da error 403).
