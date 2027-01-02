# ¿El movimiento se hizo con volumen o en el vacío?

Escrito el 2026-12-28 antes de medir. Sólo DESC. 16 futuros (con Nikkei y MidCap; el plan decía 15 por error de cuenta), velas M1.

**Por qué otra forma.** Los huecos y paredes del perfil ya se midieron (`vacios_volumen_20261228`, 210 variantes): el recorrido es del tamaño del costo. Afuera pasa lo mismo: 6.284 rupturas del área de valor en el S&P no dan nada (Howard 2026, SSRN 6350238). Acá el volumen no marca niveles: califica un movimiento de horas, y se mantiene hasta el cierre.

**Quién está obligado.** Campbell, Grossman y Wang (1993): quien absorbe un pedido grande sin información cobra por hacerlo, y el movimiento se devuelve. Llorente y otros (2002), y Chueh y otros (2004) en el futuro de Taiwán: si el volumen trae información, el movimiento sigue, sobre todo en la apertura. El signo no está decidido: se miden los dos lados y se cuentan.

**Movimiento** (|D| > 0,3 ATR; ayer > 0,5): noche (cierre 16:00 a 09:30), apertura (09:30 a 10:30), mediodía (cierre a 12:00), tarde (cierre a 14:30) y ayer (sesión 09:30 a 16:00, se opera hoy 09:31). Entrada un minuto después; salida a 120 minutos y a las 15:55; stop de emergencia 1 ATR.

**Cuatro medidas de volumen, cada una con su gemela sin volumen (placebo):**
| | Medida | Gemela |
|---|---|---|
| V | volumen de la ventana contra la mediana de sus 20 sesiones previas | rango de la ventana |
| E | volumen por unidad de rango (poco = precio que viaja en el vacío) | minutos con rango por encima de lo usual |
| A | aceptación: parte del volumen de la ventana operado a ±0,10 ATR del precio actual | lo mismo contando minutos |
| S | volumen de los minutos a favor menos en contra, sobre el total | lo mismo contando minutos |

Alto y bajo: tercios contra los 120 movimientos previos del mismo mercado.

**Hipótesis principal, dos celdas por ventana:** «vacío» (V bajo y A bajo) se devuelve; «aceptado» (V alto y A alto) sigue.
**Secundarias:** cada medida sola, alta y baja, en todos los mercados y en cuatro grupos (índices; metales y energía; bonos; divisas).

**Pasa** si el bruto supera al costo, le gana a su gemela, gana en años pares, impares y desde 2020, en más de la mitad de los mercados, con |t| mayor que el mejor por azar entre todo lo mirado, y opera 4 veces por mes o más. No se agregan umbrales ni horas después de ver la tabla.

## Después de la tabla: sólo diagnóstico (escrito antes de correrlo)
Ninguna de 488 celdas pasa. Se miran las vecinas de «aceptado, índices, mediodía» (decisión 11:00 a 14:00, banda 0,05 a 0,20 ATR) para saber si es meseta o celda suelta, y si «ayer con volumen alto se devuelve» sale del volumen o del rango. **No se elige la mejor vecina**: si la mayoría no gana, se cierra. Si es meseta, queda como pista con los números de la celda original.

## Segundo diagnóstico (escrito antes de correrlo)
En «ayer», sólo la combinación volumen alto y rango alto se devuelve (+0,076 bruto). Es una lectura posterior. Se desarma por época, grupo, lado, mejores días y agitación del mercado. Se cierra si desde 2020 no gana, si depende de unos días o si es la reversión con miedo ya conocida (REVERSION_DE_DIA, DEVUELVE_CON_MIEDO), es decir si fuera de los días agitados no queda nada. Se miran 9 combinaciones de tercios más vecinas de umbral (tercio 0,60 a 0,80; movimiento 0,3 a 0,8).

## Uso sin costo (escrito antes de correrlo)
En una operación ya abierta la información no paga costo. Se parte lo que **falta** ganar desde las 11:30, 12:00, 12:30 y 13:00 en T, R, Z, N, V y Franklin de NQ (sólo DESC) según la aceptación con volumen (A) y sin volumen (A0), en tercios contra las 120 sesiones previas. Sirve sólo si con A baja lo que falta es **negativo** en T y en la mayoría de las reglas y horas: ahí cerrar antes mejora. Si sólo es menos positivo, no se toca nada.

## Último control (escrito antes de correrlo; idea nacida de la tabla anterior)
Salió al revés: con el precio en el vacío falta ganar más, y pegado a lo operado falta casi cero. Dos preguntas y se termina:
1. ¿Es sólo «la operación ya va ganando»? Se cruza con el tercio de la ganancia abierta. Si dentro de cada tercio de ganancia la diferencia desaparece, no hay nada nuevo.
2. ¿Sirve al entrar? Resultado completo según el tercio de A y A0 en el minuto de entrada, contra las 120 sesiones previas a esa misma hora. Vale como pista si «vacío» supera a «pegado» en al menos 5 de 6 reglas, antes y desde 2020, y con más diferencia en A que en A0 (si no, no es volumen).

## Solape con las siete causas de T (escrito antes de correrlo)
Se cruza la posición en el tiempo (A0) con el puntaje de causas ya guardado de T, R y Z. Si con siete causas o más «pegado» gana parecido a «vacío», el puntaje ya lo captura y no se agrega nada.
