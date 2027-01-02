# Tamaño según cuántas reglas nocturnas avisan, para capital propio

Escrito antes de medir. Sólo DESC. Ya sabía por `tendencia_en_rebanadas_20261227` que dos avisos o más rinden más por día que uno en ES; eso no se vuelve a contar como hallazgo.

**Quién está obligado:** el que vende cobertura y el que baja riesgo tras una caída. Si varias medidas distintas marcan lo mismo, la presión es mayor.

**La pregunta que falta:** operar cada regla con su propio contrato (la forma de hoy) ya agranda la posición cuando avisan varias. ¿Conviene cambiar esa forma?

- **Reglas:** las mismas ocho (IBS_SESION, PANICO, SKEW25, PCR30, PRIMA_QQQ, TESTIMONIO, PRE_FOMC, C2VZ). Compra 18:30, sale 15:55. ES es el principal; NQ, YM y RTY, comprobación.
- **Formas de tamaño, por cantidad de avisos n:** hoy (n contratos); uno solo si n≥1; **principal: uno si n≥2, nada si n=1**; 1 y 2; n con tope 3; dos razones distintas o más (caída, opciones, volatilidad, calendario).
- **Comparación justa:** todas con el mismo desvío anual (10 %). Se mira ganancia, peor caída y años positivos.
- **Controles:** repartir los mismos tamaños al azar entre los días con aviso; diferencia contra la forma de hoy con remuestreo por bloques; sacar una regla por vez; años pares e impares; antes y desde 2018; dentro de días de VIX alto y bajo.
- **Vara:** la principal reemplaza a la de hoy sólo si gana más a igual riesgo con probabilidad de 95 % o más y no depende de una sola regla. Si no, se deja como está.

**Agregado después de la primera medición:** cada regla con su hora de entrada, salida y stop de catálogo (PRE_FOMC sale 13:55 y C2VZ 09:25; con la salida común de 15:55 quedaban mal representadas), y el resultado en dólares con contratos enteros.
