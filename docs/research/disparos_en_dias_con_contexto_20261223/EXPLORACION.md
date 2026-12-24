# Disparos nuevos sólo en días con contexto (exploración, 2026-12-23)

Estado: EXPLORACIÓN cerrada — sólo DESC, 2018 a 2026, neto con costo de mini.

**Pregunta:** ¿hay otras entradas que ganen en los días con 2 de 3 contextos (ayer ida y vuelta, VIX sin salto, noche a favor), además del ORB?

**Qué se miró:** 3.326 reglas al azar de la forja en NQ, ES, YM y RTY, y otras 3.704 sólo en NQ, en los dos sentidos. Control: la misma regla con las señales de otra sesión y el contexto del día propio. Se elige en 35 meses (taller) y se mide en los otros 25 (examen).

**Qué dio**
- **Cuatro índices juntos:** nada. Las elegidas dan t −0,43 en el examen.
- **NQ:** la canasta de las 673 elegidas (t de taller de 2 o más) da t 2,05 en el examen; la de control, −0,75. En días sin contexto da −1,26.
- **Pero es el ORB otra vez:** correlación mensual 0,73 y, descontado el ORB, t −1,24. Ninguna de las 12 familias con cinco o más elegidas suma por encima del ORB (la mejor, t 0,85).

**Lectura:** en NQ hay una sola ventaja de este tipo, el día con recorrido, y el ORB ya la toma mejor (t 4,44 en los mismos meses). No es prueba independiente: el contexto y el ORB se eligieron mirando estos mismos días.

**Límite:** el resultado en los días en que el ORB no operó (t −3,19) no sirve como filtro: eso se sabe recién al final del día.

**Qué sigue:** no gastar Kaggle en esta búsqueda. Para sumar una pata distinta hay que cambiar de mercado, de horario o de mecanismo, no de disparo.

## Aparte: el ORB con contexto en una cuenta de fondeo (estimación, `molde_orb.py`)

Molde: objetivo 6 %, pérdida máxima 4 % desde el mayor cierre, −2 % por día, mejor día hasta 40 % del total. Meses DESC remuestreados, sólo con cierres diarios; con «efecto REP» se baja la media de cada operación a la medida en REP.

| Riesgo por operación (stop) | Pasa, efecto DESC | Pasa, efecto REP | Pasa, sin ventaja | Ruedas hasta pasar (efecto REP) |
|---|---|---|---|---|
| 0,5 % | 91 % | 48 % | 16 % | 152 |
| 0,75 % | 91 % | 52 % | 21 % | 102 |
| 1 % | 83 % | 48 % | 22 % | 68 |

Con el efecto de REP es una moneda al aire y tarda meses: sola no sirve para cobrar rápido.
