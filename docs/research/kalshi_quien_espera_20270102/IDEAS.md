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
