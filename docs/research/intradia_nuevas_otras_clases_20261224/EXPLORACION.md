# Intradía fuera de los índices de EE. UU.: el gas sigue mañana lo que hizo después de liquidar

Estado: EXPLORACION (sólo DESC; nada está confirmado).
Variantes: 120 en las tres tandas, unas 170 en la segunda vuelta y una malla de 2.430 celdas para el nulo de selección (se superponen en parte).
Unidad: ATR de 20 sesiones. Costos de `edgelab/costos.py`; cripto 12 pb ida y vuelta; índices de Asia y Europa, 1,25 veces su spread más 0,6 pb.

## Queda como pista: gas natural (NG)
Regla: si entre las 14:30 y las 16:55 NY el gas se movió más de 0,8 desvíos (60 sesiones previas), operar a favor desde las 18:30 hasta las 14:25 del día siguiente. Sesión contigua, sin empalme.

| Medición | Ops/mes | Bruto | Neto | t | Sharpe | Años + | Sin 3 mejores meses | 2008-17 / 2018+ | Pares / impares |
|---|---|---|---|---|---|---|---|---|---|
| Gas, panel de 5 min (753 ops) | 5,2 | 0,104 | 0,075 | 2,98 | 0,86 | 13/19 | 0,054 | 0,065 / 0,086 | 0,089 / 0,062 |
| Gas, rehecho desde el minuto crudo (886 ops) | 7,1 | 0,081 | 0,052 | 2,20 | 0,68 | 11/19 | | | |
| Gas, crudo, oro y plata juntos (2.787 ops) | 19,4 | 0,072 | 0,041 | 3,06 | 0,88 | 14/19 | 0,031 | 0,047 / 0,034 | 0,031 / 0,051 |

A favor
- La hora importa: los tramos de ayer entre 08:00 y 14:30 no anticipan nada. La información aparece en la primera media hora después de la liquidación (14:30-15:00: neto 0,070, t 2,8).
- Meseta: los 5 finales de señal × 4 combinaciones de entrada y salida dan neto positivo; umbrales de 0,6 a 1,6 también.
- Gana de los dos lados y se cobra de a poco durante la noche y la mañana. La señal de hace dos o tres días no sirve.
- En noviembre a marzo, 0,147; de abril a octubre, 0,030. Encaja con pronósticos del clima que salen a esa hora, pero esa causa no está probada: no se midió ningún pronóstico.
- En los otros tres mercados el bruto va en el mismo sentido (0,05 a 0,07). BTC y ETH también (idea 10), sin alcanzar.

En contra
- Contra el mejor resultado de los 9 mercados en 120 corrimientos de fechas, p 0,017. Eso no descuenta las otras ideas: con las 17 de la lista queda cerca de 0,25. **No pasa la corrección completa.**
- En cobre, bonos, euro y libra no hay nada. Oro y plata pierden netos desde 2018; sin el gas, la familia baja a 0,028 (t 1,7).
- Costo adverso: 0,059 (0,035 en la versión rehecha). El spread del gas se midió de día; el de las 18:30 no se midió. Entrando a las 08:00 queda 0,038 (t 1,8).
- 2014 aporta 13,9 de los 57 ATR acumulados. 2025 pierde.
- Tamaño: un ATR del contrato grande son unos 1.650 USD y la peor operación cerró en −2,4 ATR. Para una cuenta prop hace falta un contrato chico, con costo sin medir. Con stop de 1 ATR el neto pasa de 0,052 a 0,044.

## Segunda, sin frecuencia: ir contra el salto grande del domingo
Salto de reapertura mayor que 0,4 ATR, en contra desde el lunes 09:00 hasta 14:25, 9 mercados: 215 ops (1,5 por mes), neto 0,087, t 2,6, 14/19 años. Entrando a las 18:30 del domingo da 0,179 (t 2,75), con el spread de esa hora sin medir. El 44 % es gas (neto 0,094); los demás tienen entre 8 y 25 casos. F-GAP-DOMINGO-FX-ORO (0,15 ATR en 6E, 6B y GC) no encontró nada: el umbral de 0,4 se eligió acá. No llega a 4 operaciones por mes.

