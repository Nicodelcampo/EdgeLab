# Reglas congeladas antes de leer los meses reservados (2026-12-25)

Elegidas mirando sólo ELECCION (883 días, 2010-07 a 2025-08) después de 3.584 reglas, 476 regresiones y 638 variantes de indagación. Se leen una sola vez.
Ninguna llega limpia: las tres pierden en elección si se sacan los 10 mejores días. Se leen porque son lo mejor de cada familia y para cerrar la
pregunta, no porque ya alcancen. Las tres operan ES, NQ, YM y RTY (cada uno con su señal), salen a las 15:55 y no usan stop.

- **A · Amplitud sobrante (principal, familia 1).** A las 11:30, cinco medidas (% sobre apertura igual y por dólares, % sobre precio medio igual y por
  dólares, mediana del movimiento en ATR) menos lo que explica el índice (desde apertura y desde ayer, lineal y tanh(2x)); cada resto en desvíos,
  promedio, otra vez en desvíos. Más de +0,5: comprar; menos de −0,5: vender. Entrada 11:31. Coeficientes y desvíos fijados con ELECCION.
  Elección: bruto +0,025 ATR (t 2,1), neto −0,003; desde 2018 neto +0,024. Azar del conjunto de horas y medidas: p 0,025.
- **B · Volumen de la primera hora y seguir (familia 4).** Mediana entre acciones del volumen de 09:30 a 10:30 sobre su media de 14 días > 0,9 y el
  índice a más de 0,15 ATR de su apertura: seguir el lado del índice. Entrada 10:31. Elección: neto +0,047 por día (t 1,4).
- **C · Corto con mercado concentrado (familia 6).** A las 11:30, menos de 30 % de los dólares por encima de su precio medio del día y las 10 más
  negociadas explican más de 0,2059 del movimiento: vender. Entrada 11:31. Elección: neto +0,077 por día (t 1,6), 62 días.

**Pasa si** en los reservados: neto > 0, le gana a su control con el índice, no depende de los 10 mejores días ni de un solo índice y aguanta un minuto
de atraso. Controles: A, ir contra el índice en igual cantidad de días; B, seguir al índice los días sin volumen; C, vender con el índice a
menos de −0,3 ATR de su apertura y la misma concentración. No se retoca nada después.
