# Segunda medición de ideas que habían fallado o quedado sin evidencia

Estado: EXPLORACION_DESC. Sólo DESC A5; REP y HOLDOUT sin abrir. 47 variantes declaradas en `VARIANTES.md` (38 en índices, 9 en petróleo).
Pedido de Nico: volver a medir mejor lo que tenía potencial, porque la primera medición puede omitir cosas o tener sesgos.
Costo base canónico; pb = puntos básicos por operación; t agrupada por día.

| Idea | Qué se corrigió | Resultado neto | Decisión |
|---|---|---|---|
| Noche con volatilidad comprimida, 18:05–09:25, 4 índices | sin stop corto, en pb y no en R | 2018-26 +6,9 pb (t 1,8) contra +3,0 de todas las noches; diferencia +3,6 (t 0,9); 2022-26 +3,0 (t 0,6); 2020 da +41,6 | Mejora, no alcanza. Sigue sólo en papel |
| Extremo de ayer temprano o tardío | explicar un placebo de −11,5 pb | regla compuesta: 2018-21 +6,1; 2022-26 −1,5 | Cerrada |
| Salto sin noticia | sin stop pegado al salto | 8 de 8 en cero o negativas en 2018-26 | Cerrada |
| 17 señales intradía en una sola posición | un solo costo en vez de uno por señal | combinada ridge: 2018-21 +6,9 (t 2,2); 2022-26 −3,6 | Cerrada en esta forma |
| Lo mismo, aprendiendo de los últimos 3 años | llegar tarde a un cambio | 2022-26: tercio fuerte −4,6 a −17,9 pb | Cerrada |
| Petróleo: número de inventarios de la EIA | antes sólo se usó la hora | 0 de 9 con ganancia clara en 2022-26 | Cerrada en esta forma |

## Lo que se aprendió
- **Unir señales sí resuelve el costo** (tercio fuerte 2018-26: bruto +6,5 a +10,4 pb contra ≈ 2 de costo; p 0,005 contra señales corridas en las 4 horas), pero todo viene de 2018-21.
- **Qué se apagó:** la correlación con el resto del día pasó de +0,129 a +0,009 en el movimiento nocturno, de −0,114 a +0,008 en el día previo y de −0,084 a +0,030 en el IBS. Es descriptivo.
  Una regla intradía nueva apoyada en esas señales tiene que mostrar primero 2022-26.
- **Petróleo:** el precio reacciona al número en tres minutos (correlación −0,46 con la sorpresa total, t −11; dato y hora verificados) y después no continúa. Seguir el número pierde.

## Límites
- La vuelta de 3 años se declaró después de ver el resultado de la primera.
- Las señales se evaluaron a horas fijas, lineales y sin stop: no refuta reglas que entran en cualquier momento, como RQ5.
- Petróleo: sorpresa contra lo normal de la semana, no contra el consenso; serie actual, con posibles revisiones; entre 26 y 117 operaciones por celda en 2022-26, sin potencia para efectos chicos.
- Los scripts leen series intermedias fuera del repo (`E:/EdgeLab-turnos/flujo_20261222`).
