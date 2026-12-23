# Caja de las 19–20 (UTC-3) en EURUSD: mantiene el lado sólo a la vista

Estado: EXPLORACION (sólo DESC; nada confirmado). Idea de Nico, a partir de 14 capturas del 29/11 al 21/12 de 2026 (fechas selladas: sirvieron de idea, no se midieron).

**Pregunta:** cuando el precio se instala de un lado de la caja (no el primer toque: distancia, tiempo o volumen sostenidos), ¿sigue para ese lado?

**Respuesta:** no. Lo que sigue después de aceptar un lado es cero en bruto y pierde con costos, y la caja no se distingue de una puesta en cualquier otra hora.

## Datos y reloj
- Dukascopy M1 bid/ask con volumen, 2016–2026, 1.532 noches DESC en EURUSD y otros nueve pares. Spread real de cada minuto + 0,6 pip de comisión + 0,2 de deslizamiento en el freno.
- Las 19–20 UTC-3 son las 17–18 de Nueva York en invierno (cambio de día del forex) y las 18–19 en verano. Se midieron los dos relojes: 17–18 NY fijo y 22–23 UTC fijo. Los futuros 6E están cerrados a esa hora, por eso se usó spot.

## Qué se probó
| Tanda | Qué | Resultado |
|---|---|---|
| 1 | 28 formas de aceptar (distancia en cajas y en ATR, minutos seguidos, % del tiempo, volumen afuera) × 4 plazos × 25 cajas × 10 pares | 17–18 NY a 12 h: t medio −0,1; las otras horas igual. Mejor caso (50 % del tiempo afuera a las 2 h): +0,013 ATR a 3 h, t 1,5 |
| 2 | 10 aceptaciones × 9 entradas (directa, retesteo al borde / al medio / al lado opuesto, retesteo confirmado, Londres, consolidación) × 4 frenos × 4 objetivos × 3 salidas × 0/1/2 reentradas, 14 cajas | 17–18 NY: bruto +0,004, neto −0,011 ATR; 4 % de las reglas positivas en las dos mitades. Las 50 mejores del taller dan −0,007 en el examen |
| 3 | 28 contextos (estación, altura de caja, tendencia previa, día, lado, acuerdo del dólar) | Nada pasa el máximo esperable por azar (3,3) en EURUSD y además en los otros pares |
| 4 | Acuerdo del dólar entre 7 pares, contado sólo con lo ya sabido | t entre −1,4 y 1,8; la canasta de dólar, bruto ≈ 0 |
| 5 | Cajas de 30, 120 y 180 min; los otros nueve pares; cajas de 4 y 8 NY | Neto medio negativo en las 29 combinaciones |

En total unas 180.000 variantes.

## Por qué el gráfico engaña
- La caja de rollover es muy baja: 0,076 ATR, contra 0,21–0,25 de las cajas de Londres y Nueva York. Lo que se mueve después (0,26 ATR) equivale a 3,2 cajas, así que a la vista parece una salida limpia.
- A las 12 horas el precio termina del lado aceptado el 53 % de las noches. En las cajas de las otras horas es entre 52 % y 63 %.
- Sólo un 11 % de las noches termina adentro: casi siempre hay un lado «ganador» para señalar después.

## Error propio encontrado
El acuerdo del dólar salió primero con t 5,4. Contaba pares que aceptaron **después** que el euro. Contado con lo ya sabido queda en cero; la versión con futuro vuelve a dar 4,9–6,1. Regla: en una confirmación entre mercados, comparar la hora de cada señal, no la noche.

## Límites
- Sin 2008–2015 en spot. Volumen de Dukascopy, no del mercado completo.
- Al 50 % del tiempo a las 5 h (apertura de Londres) el EURUSD vuelve (−0,044 ATR a 12 h, t −2,3), pero los otros nueve pares no lo muestran (+0,010).

Archivos: `datos.py`, `e1.py` a `e5.py`.
