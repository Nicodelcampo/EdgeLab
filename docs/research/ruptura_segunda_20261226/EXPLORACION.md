# Más operaciones con la ruptura del Nasdaq: segunda entrada, tarde y acuerdo de ES y RTY

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta:** no. Ninguna de las tres agrega operaciones que paguen, y ninguna mejora el Sharpe diario conjunto. La ruptura queda como está: una entrada por día, a la mañana, con contexto y sin mirar a ES ni a RTY.

NQ, costo de MNQ, resultado en ATR de sesión por operación. Desde 2020 son 718 días. Se promedia la familia entera (56 variantes: 7 rangos × 2 velas × 4 stops), sin elegir. «Conjunto» es la ruptura de siempre más el agregado, con el mismo tamaño.

| Regla | Ops por mes | Neto antes de 2020 | Bruto desde 2020 | Neto desde 2020 (t) | Placebo neto (p) | Sharpe conjunto (solo: 1,73) |
|---|---:|---:|---:|---:|---:|---:|
| **Ruptura de siempre** | 10,7 | −0,015 | +0,053 | **+0,046 (2,9)** | | 1,73 |
| (a) Segunda entrada, mismo lado, hasta 14:00 | +1,3 | −0,049 | +0,016 | +0,008 (0,5) | −0,006 (0,08) | 1,68 |
| (a) Igual, hasta 15:00 | +1,6 | −0,045 | +0,016 | +0,009 (0,5) | −0,005 (0,05) | 1,68 |
| (a) Segunda entrada, lado contrario | +1,8 | −0,033 | +0,011 | +0,004 (0,2) | −0,001 (0,38) | 1,70 |
| (b) Tarde, con contexto, mañana sin operar | +1,0 | −0,027 | +0,014 | +0,006 (0,2) | −0,010 (0,30) | 1,68 |
| (b) Tarde, con contexto, todos los días (8) | +7,4 | −0,047 | +0,018 | +0,011 (0,8) | −0,004 (0,15) | 1,60 |
| (b) Tarde, sin contexto (8) | +15,1 | −0,047 | +0,002 | −0,006 (−0,6) | −0,009 (0,33) | 1,05 |
| (c) Rupturas sin contexto, todas | +10,8 | −0,050 | +0,012 | +0,005 (0,3) | | 1,42 |
| (c) Rupturas sin contexto, con acuerdo de ES y RTY | +4,2 | +0,036 (desde 2017) | +0,020 | +0,013 (0,6) | | 1,72 |

**(c) El acuerdo como filtro tampoco sirve.** Dentro de las rupturas con contexto, desde 2020:

| | Ops por mes | Neto (t) | Sharpe de esa regla sola |
|---|---:|---:|---:|
| ES y RTY rotos del mismo lado | 4,1 | +0,042 (2,0) | 1,20 |
| Sin ese acuerdo | 6,6 | +0,049 (2,7) | 1,61 |
| Esperar hasta que rompan los tres | 8,0 | +0,048 (2,8) | 1,65 |

La diferencia con y sin acuerdo es −0,007 (t −0,3) con contexto y +0,013 (t 0,6) sin contexto. Acá el control es el grupo sin acuerdo.

## Cómo se midió
- **Contexto:** `contexto_ruptura` (2 de 3). Rangos que arrancan entre 09:00 y 09:30, entrada hasta 14:00, salida 15:55, stops de 0,15 a 0,6 ATR.
- **Segunda entrada:** después del stop, un cierre que vuelve a cruzar el rango (el cierre anterior estaba adentro). El lado contrario se midió sin exigirle contexto.
- **Tarde:** rango 12:00-13:30, primer cierre afuera hasta 15:00. «Mañana sin operar» se decide a esa hora; si la mañana entra después, conviven las dos.
- **Placebo:** 40 sorteos. En (a), la misma cantidad de entradas en días con stop, mismo lado y mismas demoras, sin mirar el nivel. En (b), días habilitados y horas al azar, del lado que permite el contexto. El sorteo es común a las variantes.

## En contra y límites
- **Se miraron 576 series** (12 reglas; diez con 56 variantes y dos con 8) además de la base. Con tantas, el p 0,05 de la segunda entrada no dice nada, y con 40 sorteos es grueso.
- **Poca potencia en lo que opera poco:** la segunda entrada tiene un error de ±0,017; no se descarta una ventaja chica, pero con 1 a 2 operaciones por mes no cambiaría nada.
- Ninguna de las reglas agregadas queda positiva sin sus 10 mejores días. La ruptura de siempre sí (+0,019).
- RTY empieza en 2017: «antes de 2020» en las filas de acuerdo son unos 130 a 160 días.
- **Error corregido en el camino:** la primera pasada daba +0,04 y Sharpe conjunto 2,03 en rupturas sin contexto. Descartaba los días en que más tarde aparecía una ruptura buena, o sea, miraba el futuro. Decidiendo a la hora de la señal quedó en +0,005.

## Ya medido
La reentrada ya estaba medida en `F-ORB-CONTEXTO-GESTION-NO-MEJORA` (NO_REPETIR, 2026-12-24) y daba lo mismo: no mejora. Esto lo repite sobre la familia entera, con placebo; lo vi después de correr. No apareció una medición de la tarde ni del acuerdo sobre la ruptura con contexto. Cerca: `indices_tarde_opex_20261217` (tarde con mediodía comprimido), `F-NYO-RUPTURA-INFORMA-NO-PAGA`, `F-ORB5-BRUTO-ESTABLE` y `salidas.py` (cambiar la salida no mejora).

## Sigue
Nada por este camino. Para operar más seguido hacen falta otras reglas u otros mercados, no más entradas de la misma ruptura.

Factor propuesto: `F-RUPTURA-NQ-MAS-ENTRADAS`, NO_REPETIR: segunda entrada, ruptura de la tarde y acuerdo de ES y RTY no suman a la ruptura con contexto (neto +0,004 a +0,013, t < 1; Sharpe conjunto 1,05 a 1,72 contra 1,73).

Reproducir: `PYTHONPATH=. python docs/research/ruptura_segunda_20261226/medir.py` (40 segundos; salida en `salida.txt`).
