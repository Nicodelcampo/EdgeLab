# Kalshi: cobrarle al apostador apurado (ideas escritas antes de medir)

Estado: IDEAS (escritas y subidas antes de medir; el resultado está en `EXPLORACION.md`)

Fecha: 2027-01-02. Carril EXPLORAR, sólo DESC. Capital propio. Pedido de Nico: mercados poco arbitrados, alta frecuencia y alta rentabilidad, con la fuente correcta.

**Lo que ya se sabe.** Pronosticar la temperatura no sirve: siete trabajos ajenos e independientes con pronósticos públicos y termómetros pierden contra el precio de Kalshi. En el repo, índices y petróleo: el precio acierta y esperar en la punta pierde 0,41 centavos (`F-KALSHI-INDICES-PETROLEO-NO`). Queda sin medir el resto: deportes, clima, espectáculos, política, dichos, cripto.

**Quién paga y por qué va a seguir pagando.** El aficionado que quiere que algo pase: compra el SÍ, compra lo improbable y cruza la punta porque no lo vive como una inversión. En índices y petróleo del otro lado hay profesionales; en los demás, menos.

**Medición 1, todas las operaciones (el que esperaba, hasta el resultado).** Ganancia por contrato del que tenía la orden puesta: por categoría, por precio y por lado. Neto de la comisión del que espera. Error agrupado por evento y por mes.
- **Principal:** venderle el SÍ de 1 a 15 centavos al que lo compra apurado, fuera de índices, materias primas y cripto.
- **Segunda:** venderle cualquier SÍ. **Control:** comprarle el NO a la misma altura de precio (si gana igual, no es «querer que pase» sino cobrar la punta).
- Se elige la categoría en los meses impares DESC y se lee en los pares.

**Medición 2, sólo para la que pase: ¿me llenan a mí?** Orden a un precio fijo; cuenta como llena sólo si después alguien pagó **más** que ese precio (o sea, se agotó la fila entera). Es la versión dura; la medición 1 es la blanda.

**Qué se tendría que ver si es verdad:** gana en varias categorías de aficionados a la vez y no en índices; más en SÍ que en NO; sobrevive a la versión dura. Se descarta si la versión dura da neto cero o si vive de un solo mes o evento.

**Cuenta de lo mirado:** unas 9 categorías, 6 tramos de precio y 2 lados; una regla principal.

---
## Medición 2, regla exacta (escrita antes de correrla; ya vista la medición 1)
Medición 1: el que esperaba ganó +1,05 centavos por contrato (t 9,3) con SÍ baratos; el NO a la misma altura +0,91: se cobra la punta, no «las ganas de que pase».
- **Regla:** en cada hora en punto, mirar el último precio del contrato (de las últimas 24 horas) y dejar una oferta de SÍ un centavo arriba durante esa hora. Un contrato, hasta el resultado. Espejo: oferta de NO un centavo arriba.
- **Llena dura:** en esa hora alguien compró a **más** que mi precio. **Llena blanda:** a mi precio o más.
- **Categorías:** las que en meses impares dieron t 2 o más vendiendo SÍ de 16 a 99: cripto, clima, espectáculos, dichos, combinadas; y deportes de 1 a 15. Se leen los meses pares aparte.
- **Variantes:** a dos y tres centavos; por tramo de precio; por horas que faltan. Error agrupado por día, no por evento.
- **Pasa** si la versión dura da más de 0,5 centavos con t 3 y a favor en las dos mitades. Comisión del que espera: cero, salvo series con comisión propia.

---
## Tercera parte: «¿dirá tal palabra?» (escrita antes de medirla; ya vistas las mediciones 1 y 2)
En la versión dura, de 18 casillas por lado, sólo «dichos» vendiendo el SÍ de 16 a 99 pasó la vara: +3,96 centavos (t 3,1), a favor en las dos mitades, y el espejo pierde 9,5. **Se eligió mirando: hay que tratar de romperla.**
**Motivo:** la lista de palabras la arma quien quiere que se apueste; el que apuesta imagina el discurso donde la palabra aparece, no los muchos donde no. Nadie grande arbitra un mercado de pocos miles de dólares.
**Pruebas para romperla:** (1) una sola venta por contrato, no una por hora; (2) cada contrato pesa igual y error por evento; (3) sin los diez mejores eventos; (4) por serie (Trump, otros políticos, empresas, deportes); (5) por mes y por tramo de precio; (6) cruzando la punta y pagando comisión: comprar NO al último precio al que alguien ya lo compró; (7) cuánta plata entra.
**Sigue viva** si (1)+(2) da t 2,5 o más y (3) queda a favor.

---
## Cuarta parte: réplica en 2026 (regla congelada, escrita antes de bajar un solo dato)
Visto hasta noviembre de 2025: sin Trump (frenado por el regulador el 13-11-2026) ni deportes (retirados), una venta por contrato da +6,54 centavos (t 4,4; 113 eventos); cruzando la punta con comisión, +6,14 (t 4,1).
**Réplica:** marzo y julio de 2026, meses DESC posteriores a todo lo mirado. Mismas dos reglas, sin tocar un número, con la misma lista de exclusión:
- **Principal, cruzando:** seis horas después de la primera operación del contrato, comprar NO al primer precio al que alguien lo compra, si el SÍ vale 16 a 99; pagar comisión; esperar el resultado.
- **Segunda, esperando:** oferta de SÍ un centavo sobre el último precio de las horas anteriores, llena sólo si alguien paga más; una por contrato.
**Pasa** si la principal da 2 centavos o más con t 2. **Se cae** si da menos de 1 o el signo cambia entre los dos meses. También Trump y deportes aparte, sólo para saber.

**Agregado antes de medir la réplica:** la lista bajada trae también mayo y la segunda mitad de febrero de 2026, que por fecha son DESC. Lo que decide sigue siendo marzo y julio, como se escribió; febrero y mayo van aparte, como segunda réplica. Si no se llega a bajar todo, se mide una muestra al azar de contratos, sorteada antes de ver precios.

**Tamaño de la muestra, fijado antes de ver precios (17:20 UTC):** los primeros 8.100 contratos del orden al azar (semilla 7), de 19.557.
