# Fútbol en Kalshi contra las cuotas de las casas: el dato primero

Estado: ABIERTO (escrito antes de medir)

**Qué cambia respecto de lo cerrado:** en `F-KALSHI-ESPERAR-EN-LA-PUNTA-NO` y `F-KALSHI-DICHOS-VENDER-SI-NO-SE-REPITE` se usaba sólo el precio de Kalshi. Acá hay una segunda fuente que mide lo mismo mejor.

**Motivo.** El precio del fútbol europeo se forma en las casas asiáticas, Pinnacle y Betfair, con límites altos y profesionales. En Kalshi apuesta público de EE. UU., que conoce a los equipos famosos y no la segunda de Inglaterra ni la liga belga; quien arbitra necesita cuentas en los dos lados y en las ligas chicas hay poca plata para pagar ese trabajo. Paga el que compra en Kalshi un equipo más caro de lo que vale en la casa. Seguirá pagando mientras el volumen por partido no justifique un arbitrador.

**Dato:** football-data.co.uk, cuota previa y cuota de cierre por partido (Pinnacle; si falta, Betfair; si falta, promedio). Probabilidad = inversa de la cuota, repartiendo el margen en proporción.

**Regla principal.** Entre diez minutos antes y el comienzo del partido, tomar la primera compra ajena de SÍ (y la primera de NO) en cada resultado (local, empate, visitante). Si lo que vale según la cuota de cierre supera ese precio más la comisión en 2 centavos o más, comprar ese lado. Un contrato, hasta el resultado. Error por partido.
**Segunda, sin nada de futuro:** con la cuota previa (se junta viernes o martes a la tarde), mirar Kalshi de 24 a 1 hora antes del partido, sólo si es posterior a la cuota.
**Control:** lo mismo sin pedir diferencia, y con las cuotas de otro partido al azar de la misma liga.

**Qué se tendría que ver si es verdad:** a mayor diferencia, mayor ganancia; más en ligas chicas que en la Premier; la cuota explica el resultado mejor que Kalshi.

**Reparto:** se explora en los días DESC hasta noviembre de 2025 (unos 500 partidos). Lo que sirva se congela y se repite en febrero, marzo, mayo y julio de 2026 (DESC no mirado). REP y HOLDOUT no se tocan.
**Descarta:** neto menor que 1 centavo con t menor que 2 en la réplica, o menos de 30 operaciones por mes.
**Límite conocido:** la cuota de cierre y los últimos diez minutos son simultáneos; por eso la segunda regla.

---
## Segunda parte: esperar, pero con el precio de las casas (escrita antes de medirla; ya vista la primera)
Primera parte: 15 casos en 430 partidos con 2 centavos de diferencia; no alcanza ni gana. Al comienzo del partido Kalshi se aparta 2 centavos (desvío) de la cuota y el SÍ se paga 1,1 de más.
**Qué cambia respecto de `F-KALSHI-ESPERAR-EN-LA-PUNTA-NO`:** ahí la orden iba un centavo sobre el último precio de Kalshi y me llenaban cuando el precio se iba. Acá el precio lo pone la cuota ajena: si Kalshi se mueve sin que la cuota se mueva, el que me llena se equivoca.
- **A (optimista):** en los últimos diez minutos, oferta de SÍ y de NO a la cuota de cierre más 2 centavos.
- **B (sin nada de futuro, decide):** desde que se junta la cuota previa hasta el comienzo, hasta 24 horas, oferta fija a la cuota previa más 2 centavos. Una por contrato y lado.
- Llena sólo si alguien paga más que mi precio. Se mide de dos formas: contra el resultado, y **contra la cuota de cierre**, que tiene mucho menos ruido.
- Comisión del que espera: cero, salvo las cinco ligas grandes (0,0175·P·(1−P)). Variantes: 1, 3, 4 y 6 centavos; grandes contra resto; SÍ contra NO.
**Sigue** si B gana contra el cierre 0,5 centavos o más con t 3 y no pierde contra el resultado. Entonces se congela y se repite en 2026.

---
## Tercera parte: una sola repetición en 2026 (escrita antes de bajar operaciones de 2026)
**La segunda parte no llegó a su vara:** B a 2 centavos dio +0,37 contra el cierre (t 1,8; 215 órdenes, 143 partidos) y +1,94 contra el resultado (t 0,6). Según lo escrito no seguía. Se hace igual **una** repetición porque la muestra era de 243 partidos y 2026 tiene unos 1.900: se declara como excepción.
**Sin tocar nada:** `esperar.py` y `medir.py` tal como están, sobre febrero, marzo, mayo y julio de 2026 (DESC no mirado). Decide B a 2 centavos, todas las ligas.
**Pasa** con 0,5 centavos o más y t 3 contra el cierre, y sin perder contra el resultado. Si no, se cierra con cuota previa; sólo quedaría probar con cuotas minuto a minuto.

---
## Cuarta parte: la cuota en vivo (escrita antes de medirla y antes de ver la repetición de 2026)
Dato nuevo: muestra gratuita (licencia MIT) con cada cambio de cuota de Pinnacle y otras tres casas en la Champions 2025-26, hora UTC al minuto. Sólo partidos en días DESC.
- **C, decide:** en las 24 horas previas, oferta de SÍ y de NO a la cuota viva de Pinnacle más 2 centavos, actualizada cada minuto **con la cuota del minuto anterior**. Llena si alguien paga más que mi precio. Como máximo una por contrato, lado y hora.
- **D:** comprar cruzando la punta cuando el precio ajeno queda por debajo de la cuota viva menos comisión menos 1 centavo; se ejecuta en la operación siguiente del mismo lado, no en la que avisa.
- Se mide contra el cierre y contra el resultado, error por partido. Variantes: 1, 3 y 4 centavos.
**Alcance:** son unos 70 partidos de la liga más líquida: sirve para saber si la cuota viva arregla lo que la cuota vieja no, no para confirmar. **Sigue** con 1 centavo o más contra el cierre y t 3.
