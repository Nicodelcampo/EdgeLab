# Modelo oculto de Markov: qué había en el repo y qué da bien usado

Estado: EXPLORACION, sólo DESC. Nada nominado.
Frecuencia: ninguna regla queda para operar.
Lectura en dos preguntas: ¿gana neto? No. ¿De dónde sale lo que sirve? De la volatilidad y el miedo, que ya se miden mejor sin el modelo.

**En una línea:** el programa que había estaba bien hecho pero mal aprovechado. Probado en serio, no anticipa para dónde va el precio en 14 a 16 futuros desde 2010, y para saber qué días convienen empata con una regresión simple o con el VIX.

## Qué había
| Uso anterior | ¿Bien hecho? | Límite |
|---|---|---|
| `edgelab/context/hmm3.py`, climas con libro de órdenes en GC, ES y NQ | Sí: sólo mira hacia atrás. Mi versión, escrita aparte, da la misma verosimilitud y el mismo estado en el 100 % de 20.000 datos simulados | 13 a 60 sesiones; ES falló por inestable y NQ cambió de proporciones en semanas. Sólo etiquetaba calma o volatilidad |
| EXP-007, freno diario de una regla sobre huecos (`corpus/ssrn/cerebro/LEDGER_EXPERIMENTOS.md`) | Sí, sin futuro | La regla que debía mejorar no tenía ventaja |
| Predecir dirección, o frenar estrategias que funcionan, con historia larga | **Nunca se había hecho** | |

## Qué da ahora
Todo aprende sólo con lo anterior a cada corte y mide lo siguiente. Ganancias en rangos medios (ATR; en F, rango medio de 08:00 a 15:55).

| Prueba | Resultado | Comparación | Veredicto |
|---|---|---|---|
| A. Rango de mañana | explica 13 a 19 % | regresión con 1, 5 y 20 días: 31 %; las dos juntas: 31 a 32 % | no agrega |
| B. Dirección diaria (18 variantes) | neto entre −0,012 y +0,003; el mejor t neto 0,3 | estar comprado o correr los estados en el calendario da lo mismo | muerta |
| C. Velas de 15 minutos (6 variantes, 16 mercados) | bruto +0,0002 a +0,007 contra un costo de 0,04 | placebo hasta +0,007 | muerta |
| D. Freno de 472 estrategias, sólo con el precio del S&P | 3 estados: correlación 0,34 con años no vistos; 4 estados: 0,03 | volatilidad simple 0,23; VIX suelto 0,51 | sabe algo, menos que el VIX, y cambia mucho con la cantidad de estados |
| E. Freno con miedo, crédito y tendencia juntos (8 variantes, estrategias de índices) | días buenos menos malos: 0,056 a 0,092 desvíos | regresión 0,066 y 0,084; VIX en tercios 0,063; azar 0,03 | real, pero es lo ya conocido |
| F. Flujo de órdenes por minuto (8 mercados, unas 70 sesiones medidas) | bruto hasta +0,007 | costo medio 0,05 a 0,07; una regresión con las mismas medidas da igual o más | muerta por costo |

## Errores propios encontrados en el camino
- En la primera corrida de A, feriados sin rango entraban como un estado y hundían a todos los modelos: corregido, y B y A vueltas a medir.
- En la primera de F el costo de las divisas salía 0: los precios del archivo están en ticks. Esa corrida mostraba 7 de 8 mercados a favor (t 2,5); con más tramos de prueba y el costo bien, 5 de 8 y t 1,5.

## Variantes miradas
18 de B, 6 de C, 3 de D, 8 de E y 6 de F en la primera vuelta; en la segunda de F, 24 con flujo, 12 sin flujo y 12 de regresión. Más las versiones sin modelo.

## Qué queda
- **No repetir** el modelo sobre precio, volumen, miedo o flujo por minuto para elegir dirección.
- Si alguna vez hace falta un número de «qué días convienen», alcanza con el VIX o la regresión: son más simples y no dependen de cuántos estados se elijan.
- Que Renaissance lo haya usado no dice que alcance solo: entonces había otras ventajas, otros costos y miles de operaciones por día.

Rehacer: `hmm.py` (controles), `diario.py MATRICES` (A, B, D), `intradia.py MATRICES` (C), `conjunto.py` (E), `flujo.py` (F). Las matrices las arma `../momentum_con_motivo_20261226/base.py`.