## Mecanismos mirados
| # | Quién está obligado y por qué se cobraría | Por qué no estaba hecho | Mejor neto | Lectura |
|---|---|---|---|---|
| 1 | Bono, euro y oro van juntos: carteras macro ajustan en tandas | sólo se había medido el bono solo tras las 08:30 | −0,015 | nada |
| 2 | Lo que un mercado hizo de más frente a los que lo explican | sólo se había medido plata/oro y euro/libra | −0,014 | bruto ≤ 0,020 |
| 3 | Movimiento con mucho o poco volumen real del futuro | antes, volumen ofrecido del CFD | −0,031 | nada |
| 4 | Salto del domingo: reapertura fina | faltaban energía, cobre y plata, y saltos grandes | ver arriba | poca frecuencia |
| 5 | Gas: pronósticos de la noche antes de que llegue la mesa de EE. UU. | sólo se había medido el inventario | −0,003 | nada |
| 6 | Golpe de la bolsa en la apertura: seguidores | sólo índices | −0,015 | nada |
| 7 | Movimiento posterior a la liquidación | sólo se había medido el rebote del mismo día | 0,075 | **pista en gas** |
| 8 | Día ya grande y en el extremo: gamma y stops | sin filtro de rango | −0,022 | bruto real (p 0,01), no paga |
| 9 | Cripto: la noche contra la rueda de EE. UU. | | 1 pb | nada |
| 10 | ETF de cripto cerrados (16-18 NY): ajustan al día siguiente | sólo se había medido la fijación | 43 pb, t 1,55; 7 sin los 3 mejores meses | débil |
| 11 | Reapertura del CME el domingo en BTC y ETH | sólo el hueco | 22 pb, t 0,3 | nada |
| 12 | Vencimiento semanal de Deribit (viernes 08:00 UTC, medido a las 04:00 NY) | | 32 pb, t 1,4; cambia de signo con el umbral | nada |
| 13 | ETH contra BTC | medido en otras monedas | −2 pb | bruto 10 pb, t 3,0, no paga |
| 14 | Cascada de liquidaciones en velas de 15 min | sólo en 1 h | 51 pb, t 1,4; 2 sin los 3 mejores meses | débil |
| 15 | ETF apalancados de Japón al cierre de Tokio | sólo EE. UU. | 1 pb | signo contrario al esperado |
| 16 | Vuelta del cierre de ayer en Japón, Australia, Francia y R. Unido | | 5 pb, t 0,6 | nada |
| 17 | Pausa de almuerzo de Tokio | | −2 pb | nada |

Descartados sin medir por antecedentes o por falta de datos: fijaciones de Londres y del oro, inventarios de crudo y gas, subastas del Tesoro, fin de mes en divisas y bonos, funding por hora, ventana Platts y roll de índices de materias primas (ya medidos y fallidos); BCE y Banco de Inglaterra (sin calendario en el repo, unas 2 fechas por mes); crudo contra dólar canadiense (sin serie local).

`edgelab matriz` antes de medir: en los 9 futuros ninguna de 267 casillas de sólo precio paga el costo. `edgelab movimiento`: en 18:30-14:25 el gas necesita 0,08 desvíos de bruto para dos costos.

## Fuentes
- Momentum del final del día en 60 futuros y cobertura de gamma: [Baltussen y otros, 2021](https://www3.nd.edu/~zda/intramom.pdf)
- Crudo, media hora del inventario y final del día: [Adelaida](https://digital.library.adelaide.edu.au/dspace/bitstream/2440/141224/2/hdl_141224.pdf)
- El gas reacciona al pronóstico y no a la temperatura observada: [Caselli, Gandolfi y otros](https://iris.unibocconi.it/retrieve/80f68941-b412-43f3-992a-2a2a701b0398/Caselli%20Gandolfi%20et%20al.pdf)
- Deriva antes del inventario de gas: [Reading](https://centaur.reading.ac.uk/90003/1/NG_paper_final_round.pdf)
- ETF apalancados en Tokio: [Benefits Canada](https://www.benefitscanada.com/?p=19638). Noche de BTC: [Quantpedia](https://quantpedia.com/how-to-profitably-trade-bitcoins-overnight-sessions/)
- Se leyeron los resúmenes que devolvió la búsqueda, no los trabajos completos.

## Qué sigue
1. Medir el spread del gas a las 18:30 y el costo del contrato chico. El bruto se agota con unos 10 a 12 ticks por ida y vuelta; hoy se suponen 3,5.
2. Probar la causa con las horas y los cambios de los pronósticos: si no explica los días de señal, es ruido de selección.
3. No gastar REP todavía: con Sharpe 0,7 y unos 37 meses, el t esperado es cercano a 1,2.

Reproducir: `panel.py <caché>`, `tanda1.py <caché>`, `tanda2_cripto.py <carpeta con velas de 15 min>`, `tanda3_indices.py`, `fondo7.py`, `fondo7b.py`, `fondo7c.py`, `familia.py` (todos con `<caché>`) y `verificar_gas.py NG`.
