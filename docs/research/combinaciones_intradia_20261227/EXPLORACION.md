# Combinaciones intradía con motivo; Som, Franklin y FundedSync con la información nueva (2026-12-27)

Estado: EXPLORACION (sólo DESC; nada confirmado). Ideas y signos escritos antes de medir en `IDEAS.md`.

Frecuencia: Som 19 días por mes, Franklin 9, los módulos entre 2 y 19; las combinaciones con 3 condiciones, de menos de 1 a 11.
Lectura en dos preguntas: Pregunta 1, ninguna de las doce combinaciones gana neto con el corte fijado y suma en la cuenta; Som sola sí deja plata esperada, pero pierde 6 de cada 10 veces. Pregunta 2, juntar causas con motivo sí separa las buenas de las malas en las reglas que siguen el movimiento (sobre todo antes de 2018), y al revés de lo que supuse en las que van en contra.

**Cuánto se miró:** 16 reglas existentes (Som, Franklin en dos mercados y 13 de los 15 módulos; W y A1 quedaron afuera porque su bruto ya era casi cero) con 5 causas fijas (o 4 en las contrarias) y 3 versiones; 12 combinaciones con 3 versiones. Después, sobre las dos que asomaban, 34 revisiones; y 31 agregados a canastas.

## Som y Franklin en props (un micro, costo de hoy, desde 2018, con el 47 % que conserva la familia de rupturas)
| | Neto por día | t | Sola, 12 meses | Pierde | Sumada a ORB_NQ | Sumada a T+R+Z |
|---|---|---|---|---|---|---|
| Som, cerrando 15:55 | +48 USD | 2,9 | +556 | 62 % | −267 | −618 |
| Franklin en NQ | +55 USD | 2,3 | +103 | 72 % | +4 | −506 |
| Franklin en NQ, sólo compras | +87 USD | 2,7 | −54 | 86 % | +98 (pierde 4 puntos más seguido) | −123 |
| Franklin en ES | +8 USD | 0,8 | −138 | 96 % | −91 | −238 |
| *Referencia: ORB_NQ* | | | +637 | 42 % | | |

- **Som:** entra por reglas sólo en la versión que cierra el día. No para sumarla a otra cuenta: su peor momento es de 219 USD por operación en la mediana, 612 en el decil alto y 2.733 en la peor, y come el margen de las demás. Única forma razonable: cuenta propia, un micro, sabiendo que 6 de 10 veces se pierde lo pagado. Parte de la ganancia viene de 2020 (+191 por día); los demás años van de −5 a +78.
- **Franklin:** no. Gana en promedio todos los años desde 2018, pero opera poco para pagar una cuenta y se mueve parecido a ORB_NQ (0,34).

## FundedSync: ¿se puede mejorar?
- El puntaje de cinco causas funciona como idea en las seguidoras: antes de 2018, +0,020 rangos por punto (t 4,5); desde 2018, +0,009 (t 1,9). Que se achique en los años recientes es una advertencia.
- **Ninguno pasa** el corte fijado (t de 2 o más desde 2018, igual en pares e impares y mejor en la cuenta). El más cerca es C: t 2,2, pero opera 3 días por mes y sola pierde.
- **T**, el mejor: con 3 puntos o más opera 10,6 días por mes en vez de 17,6 y gana 56 USD por día en vez de 43, pero sola deja menos (+346 contra +674). En la canasta T+R+Z cambia poco: +37 USD y pierde 6 puntos menos seguido. Es una pista para gastar menos margen, no una mejora demostrada.
- **N** con 3 puntos o más es la única que acompaña a ORB_NQ (+152 USD, pierde 2 puntos menos), con 4 días por mes; en T+R+Z resta 186. **V** mejora de −202 a +11 al lado de ORB_NQ: no alcanza.
- **P y O** (contrarias) van al revés de lo que supuse: rinden peor cuanto más «estiradas» están. No se da vuelta el signo ahora: sería elegir después de ver.
- Sumar más módulos a T+R+Z empeora la cuenta en casi todos los casos: cada uno agrega riesgo del mismo mercado.

## Las doce combinaciones nuevas
Ninguna pasa con 3 de 4 condiciones. Bonos, cobre con petróleo, yen, euro y Nikkei no pagan el costo ni con las cuatro. En conjunto el bruto sube 0,007 rangos por condición (t 2,2 con toda la historia; 1,7 desde 2018).

Dos asoman sólo con **las cuatro** condiciones, un corte que no era el fijado:
| | Días por mes | Neto (rangos) | t | Contra azar del mismo año | En la cuenta |
|---|---|---|---|---|---|
| 1. Miedo alto que afloja y el índice abre arriba, noche y ayer firmes, bonos quietos: compra 09:31–15:55 (y el espejo) | 1,1 | +0,091 | 2,4 | p 0,02 y 0,03 | no: muy pocos días; al lado de ORB_NQ +4 USD |
| 2. A las 15:00 el día va fuerte, cobertura obligada grande, los cuatro índices igual, VIX alto y última hora a favor: seguir hasta 15:55 | 4,9 | +0,024 | 2,3 | p 0,02 y 0,08 | no: gana poco contra su riesgo |

- Aguantan cambiar el stop, los cuatro índices y casi todas las épocas. La 1 baja a +0,037 sin sus cinco mejores días y a +0,050 entrando 09:45; la caída del VIX no aporta: el trabajo lo hacen la noche, el cierre de ayer y los bonos.
- Son mecanismos creíbles que hoy no alcanzan para una prop. Sirven como día de más tamaño de otra regla, no solas.

## Errores encontrados y corregidos en el camino
- Los módulos marcan la entrada con el final de la vela y mi primera medición veía un minuto del futuro. Corregido, el efecto reciente bajó de t 2,1 a 1,9.
- A Franklin le estaba pasando hora universal en vez de Nueva York; se corrigió antes de leer ningún resultado.

**Qué sigue:** usar las causas para decidir el tamaño de ORB_NQ y T (uno o dos micros), en vez de buscar reglas sueltas nuevas.
