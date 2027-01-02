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
