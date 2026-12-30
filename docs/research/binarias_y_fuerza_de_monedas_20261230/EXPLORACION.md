# Binarias desde 5 segundos y moneda fuerte contra débil

Estado: EXPLORACION
Frecuencia: vuelta tras un movimiento grande, decenas por día; pago de Tokio, 1,6 por mes
Lectura en dos preguntas:
- Pregunta 1 (¿gana neto?): no. Con pago del 90 % hace falta acertar 52,63 %. Lo mejor que aguanta un minuto de demora y saca la hora del cierre queda en 52 a 53 %: justo el peaje. En Forex, la moneda fuerte contra la débil no paga el spread en ningún plazo.
- Pregunta 2 (¿de dónde sale?): el precio sí vuelve un poco después de un movimiento grande, pero buena parte de lo que se ve es la cotización y no el mercado: empates, spread del cierre y pasos del futuro.

Variantes miradas: 135 de reglas propias, 1.728 de vuelta en divisas, 180 de fuerza, 5.040 celdas con ticks, 100 de Tokio y 8 del examen final. Sólo DESC.

## Nuestras reglas a plazo corto (27 reglas, desde 2018)
| Minutos | 1 | 5 | 15 | 30 | 60 |
|---|---:|---:|---:|---:|---:|
| Acierto, todas juntas | 52,7 % | 50,4 % | 53,1 % | 55,3 % | 54,1 % |

Son los mismos años en que se eligieron: están infladas. Cuanto más corto el plazo, menos ventaja. ORB_NQ y RUPTURA_PREVIA aciertan 42 y 32 % en total: ganan por pocas operaciones grandes, y la binaria no paga más por eso.

## Vuelta en divisas al contado (tras un movimiento grande)
- En el acto, 52 a 53,6 %. Un minuto tarde y sin las horas 16 a 19: 51 a 52,8 %. A las 9: 50,4 a 53,3 %.
- A las 17:00 de Nueva York se ve 60 a 78 %. Es el spread que se abre: el precio medio salta sin que nadie opere.

## Desde 5 segundos, con ticks de futuros (cerca de 100 sesiones por mercado)
- Euro, libra y yen aciertan 55 a 66 % entrando un segundo tarde, **pero entre 57 y 77 % de las veces a 5 segundos el precio no se mueve**. Si el empate se pierde, se pierde 53 a 74 % de lo arriesgado por operación.
- Si la casa devuelve el empate, daría a favor en papel. No se cree: el futuro se mueve de a pasos, y una casa que cotiza con más decimales ya muestra el precio corrido. Haría falta la cotización de la casa.
- Oro, que casi no empata: 50 a 54 %. Lo mejor es ir contra un movimiento grande de 5 minutos: 53,5 % a 1 minuto y 53,8 % a 5 (t 1,8 y 1,4). Es inestable: 51 % en meses pares y 54,4 % en impares.

## Pago de Tokio (YEN_PAGO a minutos)
- 2007-2017, que no se había mirado a minutos: 64,6 % a 15 minutos (122 casos, t 2,7) y 62,3 % a 60 (t 2,1). Un minuto tarde, 61,5 y 62,6 %.
- Desde 2018: 71 % y 69 %; un minuto tarde 60 % (t 1,5) y 65 % (t 2,6).
- Los días sin pago también dan 59 y 57 % en 2007-2017, y 55 y 56 % después. Con el dólar-yen al contado desde 2023, entrando un minuto tarde, los días en general quedan en 53 %.
- Es la única pista. Opera 1,6 veces por mes: no sostiene un bot.

## Moneda fuerte contra débil en Forex
- Seguir a la fuerte pierde. Ir en contra acierta 54,5 % a 5 minutos, pero son 0,3 puntos básicos contra casi 2 de spread; un minuto tarde y sin el cierre baja a 51,8 %, y con el yen (desde 2023) casi desaparece.
- Ninguna celda pasa a la vez el techo al azar y el spread. En el examen final (24 horas, 4 horas, un minuto tarde, sin el cierre) deja −0,3 puntos básicos brutos y −2,0 netos; con el yen −1,9. De once años, tres quedan apenas arriba de cero. Cerrada.

## Dos errores propios, corregidos
1. La tabla de «todas las horas» sumaba sobre el eje equivocado y daba 70 a 80 %. Se notó porque todos los plazos salían iguales.
2. **K85:** la primera cuenta de Forex promediaba por día y mostraba +2,9 netos (t 4,2) donde la verdad era −1,9. Los días con pocas señales pesaban de más, y son justo los que se dieron vuelta rápido: eso se sabe después. Se notó porque casi todas las horas perdían y el total ganaba. Ahora se cuenta por operación (`causa.por_operacion`), con una prueba que reproduce el error.

Sigue: nada en Forex por fuerza. Binarias, no seguir sin las cotizaciones y la regla de empates de la casa.
