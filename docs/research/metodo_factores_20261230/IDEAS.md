# Cómo buscar factores: qué forma conserva, cuánto dato pide y si sirve en las demás estrategias (2026-12-30)

Escrito y subido antes de medir. Sólo DESC. Lo pidió Nico: estudiar el método que usé en el oro para aplicarlo al resto del repo, y ver si relacionar factores de dos activos multiplica el beneficio.

**De dónde sale:** en el oro, los mejores cruces de dos factores ganaban en la tabla y al hacerlos regla se desarmaron. El modelo con todos los factores juntos y freno, aprendiendo sólo de años anteriores, sí anticipó la dirección (correlación 0,08, p 0,005).

## A. Qué forma de buscar conserva
Oro, tres momentos y dos salidas, año por año desde 2014 aprendiendo sólo del pasado. Se comparan: todos juntos con freno, el mejor factor, los 30 mejores votando; con los factores solos y con los solos más sus cruces. Azar: 100 corridas con el resultado corrido en el tiempo.

## B. Cuántos casos hacen falta
Se plantan efectos conocidos en los factores reales del oro, con resultado al azar: uno solo, un cruce, o treinta que suman poco cada uno. El techo es una correlación de 0,10 (y de 0,20 para el caso fácil). Se mira qué parte recupera cada forma con 600, 1.200 y 2.300 casos, en 20 sorteos.

## C. Las 27 estrategias con operaciones guardadas
Con lo que pasaba en 15 mercados en el minuto exacto de cada entrada, a favor o en contra de la operación, ¿se sabe antes cuáles van a ganar? Forma única, elegida antes de mirar: todos juntos con freno 10, sin cruces, factores solos más estados. Las que tienen menos de 300 operaciones no llegan a dar un juicio propio y sólo suman al promedio.
Una estrategia pasa si su p sobrevive a haber mirado todas (Benjamini y Hochberg al 10 %) y la mitad de pronóstico alto le gana a la baja en años pares y en impares. También se juzga el promedio de todas.
Aviso: varias ya gastaron REP y HOLDOUT. Lo que salga acá no se puede confirmar en esos datos sin permiso nuevo.

## D. Dos activos relacionados
**Motivo:** si dos mercados que se vienen moviendo juntos tienen cada uno, por su cuenta, motivos para ir al mismo lado, los que operan la relación empujan a los dos. El costo no crece, así que un bruto algo mayor da un neto mucho mayor.
**Cómo:** cada mercado hace su pronóstico sólo con sus propios factores, año por año. Pares con correlación de 60 días de 0,3 o más en valor absoluto. Se mira qué hizo el mercado A según si su pronóstico y el de B (dado vuelta si la relación es inversa) son fuertes y coinciden. 15 mercados, tres horarios: 01:31 a 08:15, 03:01 a 08:15 y 09:46 a 15:55.
**La pregunta exacta:** lo que gana cuando los dos avisan, ¿es más que la suma de lo que gana cuando avisa cada uno solo? El azar corre el pronóstico de B en el tiempo, 200 veces.
**Pasa** si el excedente es positivo con p de 0,05 o menos en el conjunto y el neto con los dos avisos es positivo.

## E. ¿Y si coinciden varios? (escrita después de ver D y antes de medir esto)
En D, de 09:46 a 15:55, cuando avisan los dos el bruto es 0,021 contra 0,0002 y 0,0011 de cada uno solo (p 0,005), pero no paga el costo de 0,042. En los dos horarios de noche no hay excedente.
**Qué se mide:** sólo ese horario. Para cada mercado con aviso propio fuerte se cuentan los relacionados (correlación de 0,3 o más) que avisan para el mismo lado, menos los que se oponen: saldo de cero o menos, 1, 2, 3 o más. ¿Sube el bruto con el saldo? ¿Paga el costo con 3 o más?
**Controles:** el mismo saldo con los avisos ajenos corridos en el tiempo, todos juntos para conservar cómo se parecen entre sí (200 veces); mitades de años; y otras dos horas de entrada, 10:31 y 11:31.
**Pasa** si con 3 o más el neto es positivo con t de 2 o más agrupado por día, en las dos mitades, con p de 0,05 o menos, y las otras dos horas también dan excedente. Son un horario elegido de tres: cuenta como mirado.

## F. El Nasdaq con acuerdo de varios (escrita después de ver E y antes de medir esto)
E no pasa con los 15 mercados (neto −0,005 con 3 o más). El Nasdaq solo deja +0,067, +0,042 y +0,018 en las tres horas. Es el mejor de los cuatro índices y de 15 mercados mirados, así que se juzga con esa cuenta.
**Regla fija:** a las 09:46, NQ con aviso propio fuerte y saldo de 3 o más; stop de 0,5 rangos; salida 15:55.
**Se mira:** neto, t, mitades y desde 2020; contra el azar del mejor de los 15 mercados (avisos ajenos corridos juntos); saldo de 2 y de 4; sin el aviso propio; sin los diez mejores días; qué da los días en que ORB_NQ opera y los que no, y la correlación con ella; y lo que pide la cuenta.
**Pasa a pista** si neto t de 2 o más, positiva en las dos mitades y desde 2020, y p de 0,10 o menos contra el mejor de 15.
