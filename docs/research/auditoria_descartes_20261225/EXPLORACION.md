# Auditoría de descartes intradía (2026-12-25)

Estado: EXPLORACION (sólo DESC)

**Pregunta:** ¿alguna idea intradía ya descartada lo fue por un error? **Respuesta: ninguna de las remedidas.** Hay defectos reales de código, pero corregirlos no da vuelta ningún veredicto. No se leyó REP, HOLDOUT ni nada desde el 2026-10-01.

## Cómo se midió
- Futuros M1 DESC (NQ, ES, YM 2006–2026; RTY desde 2017), 4 índices juntos salvo aviso. Vela con hora de inicio; se entra en la apertura siguiente a la señal.
- Resultados en **ATR por operación** (no en R), costo de micros de `edgelab/costos.py`. `t` agrupado por día.
- Placebo: 25 sesiones al azar de la misma época, con igual minuto, lado, stop, objetivo y salida.
- El costo pesa cerca de 0,05 ATR hasta 2019 y 0,01–0,02 desde 2020; por eso van separados.
- **Para reabrir** se pide un defecto concreto y que lo corregido gane neto, supere al placebo y se sostenga en años pares e impares.

## Ideas nombradas
| Idea (descarte original) | Ops/mes | Bruto | Neto (t) | Hasta 2019 | 2020+ (t) | t 2020+ pares / impares | Corr. ORB_NQ | Veredicto |
|---|---|---|---|---|---|---|---|---|
| Última media hora, R1 (neto −0,018 a −0,062 R) | 66,8 | +0,003 | −0,034 (−11,4) | −0,042 | −0,018 (−3,9) | −2,5 / −3,0 | 0,03 | BIEN DESCARTADA |
| VWAP banda 3, reversión, 4 formas (CFD, el costo se la comía) | 16,4 | +0,007 a +0,013 hasta 2019; −0,004 a −0,006 después | −0,030 a −0,034 (−7,9 a −10,8) | −0,035 a −0,042 | −0,019 a −0,021 (−3,7 a −4,8) | −2,7 a −4,0 / −2,6 a −2,9 | −0,06 a −0,10 | BIEN DESCARTADA |
| C2VZ, 09:31–15:55, stop 0,5 (−0,036 R) | 11,9 | +0,007 | −0,023 (−1,5) | −0,027 | −0,018 (−0,8) | −1,0 / −0,1 | 0,10 | BIEN DESCARTADA |
| Mini builder (elegir 6 de 350 por t) | — | — | ver abajo | — | — | — | — | BIEN DESCARTADA (el procedimiento) |
| ORB30 con retroceso a EMA20, stop opuesto | 50,8 | +0,007 | −0,030 (−5,8) | −0,046 | −0,001 (−0,1) | −0,8 / 0,7 | 0,17 | BIEN DESCARTADA |
| ORB5, stop del rango | 68,1 | +0,017 | −0,020 (−3,9) | −0,030 | −0,002 (−0,2) | −0,8 / 0,5 | 0,23 | BIEN DESCARTADA |
| Ruptura de 24 h, compra 10–12, plana al cierre | 17,2 | +0,017 | −0,020 (−1,7) | −0,037 | +0,009 (0,5) | 0,7 / 0,0 | 0,23 | BIEN DESCARTADA como intradía |
| La misma, regla original de 24 barras (cruza la noche) | — | +0,14 a +0,22 R | ES 0,00; YM +0,07 (1,3); NQ +0,10 R (1,8) | ES −0,05; YM +0,06; NQ +0,11 R | ES +0,08; YM +0,09; NQ +0,09 R (t ≤ 1,0) | n/m | n/m | NO SE PUEDE SABER (muestra corta; NQ ya estaba minado) |

n/m = no medido.
- **Piezas del mini builder**, código original y DESC: 10 gatillos × 2 salidas, los 20 con neto ≤ 0 en 4 índices. Lo mejor de un solo mercado es Franklin compra NQ 2020+, +0,121 R (t 2,3): el máximo de 40 celdas de esa época, con +0,006 R hasta 2019.

