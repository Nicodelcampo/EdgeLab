# V, ORB y PÁNICO, dos iteraciones

Estado: EXPLORACION (sólo DESC A5; no confirma nada, REP sin gastar). Pedido de Nico, 2026-12-23.

Medidas en ATR diario por operación, netas de costo. «Taller» y «examen» son dos mitades de meses DESC desde 2018, ya vistas en campañas previas. «Vieja» es 2008–2017, que las reglas de V y ORB no habían visto. Unas 130 variantes. Placebo: las mismas señales en otra sesión.

## V (compra al romper la banda de ruido sobre el VWAP, NQ)
Reescrita en ATR: freno 0,7 ATR en lugar de 100 puntos fijos, que no valen lo mismo en 2018 que en 2026.

| | Ops/mes | Neto | Sharpe 2018+ | Vieja | Taller | Examen |
|---|---|---|---|---|---|---|
| Original | 11,0 | −0,002 | 0,8 | −0,024 | +0,008 | +0,037 |
| Una entrada, sin hora bloqueada, costo de mini | 9,0 | +0,004 | 0,8 | −0,014 | +0,006 | +0,044 |
| **La misma con 2 de 3 contextos** | 4,5 | **+0,032** | **1,7** | −0,003 | +0,049 | +0,094 |

- Contextos: ayer de ida y vuelta, VIX sin salto, noche a favor. La noche en contra la arruina (−0,031).
- La hora bloqueada no ayudaba. Segunda y tercera entrada restan. Banda, freno y objetivo casi no cambian nada.
- **No viaja:** ES, YM y RTY quedan en cero o menos; Europa y materias, no. En corto tampoco.
- **Se está gastando:** Sharpe de 2,3 en 2024, −0,2 en 2025 y 0,1 en 2026.

## ORB (NQ, 2 de 3 contextos)
| | Ops/mes | Neto | Sharpe 2018+ | Vieja | Taller | Examen |
|---|---|---|---|---|---|---|
| 15 y 60 min sin contexto | 39,8 | −0,021 | 0,7 | −0,051 | +0,019 | +0,008 |
| **15 y 60, contexto, sale con dos cierres del otro lado del VWAP, costo de mini, una posición por vez** | 14,2 | **+0,014** | **2,0** | −0,017 | +0,055 | +0,045 |
| La misma, sólo si sus últimas 250 sesiones ganaron | 8,1 | +0,033 | 2,0 | −0,040 | +0,055 | +0,045 |

- La salida por VWAP es la única mejora de salida que se sostiene (1,4 a 1,7 de Sharpe). Positiva los nueve años desde 2018; 2,1 y 2,2 en 2025 y 2026.
- **Antes de 2018 perdía:** el bruto era 0,020 contra 0,058. Es una ventaja de esta época, no permanente. La compuerta de 250 sesiones deja afuera casi toda la época mala y es la protección si se apaga.
- RTY acompaña débil (+0,008); ES, YM, Europa y materias, no.
- V suma poco al ORB: la unión da 2,1 contra 2,0.

## PÁNICO (comprar índices 18:05 tras caída con miedo, salir 15:55)
**Lo nuevo: por encima de 1,1 veces su media de 10 días, cuanto más salta el VIX más paga.** Con caída de al menos 2 razones:

| VIX / media | Neto | t | Días por mes |
|---|---|---|---|
| hasta 1,0 | +0,014 | 0,3 | 1,3 |
| 1,0 a 1,1 | −0,024 | −0,6 | 2,9 |
| 1,1 a 1,2 | +0,042 | 0,8 | 1,7 |
| más de 1,2 | **+0,226** | 2,5 | 1,0 |
| más de 1,25 | +0,385 | 3,2 | 0,6 |
| más de 1,3 | +0,513 | 3,1 | 0,4 |

- **Datos que nadie había mirado (SPY, DIA y QQQ, 1993–2005, sólo meses DESC):** caída y VIX sobre 1,2 ganó +0,75 ATR de cierre a cierre, t 3,9, pero son 19 días. Con el corte de 1,1 que predije, +0,10 y t 1,1: no alcanza. Lo que se repite es el orden, no el corte original.
- **Se gana de noche, no de día.** De 18:05 a 20:00 (t 3,5) y de 0:00 a 3:00 (t 2,7). Entrar a las 9:30 deja +0,02 y t 0,5: **la versión que sólo opera el día no sirve.**
- Más operaciones a cambio de menos por operación: miedo 1 o más, 8,9 por mes a +0,117; caída 2 y miedo 1, 11,4 a +0,079.
- Freno, objetivo y límite no la mejoran. Tendencia larga alcista o bajista da igual. Sumar EMD, t de 3,1 a 3,2. Dosis por intensidad: Sharpe de 0,98 a 1,06.

## Juntas (2018 en adelante, mismo riesgo por pata)
| | Sharpe | Taller | Examen | Meses ganados | Cobra en 12 meses | En 3 meses |
|---|---|---|---|---|---|---|
| V + ORB | 2,10 | 2,18 | 1,98 | 77 % | 40 % | 21 % |
| V + ORB + PÁNICO | 2,29 | 2,18 | 2,46 | 78 % | 49 % | 28 % |
| T + R + Z | 2,73 | 3,37 | 1,76 | 78 % | 56 % | 42 % |
| T + R + Z + PÁNICO | 2,88 | 3,32 | 2,24 | 78 % | 59 % | 46 % |
| **T + R + Z + V + ORB + PÁNICO** | **3,18** | 3,54 | 2,65 | 83 % | 58 % | 47 % |

Correlación con T + R + Z: PÁNICO 0,03; V + ORB 0,29. La caída máxima baja a la mitad (1,05 a 0,51 de la volatilidad anual). La chance de cobrar sube poco. **Estos Sharpe están inflados:** las reglas se eligieron con estos mismos años.

## Qué sigue
1. PÁNICO por intensidad del VIX, con su versión nocturna, es lo primero para REP cuando Nico lo autorice; antes calcular la potencia.
2. ORB NQ con contexto y salida por VWAP, con la compuerta: seguimiento en papel.
3. V sola no: está perdiendo fuerza. Dejarla dentro del ORB.

`pan_viejo.py` necesita los diarios de SPY, DIA y QQQ, que no se publican.
