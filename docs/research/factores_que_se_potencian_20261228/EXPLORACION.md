# Qué factores se potencian, y qué tiene una regla que después se repite (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado; REP, HOLDOUT y último holdout sin leer. Plan escrito antes en `IDEAS.md`.

Frecuencia: la pista nueva opera unos 2 días por mes, en promedio 2,8 índices por día.
Lectura en dos preguntas: Pregunta 1, casi nada de lo cruzado paga el costo; una pista sí, +0,088 ATR neto (t 2,45). Pregunta 2, los factores se potencian de verdad cuando se los mide en todos los mercados a la vez; mirando mercado por mercado, lo que aparece es azar.

**Cuánto se miró:** 13.559 pares de estados del cerebro en 485 estrategias; unas 40.000 reglas de una a tres condiciones en 16 futuros por corte de años; 1.240 pares con nombre; 28 variantes de la pista. Control de futuro: 2.400 datos y 66 señales, ninguno cambia.

## 1. ¿Los factores se potencian?
| Dónde | Lo aprendido en unos años anticipa los otros | Azar, 95 % |
|---|---:|---:|
| Cerebro, pares de estados del día, índices | +0,013 | +0,008 |
| Cerebro, pares, resto de los mercados | −0,010 | +0,009 |
| Condición sola, promedio de mercados y horas | **+0,40** | +0,25 |
| Potencia del par, promedio de mercados y horas | **+0,19** | +0,15 |
| Potencia del par, casilla por casilla | +0,03 | +0,05 |

- Los estados del día anterior se suman, casi no se potencian. Dentro del día sí, al límite de lo que da el azar (95 %).
- Las parejas que más se repiten llevan **miedo (VIX en su tercio alto)**. Con miedo y volumen o rango de hoy altos, lo de ayer se devuelve: en índices 0,079 bruto a las 12:00 y +0,045 neto (t 1,6). Cada una sola no hace nada.
- Ningún par le gana al mejor de 390 a 426 por azar. El más cerca tiene p 0,095, y es la pista de abajo.

## 2. La pista: con miedo, los bonos mandan
**Regla:** VIX de la víspera en el tercio alto de su año. A las 10:00, los bonos (ZN) se movieron más de 0,2 ATR desde el cierre de ayer **para el mismo lado que se movió el índice ayer** (más de 0,25 ATR). Se opera el índice al revés hasta las 15:55, stop 1 ATR.
**Por qué:** con miedo la plata va de acciones a bonos. Si ayer el índice subió y hoy también suben los bonos, la suba no tiene quién la siga pagando.

| Qué se usa | Neto (ATR) | t |
|---|---:|---:|
| **Los dos juntos, con miedo** | **+0,088** | **2,45** |
| Sólo contra los bonos, con miedo | +0,033 | 1,4 |
| Sólo contra lo de ayer, con miedo | 0,000 | 0,0 |
| Bonos y ayer opuestos, con miedo | −0,024 | −0,6 |
| Los dos juntos, sin miedo | −0,066 | −2,5 |

A favor: bruto 0,114 contra costo 0,026; gana en los cuatro índices, a las siete horas probadas (de +0,038 a +0,088), en pares y en impares (+0,077 y +0,107), antes y desde 2020 (+0,062 y +0,126), comprando y vendiendo (+0,119 y +0,050). Más miedo, más gana: +0,054, +0,084, +0,088, +0,121 y +0,139 con VIX sobre 0,5, 0,6, 0,67, 0,75 y 0,8. Con bonos de otra fecha la iguala 0 de 120. Gana en 15 de 21 años, y en 7 de los 8 desde 2019 (sin 2020 queda +0,073). Correlación con T, R, Z y ORB_NQ de −0,01 a 0,06.

En contra:
- **Salió de una búsqueda:** p 0,095 contra el mejor par al azar en índices, y son tres grupos mirados. Las 10:00 fue la mejor de siete horas; el promedio de las siete es +0,058.
- Con oro o euro en vez de bonos no funciona (+0,009 y −0,023); con ZB, +0,036. Sin los 5 mejores días, +0,047.
- En los días en que no opera PÁNICO queda +0,027: parte es la misma apuesta.
- En la cuenta prop, si conserva 30 %, **no sirve sola ni al lado de ORB_NQ**: opera poco y se mueve mucho.
- Potencia: 81 % leyendo REP y HOLDOUT juntos si el efecto es entero, 42 % si queda la mitad.