## Barrido de los demás NO_REPETIR con descarte flojo
| Factor | Por qué parecía flojo | Neto todo (t) | Neto 2020+ (t) | Veredicto |
|---|---|---|---|---|
| BAJA-FRICCION BF1 | mezclaba épocas | −0,023 (−2,2) | +0,016 (0,9); NQ+ES +0,035 (1,6) | BIEN DESCARTADA; ver «Pista» |
| EXTERNAS28 Dual Thrust k 0,35 / 0,5 | no se leyó por potencia | −0,035 / −0,047 | −0,006 / −0,024 | BIEN DESCARTADA |
| Salto de apertura, 3 tamaños × 3 formas | precio y costo de CFD | −0,005 a −0,048 | −0,002 a −0,024 | BIEN DESCARTADA |
| Ruptura del extremo de ayer, 3 formas | ídem | −0,040 a −0,043 | −0,009 a +0,004 (0,3) | BIEN DESCARTADA |
| Pre-rango 08:12 | ídem | −0,039 (−21) | −0,015 (−4,9) | BIEN DESCARTADA |
| Option Alpha, sólo ORB60 (con y sin sesgo) | costo contra stop | −0,032 | +0,006 (0,4) | BIEN DESCARTADA; el resto no se remidió |
| Ruptura de la tarde (sin filtro GEX) | muestra | −0,036 (−5,4) | −0,015 (−1,3) | BIEN DESCARTADA |
| Banda implícita, seguir / en contra | NQ positivo | −0,001 / −0,057 | +0,007 (0,3); NQ +0,044 (1,6) | BIEN DESCARTADA |
| ORB30 objetivo 1:1 | costo | −0,033 (−6,4) | +0,002 (0,2) | BIEN DESCARTADA |
| Contra la ruptura de la primera hora (Madonna, versión simple) | código viejo | −0,041 (−6,1) | −0,031 (−2,7) | BIEN DESCARTADA |
| Oro, 6 reglas | época de costo caro | −0,007 a −0,039 | mejor +0,003 (0,2) | BIEN DESCARTADA |
| Día de la Fed 09:30–13:55 | pocos eventos | +0,003 (0,1) | +0,009 (0,2) | NO SE PUEDE SABER (290 ops) |
| Compra 01:30–03:30 | costo | −0,020 (−3,9) | −0,009 (−1,0) | BIEN DESCARTADA |

Son reglas públicas reconstruidas con futuros, no copias exactas; stop y salida pueden diferir del original.

## Los diez mecanismos recientes
- Sin mirada al futuro ni error de hora, costo o stop. Rehechos con otro motor: 49.256 operaciones de 49.256 idénticas.
- Defectos: víspera sin ajustar por empalme; VIX para los 4 índices; ATR que pierde 1.020 de 3.023 sesiones (quedan 340 perdidas al corregir); ventanas que cruzan huecos entre tramos.
- Corregidos: **40 variantes, 0 con neto positivo en toda la muestra**; en 2020+ la mejor llega a +0,015 (t 0,9). El negativo se mantiene.

## Defectos reales (ninguno cambia un veredicto)
1. `edgelab/research/m1_intradia.py:107`: la EMA de 2 min usa un cierre 1 minuto futuro. Corregida, ORB30+EMA20 pasa de −0,199 a −0,201 R (stop opuesto) y de −0,395 a −0,338 R (mitad).
2. `tools/nyo_ruptura_20261203.py:45` y `:53`: continuo sin ajustar empalmes (K68). Corregido, el bruto de NQ pasa de +0,216 a +0,219 R; ES +0,138 a +0,143; YM +0,175 a +0,173.
3. `tools/kaggle_mini_builder/motor_intradia.py:146`: la víspera se toma sin exigir sesiones contiguas; `:84` lee DESC **y REP** por defecto. No se midió el efecto de la primera.
4. ATR del SDK (`S.atr`): 34 % de las sesiones DESC sin valor. Achica muestras; no sesga el signo en lo visto.

## Pista, no reapertura
Seguir el movimiento en **NQ y ES desde 2020** aparece en varias reglas: banda de ruido de 14 / 60 sesiones, NQ+ES +0,043 (t 2,3) / +0,048 (t 2,6) y exceso sobre placebo t 3,1 / 3,2; también BF1, ORB5 y ORB15–60. Pero hasta 2019 pierden (−0,03), YM y RTY no acompañan, se eligió mirando, la correlación con ORB_NQ es 0,2–0,4 y la banda de ruido ya era PISTA_VIVA: es el mismo efecto que ORB_NQ, no un descarte equivocado.

## Cuenta de lo mirado y límites
- **150 variantes**: 106 reglas propias (35 nombradas, 25 barrido, 6 oro, 40 mecanismos) y 44 con el código original. Más los cortes por mercado y época (380 filas). De las 106, en 4 índices desde 2020, **ninguna llega a t 2**.
- Segunda verificación: ORB5 NQ rehecho con un bucle simple sobre velas crudas, 2.552 operaciones iguales; última media hora NQ R1 −0,046 R contra −0,043 publicado (2.429 y 2.433 ops); VWAP, ORB30 y salto con el código original dan el mismo signo.
- No verificado dos veces: placebo, banda de ruido y barrido. El placebo falta en el retroceso a EMA20. La banda de ruido cruza huecos entre tramos.
- No revisados: mecanismos con licencia, los ya refutados en REP u HOLDOUT, NR7 y salto de RTY de `motor_prop_retiros`, y los NO_REPETIR sin signo de descarte flojo.

Rehacer (con `PYTHONPATH=. .venv/bin/python -u`): `a_nombradas.py`, `b_barrido.py`, `c_mecanismos.py` (pide el pickle de `mec.py`), `d_codigo_original.py`. Dejan CSV en esta carpeta.
