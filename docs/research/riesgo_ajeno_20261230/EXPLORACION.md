# Quedarse con el riesgo que otro quiere sacarse

Estado: EXPLORACION
Frecuencia: futuros, menos de 2 días por mes cada regla; opciones, casi todos los días desde 2022
Lectura en dos preguntas:
- Pregunta 1 (¿gana neto?): no. Vender opciones de una sesión pierde después del spread. En futuros sólo queda a favor comprar el hueco del domingo con miedo, con 49 días en toda la historia.
- Pregunta 2 (¿de dónde sale?): la prima de un día existe apenas en el fin de semana (bruto 3 a 7 % del riesgo contra casi cero entre semana), y viene de los años impares.

Variantes miradas: 13 fichas de futuros y 56 celdas de opciones con los tres fondos juntos (184 contando cada uno). Sólo DESC.

## Futuros: ocho reglas y sus versiones baratas
| Regla | Bruto | Costo | Neto (rangos) | Le gana al mismo horario sin señal |
|---|---:|---:|---:|---|
| Domingo con miedo | +0,200 | 0,031 | +0,169 | sí (p 0,003) |
| Noche sin dueño | +0,064 | 0,032 | +0,032 | sí, justo (p 0,05) |
| Europa descarga | +0,059 | 0,028 | +0,031 | casi (p 0,10) |
| Vigilia de inflación | +0,004 | 0,041 | −0,036 | no |
| Mediodía Russell, antes del cierre, oro, cobre | −0,09 a +0,02 | | −0,005 a −0,142 | no |

Ninguna pasa la corrección por cantidad (la mejor, q 0,25). **Domingo con miedo** es 0,6 días por mes, y por día con operación da +0,092 (t mensual 1,3); sin sus diez mejores días pierde. El motivo hablaba de comprarle al que vende, pero la pieza también vendía: comprando da +0,217 (49 días, t 2,2) y vendiendo −0,114. El hueco del domingo ya estaba medido, con el mismo problema de pocos días.

## Vender opciones de una sesión (SPY, QQQ, IWM; 2008-2025)
Se cobra el precio de compra y se paga el de venta, con la pérdida topada. Resultado sobre lo arriesgado, los tres juntos:

| Forma | Bruto | Neto | t | Fin de semana, neto | Con dato grande, neto | Opción cara, neto |
|---|---:|---:|---:|---:|---:|---:|
| Cóndor (principal) | +0,1 % | −3,7 % | −3,0 | +0,8 % | −3,9 % | −9,4 % |
| Vender puts | +1,0 % | −0,9 % | −0,9 | +1,9 % | +1,3 % | −3,2 % |
| Vender calls | −1,2 % | −3,7 % | −3,3 | −1,8 % | −6,0 % | −7,4 % |
| Vender en el centro | +2,4 % | −2,5 % | −1,7 | +4,3 % (t 1,3) | −3,1 % | −6,4 % |

- El motivo falla en dos de sus tres señales: con dato grande y con la opción cara tendría que pagar más y paga menos. Cuando está cara es porque el mercado se va a mover.
- A cinco sesiones, igual: −0,1 a −3,6 %.
- Vender puts sin lo que ganó la bolsa pierde (−1,7 %, t −2,8): lo que parece prima es estar comprado.
- El precio del fondo se saca por paridad; contra el cierre diario, el retorno difiere 7 puntos básicos en el medio y 35 en el peor 5 %. La foto es de minutos después del cierre: agrega ruido, no un sesgo a favor.

## Qué cambia
«Riesgo ajeno» no alcanza como motivo: pagó cuando el miedo ya estaba caro **y** la bolsa se compraba (lo que ya tenemos), no como receta general. La guía salía de seis casos y esta tanda, la primera que la pone a prueba, no la apoya.

Sigue: no vender opciones cortas. Domingo con miedo, sólo comprando, queda como día de aviso para sumar a la canasta de pocas operaciones, no como regla sola.
