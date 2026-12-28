# Las reglas nocturnas, ¿mejor sólo en NQ? (2026-12-28)

Pedido de Nico: sí a medir si las reglas nocturnas que ya tenemos mejoran concentradas en NQ. Carril EXPLORAR, sólo DESC. Escrito y subido antes de medir.

**De dónde sale:** al desarmar O quedó en pie una pieza: de noche NQ les gana a ES e YM (`desarmar_o_20261228`). Motivo: las compras de fuera de horario se concentran en las tecnológicas grandes, que pesan el doble o más en NQ.

**Qué se mide:** las ocho reglas congeladas en `avisos_nocturnos_rep_holdout_20261227/FICHAS.json`, sin tocar sus señales. Para que la comparación sea del mercado y no de la señal, cada noche en que la regla avisa en un índice se compara **ese índice contra NQ la misma noche**, con las mismas horas: 18:05 a 3:00, a 9:30 y a 15:55. Neto de costo, en rangos medios.

**Control:** la misma resta en las noches sin aviso. Dice si concentrar en NQ mejora a la regla o si es sólo la ventaja general de la noche de NQ.

**Preguntas y vara**
1. Las ocho juntas, ¿ganan más en NQ que en ES, YM y RTY la misma noche? **Pasa** con t de 2,5 agrupado por noche y el mismo signo en las tres épocas (2006 a mayo de 2010, junio de 2010 a 2017, desde 2018), en la salida 9:30, que es la que decide. Las otras dos se informan.
2. ¿Cuántas de las ocho mejoran, una por una? Se esperan 6 o más si es general.
3. En la cuenta, al lado de ORB_NQ, un MNQ si avisa alguna, saliendo 3:00, 9:30 o 15:55; y uniendo los avisos con las noches de O, que son noches distintas (unas de miedo, las otras de calma). **Pasa** si con la mitad de la ventaja deja más de 686 USD y pierde menos de 38 % (ORB_NQ + O a 3:00).

**Contexto ya sabido:** en REP y HOLDOUT las ocho juntas ganaron +0,042 por operación, y con salida 15:55 en NQ la cuenta perdía 65 % de las veces. No se eligen reglas ni horas después de ver el resultado.
