# Mejorar el módulo O (2026-12-28)

Pedido de Nico: antes de leer REP y HOLDOUT, mejorarlo. Carril EXPLORAR, sólo DESC. Escrito y subido antes de medir.

**La regla hoy:** comprar NQ a las 18:00 y vender a las 9:30 si el cierre está sobre su media de 20 días, la media sube contra 5 días atrás, el rango del día anterior no pasó 1,5 veces el normal y no es viernes. Sin stop. +0,053 rangos netos desde 2018 (t 3,4); antes de 2018, +0,012, menos que las noches sin señal.

**Quién está obligado a operar a esa hora:** quien quedó comprado al dar contrapartida a los que vendieron al cierre no puede soltar hasta que abren Asia y Europa, y cobra por esperar. En tendencia y con calma, los fondos que miden riesgo por volatilidad agregan compras.

## Parte 1. Qué condición trabaja
Las 4 condiciones por separado (sacar una por vez), en ES, NQ, YM y RTY juntos, desde 2018 y antes. No elige nada: dice cuál sobra.

## Parte 2. Siete causas, una sola versión de cada una
Se miden sobre las noches con señal, en los cuatro índices a la vez.

| Causa | Por qué ayudaría | Condición |
|---|---|---|
| VENDIERON | los intermediarios quedan comprados y cobran de noche | el día cerró debajo de su apertura |
| CIERRE_VENDEDOR | lo mismo, medido donde ocurre | bajó de 15:30 a 16:00 |
| DIA_CALMO | la regla mira el rango de ayer, no el de hoy, que ya se conoce | rango de hoy menor que el medio de 20 días |
| VIX_BAJA | los fondos por volatilidad compran cuando cae | VIX debajo de su media de 10 |
| TENDENCIA_LARGA | la caída corta dentro de una suba larga se recompra | cierre sobre su media de 200 |
| TODOS | la compra es de todo el mercado y no de unas pocas acciones | los cuatro índices sobre su media de 20 y subiendo |
| NO_ESTIRADO | al que llega tarde le queda poco | cierre a menos de un rango y medio de su media de 20 |

**Pasa** la que mejore con t de 2 o más desde 2018, tenga el mismo signo antes de 2018 y le gane a repartir la etiqueta al azar dentro de cada año (p < 0,05 dividido 7). Además se mide un puntaje a partes iguales: 4 causas o más contra menos.

## Parte 3. Salida, stop y hora de entrada
En NQ, con `edgelab.sdk.variantes`: stops de 0, 0,25, 0,4, 0,6 y 0,8 rangos; objetivos 0, 0,5 y 1; salir a las 3:00, 5:00, 8:25 o 9:30. Se elige dejando un año afuera: vale lo que gana en el año no usado, no el mejor de la grilla. Entrar 18:00, 18:05, 18:30 y 19:00.

## Parte 4. En la cuenta
La versión que quede, sólo si pasa, al lado de ORB_NQ. **Vara:** más de 790 USD y no más de 34 % de pérdida, con la mitad de la ventaja (los de O sin tocar), y al menos 4 noches por mes.

**Se corta** si nada pasa: queda O como está. No se da vuelta ninguna causa después de ver el número.

**Qué espero:** VENDIERON y CIERRE_VENDEDOR a favor; el stop, en contra del promedio pero a favor de la cuenta. Lo más importante es que alguna causa arregle los años anteriores a 2018.
