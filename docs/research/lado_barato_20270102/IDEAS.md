# El lado barato de los mercados poco eficientes (ideas escritas antes de medir)

Estado: IDEAS (escritas y subidas antes de medir; el resultado está en `EXPLORACION.md`)

Fecha: 2027-01-02. Carril EXPLORAR, sólo DESC. Capital propio. Viene de `seis_menos_eficientes_20270102`: había efecto antes del costo y la plaza se lo comía. Acá se opera donde cuesta poco o sólo cuando el movimiento es grande. Se descarta la principal si el neto no llega a t 2 o si el control da lo mismo.

## 1. El ADR que se apartó de Buenos Aires, operado en Nueva York
- **Visto antes de escribir esto:** en los avisos de la tanda anterior (ADR caro), el ADR perdió 0,55 % contra el grupo en la rueda siguiente (t −5,2, bruto). No es una idea a ciegas: lo nuevo es el costo, el lado comprador, el control y el cierre de cada plaza.
- **Quién paga:** el fondo de afuera que compra o vende apurado un solo ADR; el local, que conoce la empresa, no lo acompaña.
- **Regla:** 13 ADR. Si el ADR está 2 % o más caro que su acción local (contra la mediana de las 13 y de sus 20 ruedas), venderlo en ese cierre; si está 2 % más barato, comprarlo. Salir al cierre siguiente. Contra el promedio de los 13.
- **Costo:** 0,2 %; adverso 0,4 %. **Ojo:** usa el mismo cierre que avisa, o sea que hay que calcularlo minutos antes. Por eso va también la versión que espera una rueda y el corte con los cuatro más operados, donde la punta es chica.
- **Control:** ADR que se movieron lo mismo ese día pero con la acción local acompañando (desvío menor a 1 %). Si también vuelven, no hace falta Buenos Aires.
- **Variantes:** 1,5 y 3 %; sólo vender; sólo comprar; invierno y verano de EE. UU. por separado (cambia la hora de cierre).

## 2. Fondos cerrados sólo en el extremo
- **Quién paga:** el minorista que vende en un mercado sin arbitraje. Todo el año el bruto fue real (+0,27 %) y apenas mayor que el costo; en el extremo debería ser mayor.
- **Regla:** comprar a 2 desvíos o más por debajo de su relación de 252 ruedas con fondos parecidos; salir a 0,5 o a las 60 ruedas; una rueda de espera. Costo 0,2 y 0,4 %. **Variantes:** 2,5 y 3 desvíos; con ventas.

## 3. Comprar en la apertura la local muy atrasada
- **Regla:** local 4 % o más barata que su ADR; comprar en la apertura siguiente y vender en ese cierre o dos ruedas después, contra el grupo. Costo 1,4 %. **Variantes:** 6 y 8 %. Aparte: reapertura después de un feriado argentino con Nueva York abierta, a favor de lo que hicieron los ADR.

## 4. El dólar de cada bono
- **Quién paga:** el que compra dólares con el bono de siempre (AL30) sin mirar los otros. **Regla:** dólar implícito de siete bonos contra la mediana; entrar a 1 %, salir a 0,2 % o 10 ruedas. Costo 0,72 % (cuatro puntas). **Variante:** 2 %.

## 5. Estar o no estar en el país
- **Quién paga:** el fondo grande que entra y sale de un país chico durante semanas. **Regla:** canasta de ADR argentinos comprada sólo sobre su promedio de 100 ruedas, contra tener siempre la misma exposición media. Costo 0,2 %. **Variantes:** 50 y 200 ruedas. **Réplica:** Brasil.

**Cuenta de lo mirado:** unas 25 variantes.

---
## Segunda parte (escrita y subida antes de medirla; ya vistas las cinco de arriba)
Pasaron la 1 (ADR, neto +0,26 %, t 3,95) y la 2 (fondos, neto +0,58 %, t 2,48). Se repiten **sin cambiar ningún número** en datos que no las eligieron, siempre DESC:
- **ADR, 2005 a 2015:** mismas empresas, años que nadie miró para esto. Además, entrar en la apertura siguiente de Nueva York en vez del mismo cierre (archivo con aperturas): si sólo gana con el cierre que avisa, no es operable así.
- **Fondos cerrados:** unos 200 que no estaban en la lista, agrupados igual (municipales, renta fija, acciones).
- **Qué las confirma como pista:** neto con t 2 o más en la réplica. Con menos de 1 se descartan.
- **Controles:** sin las 10 mejores; costo con la punta de hoy; fondos contra un fondo índice que sí se puede vender (MUB, HYG, SPY), no contra el promedio del grupo.

---
## Tercera parte: el costo verdadero (escrita antes de rehacer la cartera; ya vistas las tasas de alquiler)
Visto: tasa de Interactive Brokers de 47 fondos vivos, fines de diciembre de 2026: de 0,25 a 64 % anual. Comisión: 0,005 USD por acción en fondos de unos 10 USD es 0,1 % por vuelta; un centavo de punta, otro 0,1 %.
La señal no cambia. Cuatro versiones, sólo DESC:
- **A.** La de antes (0,2 % y 3 % parejo).
- **B.** Cada fondo con su tasa mediana de diciembre; los que ya no existen, con el promedio de los vivos.
- **C (principal).** Vender sólo fondos vivos con tasa de 3 % o menos y 50.000 acciones o más para prestar; comprar cualquiera.
- **D.** C, comprando también sólo los que operaban 1 millón de USD por día o más.
Todas con 0,2 y 0,4 %. **Se pide lectura sólo si C con 0,2 % da Sharpe 0,8 o más y con 0,4 % sigue a favor con t 1,5.** Si no, queda como pista sin lectura.
**Límite sabido de antes:** la tasa es de hoy, aplicada hacia atrás. Elegir los prestables con datos de hoy también mira el futuro: sirve para saber si hoy se puede operar, no como prueba.
