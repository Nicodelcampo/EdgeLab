# ORB_NQ, T, Som, Franklin, RQ5 y ES5N: mejorarlas como grupo (2026-12-28)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC. El HOLDOUT de estas reglas ya se vio: nada de esto se puede confirmar ahí.

## Qué no se repite
- Salidas, entradas y parámetros de ORB_NQ, T, Som y Franklin: 3.555 variantes, ninguna aguanta (`optimizar_intradia_20261228`).
- Filtros sueltos, ticks, gamma, índice débil: probados y descartados.
- Usar una señal como filtro de otra entre Som, Franklin y RQ5: `confluencia_20261119`, no da neto. Dejó un dato útil: seis señales valen por unas dos.

## Qué falta y por qué puede servir
**A. RQ5 y ES5N con las pruebas de esta semana.** Nunca pasaron por ahí. Las corro en NQ y ES (RQ5) y en ES (ES5N, que en NQ ya falló), con su regla de fábrica y sin tocarla.
1. ¿Ganan netas desde 2018 y antes?
2. ¿Rinden más con 7 causas o más de 10? El corte es el que ya quedó fijado para T; no se busca otro.
3. Salidas y entradas, eligiendo con un año afuera (129 variantes por regla, las mismas de siempre).

**B. Una sola posición para todo el grupo.** Motivo: ORB_NQ, T, Som, Franklin y RQ5 leen lo mismo (quién empuja el día) a horas distintas. Operarlas por separado apila el mismo riesgo y paga cinco veces el costo; por eso, juntas, funden la cuenta.
- Regla: cada una vota su lado mientras está abierta. Un solo MNQ del lado que gana cuando la diferencia es de **2 votos o más**; se cierra al bajar de 2, y a más tardar 15:55. Cada cambio paga costo y se ejecuta en el minuto siguiente.
- Vecinas, sólo para ver si es un punto aislado: 1 y 3 votos.
- Qué tiene que pasar si el motivo es cierto: por minuto adentro, el precio avanza más con 2 votos o más que con 1.

**C. Lo que una regla le enseña a la que entra después** (ocho tablas: las cinco de NQ, más Franklin, RQ5 y ES5N en ES; sólo miran reglas de su mismo mercado):
1. *Ya falló hoy:* otra regla del mismo lado ya cerró perdiendo → no entrar. Motivo: el día ya mostró que no sigue.
2. *Acompañada:* otra regla abierta del mismo lado al entrar → mejor que sola. En T y ORB_NQ no se había medido.
3. *Contradicha:* otra regla entra del lado contrario → salir ahí. Motivo: cambió quién empuja.

## Con qué se decide (fijado ahora)
- **A.** Sirve la regla con neto t ≥ 2 desde 2018 y positivo antes. Las causas, si la diferencia tiene t ≥ 2 y p ≤ 0,05 contra repartir las etiquetas al azar dentro de cada año. Las salidas y entradas, si en el año afuera suman con t ≥ 2 y no restan antes de 2018.
- **B.** Sirve si con 2 votos el Sharpe desde 2018 supera al de la mejor regla sola y al de las cinco sumadas, también gana antes de 2018 y en la cuenta (Lucid Flex 50K, 12 meses, mitad de la ventaja) deja más y pierde menos seguido que ORB_NQ sola y que T sola. Aparte: la posición de grupo en lugar de T dentro de T+R+Z.
- **C.** Primero las ocho tablas juntas: t ≥ 2 desde 2018, mismo signo antes de 2018 y p ≤ 0,05 contra etiquetas repartidas al azar dentro del año. Si en conjunto no pasa, no se mira regla por regla para elegir.
- Todo en rangos medios de 20 días, neto, error agrupado por día.

## Lo que espero
RQ5 y ES5N, flojas: ya venían netas cerca de cero. La mejor chance es B, y más por bajar el riesgo que por ganar más.
