# O como estado del mercado, no como regla nocturna (2026-12-28)

Pedido de Nico: seguir con O, cambiando el enfoque de raíz para tener más chances. Carril EXPLORAR, sólo DESC. Escrito y subido antes de medir.

**Por qué el enfoque anterior no podía encontrar mucho:** filtraba 455 noches de un mercado. Con tan pocas, sólo se ve una mejora enorme, y ya se probó que no la hay.

**Qué cambia:** O deja de ser «comprar NQ de noche». Es un **estado**: NQ sobre su media de 20 días, media subiendo contra 6 días atrás, rango de ayer hasta 1,5 veces el normal, sin domingo. Se conoce al cierre y vale para toda la sesión siguiente. La pregunta pasa a ser dónde paga ese estado. No se toca su definición.

**Quién está obligado:** en tendencia y calma, los fondos que igualan riesgo y los que siguen tendencia tienen que sumar compras, y quienes están vendidos tienen que recomprar. Si es cierto, se tiene que ver en más lugares que la noche de NQ.

## Cuatro preguntas
**A. ¿A qué hora?** Doce tramos de la sesión, de 18:05 a 15:55, promedio de ES, NQ, YM y RTY: con estado contra sin estado.

**B. ¿Conviene decidir durante la noche?** A las 20:00, 0:00, 3:00, 5:00 y 8:30 ya se sabe si bajó o subió más de 0,1 rangos desde el cierre de las 16:00. Comprar desde ahí hasta las 9:30 y hasta las 15:55, con estado: tras la baja (se recompra la caída) y tras la suba (sigue la compra obligada).

**C. ¿El estado enciende las reglas del día que ya tenemos?** Las cuatro propias (T, R, Z, ORB_NQ) y las casi 1.800 series medidas: resultado con estado contra sin estado, y por clase de regla.

**D. ¿Es un fenómeno de todos los mercados?** (1) Cada uno de 11 futuros que no son índices de EE. UU., con su propio estado: comprar de noche si está en suba calma, vender si está en baja calma. (2) Con el estado de NQ, los mercados que se mueven con el apetito por riesgo: comprar NKD, HG, CL, 6E, 6B; vender 6J, ZN, ZB, GC.

## Vara, igual para todo
- t de 3 o más desde 2018 y mismo signo antes de 2018.
- Le gana al máximo de su propia parte cuando el estado se corre en el tiempo (corrimiento circular, que respeta que el estado dura muchos días seguidos): p < 0,05 contra el máximo.
- Neto de costo cuando es una regla y no una diferencia.
- En C, además, mismo signo en años pares e impares.

Lo que pasa va a la cuenta junto a ORB_NQ. Lo que no pasa no se da vuelta ni se refina.

**Qué espero:** C es la que más chances tiene, porque usa toda la información ya medida; D1 dice si O es un fenómeno general o sólo la suba de NQ de estos años.

## Agregado después de medir A, B, C y D
Nada pasó la vara. En A apareció algo en las dos épocas: con estado O, los índices **caen de 9:30 a 10:00** (−0,014 contra +0,010 desde 2018, t −2,2; −0,025 contra +0,016 antes, t −3,2). Motivo posible, escrito después de verlo: quien compró de noche toma ganancia cuando abre el contado.
Como se vio después, no cuenta con esos datos. **Una sola prueba, en datos sin usar:** enero de 2006 a mayo de 2010 (DESC, excluido de A por la fecha de inicio), promedio de ES, NQ, YM y EMD.
- **Se sostiene** si la diferencia es negativa con p < 0,05 de un lado, contra el estado corrido en el tiempo. Potencia a lápiz: 65 %.
- Se informa además qué deja neto vender 9:30 y recomprar 10:00 en todas las épocas. Si no paga el costo, sirve a lo sumo para demorar compras, no como regla.