## 3. ¿Qué anticipa que una regla se repita?
Se armaron todas las reglas en unos años y se miró qué quedaba en los otros.

| De dónde sale la regla | Conserva afuera | Azar, 95 % |
|---|---:|---:|
| Cruce de condiciones elegido por mercado y hora, t > 2 y paga el costo | **5 %** | 10 % |
| Lo mismo con t mayor que 3 | 1 % | 12 % |
| Las otras clases de mercado van al revés | −6 % | |
| Las otras clases van para el mismo lado | 12 % | 12 % |
| Elegido con todos los mercados juntos a esa hora, t > 2 y paga | 19 % | 11 % |
| Elegido con todos los mercados juntos, t mayor que 3 | **34 %** | 16 % |
| Reglas reales con motivo, ya leídas en REP y HOLDOUT (28) | **30 %** | |

- **Los controles que usábamos para confiar no anticipan nada** en reglas genéricas: que gane en las dos mitades, que la hora vecina dé igual, que crezca con el tamaño, el bruto sobre costo. Elegir con un puntaje de nueve rasgos tampoco mejora. Si la idea es genérica, pulirla no la salva.
- **Lo que cambia la chance es de dónde nace la regla:** un motivo, o una conducta que se ve en todos los mercados a la vez.
- Aun las conductas generales con t mayor que 3 pierden después del costo (−0,016). Sirven como ladrillo, no solas.
- En las 20 reglas reales con operaciones guardadas, lo único que ordena un poco lo conservado es la parte de años ganadores (0,28); el t no (0,05). Por familia: fed 71 %, rupturas 65 %, opciones 59 %, caída en índices 21 %, metales y calendario cerca de cero.

## 4. Qué se cambió en el repo
El error: `explorar`, `en-cuenta` y `exige` suponían que cualquier regla conserva 30 %, también las que no tienen motivo. Ahora:
- La ficha lleva `motivo` (quién está obligado a operar). Sin él se descuenta al **5 %** medido, y casi siempre queda en NO antes de llegar a REP. `armar --motivo "…"` lo agrega; no cambia lo que se mide.
- `exige` usa 5 % si no se le dice la familia: responde EN VANO.
- Una prueba reproduce el error (`tests/propfirm/test_en_cuenta.py`).

**Orden para descubrir de acá en más:** (1) motivo escrito; (2) medir la conducta en todos los mercados a la vez y pedirle t mayor que 3, o que sea un hecho propio de una clase con su razón; (3) agregar una segunda condición sólo si sola no paga y junta potencia, y mostrar las cinco filas de la tabla de la sección 2; (4) elegir los mercados por costo, no por cuál ganó más.

## Error propio corregido en el camino
El primer control barajaba cada mercado por separado y hacía parecer que casi todo le ganaba al azar. Los mercados se mueven juntos: el sorteo tiene que dar vuelta el día entero en todos. Con ese control, la mitad de lo que parecía sólido se cayó. Los números de arriba usan el control corregido, salvo el cerebro (calendario corrido).

## Límites
- Los porcentajes del 5 % y del 30 % no son del todo comparables: el primero mezcla años dentro de DESC y el segundo es REP y HOLDOUT de reglas ya filtradas. La diferencia es grande igual.
- Escribir cualquier motivo sube el descuento a 30 %: depende de que el motivo sea cierto.

**Después de este informe (2026-12-28):** REP y HOLDOUT se leyeron una vez y la pista **falló** (−0,036 ATR, t −1,0): `../bonos_miedo_rep_holdout_20261228/RESULTADO.md`. El motivo de la sección 2 se escribió después de ver el número, así que correspondía descontarla al 5 %.

Rehacer: `matriz.py … armar`, después `general.py`, `cuales.py`, `repite.py`, `bonos_miedo.py`, `cuenta.py`, `cerebro_pares.py`, `mecanismo.py`, `control.py`.
