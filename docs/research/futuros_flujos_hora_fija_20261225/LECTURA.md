# Flujos obligados a hora fija en futuros y divisas: lista cerrada antes de medir
Estado: EXPLORACION, sólo días DESC.
Carril EXPLORAR, sólo días DESC. Escrito el 2026-12-25 antes de cualquier resultado propio. Agente 3 de la noche.
## Lo que ya estaba medido (no se repite)
- `F-FLUJOS-HORA-FIJA-NO` (1.179 mediciones): rebote o continuación en liquidaciones de CL, NG, GC, SI, HG, ZN y ZB, ETF apalancados en energía y metales, fix de Londres y del oro, Platts, EIA y API.
- `cien_ideas_20261222`, ideas 23 a 40: volver del empuje previo en Londres, BCE, Tokio, oro, plata, corte de opciones y liquidaciones; días 5 a 9 de los fondos de materias primas. Todas negativas netas.
- `F-GOTOBI-USDJPY-BID-ASK`: 0,003 R desde 2022. `F-FF1-LETF-CIERRE`: el cierre sigue al día, pero gana menos que el costo.
- Casi todo eso preguntaba si se devuelve el empuje previo. Falta medir la **dirección fija** (el dólar sube antes del fix y baja después) y la **duración de fin de mes a la hora del índice**.
## Lo leído y lo que se toma
- Krohn, Mueller y Whelan (J. of Finance 2024): el dólar sube de 02:00 a 08:15 NY (BCE) y de 17:00 a 20:55 (Tokio), y baja después de Londres. Unos 5 a 6 % anual por tramo; dicen que el costo se come casi todo.
- Melvin y Prins (2015): si las acciones de un país subieron en el mes, su moneda cae en la hora previa al fix de fin de mes; la vuelta es el doble que en un día común.
- Soebhag y otros (2026, sólo resumen): fin de mes alarga la duración de los índices de bonos; el bono sube hasta la foto del índice y después devuelve una parte.
- Fed de Nueva York (sept. 2026): Bloomberg pasó la foto de 15:00 a 16:00 el 14-ene-2021; en fin de mes, más de un cuarto del volumen se opera de 15:45 a 16:15.
- Harvey y otros (2025), rebalanceo 60/40: ya medido en el repo (`rebalanceo_60_40_20261221`), no se repite.
## Datos
- Futuros `data/m1nt8` (etiqueta = inicio de vela), sin sesiones con empalme. Spot de histdata.com (EST fija), bajado sólo en días DESC.
- Elegir: años impares. Probar una sola vez: años pares, más 2000-2005 en los pares de histdata.
- Fin de mes en divisas ya nació en DESC con 6E y 6B (2008+) y EUR, GBP, AUD, NZD, CAD y CHF (2016+). Prueba válida: SEK y NOK todos los años, y todos los pares antes de 2008, más AUD, NZD, CAD y CHF 2008-2015. EURGBP, sin dólar, no sirve para esta señal.
## Familias (cerrada)

| # | Quién tiene que operar | Regla | Variantes |
|---|---|---|---|
| 1 | Fondos que ajustan la cobertura cambiaria al fix de fin de mes | congelada: último hábil, vender dólares si las acciones subieron más de 1 rango; 18:05 a 11:00 NY. Vuelta 11:00 a 15:55. Atraso de 1 y 5 min. Después, trimestre contra no trimestre | 8 |
| 2 | Bancos que cubren los fix de Tokio, BCE y Londres | vender la divisa 02:00-08:15 y comprarla 11:00-16:55; yen antes y después de Tokio | 8 |
| 3 | Mismo ajuste, los demás días | movimiento de ayer de ES: vender dólares hacia el fix si subió | 6 |
| 4 | Productores y joyeros en la subasta del oro | vender antes de las 15:00 de Londres, comprar después; igual 10:30, y Shanghái | 8 |
| 5 | Fondos indexados que compran duración el último día hábil | comprar ZN y ZB hasta la foto (15:00; 16:00 desde 14-ene-2021), vender después; meses de refinanciación aparte | 10 |
| 6 | ETF apalancados, lado corto | día de −0,5, −1 o −1,5 rangos: vender índices 15:30 o 15:00 a 15:59 | 6 |
| 7 | Materias primas en la semana del pase de contrato (hábiles 5 a 9) | vender hacia la liquidación y comprar después | 6 |
| 8 | Bolsa europea sobre su moneda | vender EUR y GBP en horario europeo (09:00 a 17:30 de Fráncfort) y comprar después | 4 |
Placebo: misma operación en los otros días (si depende de fecha) o con el lado opuesto y a horas corridas (si es diaria). Agrupado por día. Pista = neto > 0 en elección y en prueba, le gana al placebo en las dos, sin depender de 10 días ni de un mercado, y aguanta un minuto.
## Nominadas después de la elección (años impares) y antes de abrir la reserva
Miradas hasta acá: 54 variantes de las familias 2 a 8, 40 filtros de la vuelta 2 y 4 vecinas de la canasta. La familia 1 no se eligió acá.
1. **Fin de mes en divisas**, congelada como nació. Prueba: SEK y NOK, y los años sin usar de los demás pares.
2. **W con costo bajo** (Krohn y otros más un filtro de costo): 6E, 6B y GC; vender la divisa de 08:00 de Fráncfort al fix del BCE y comprarla hasta 16:50 NY; oro, vender de 13:00 a 15:00 de Londres y comprar de 15:05 hasta 16:50 NY. Sólo si el costo previsto es menor que 0,025 ATR. Prueba: años pares una sola vez. En impares: neto +0,030 ATR por pata, t 3,0. Prueba de afuera: los mismos tramos en AUD, NZD, CAD, CHF, SEK y NOK, con rango medio mayor que 0,7 % del precio (lo que equivale en 6E a ese costo), en bruto contra 0,025.
3. **Índices, lado corto**: caída mayor que 1,5 rangos a las 15:00, vender hasta 15:59 en ES, NQ, YM y RTY. En impares: neto +0,051, t 0,9, 42 días. Prueba: años pares.
La duración de fin de mes en bonos tiene el bruto esperado (+0,079 ATR en la hora previa a la foto, t 2,4, contra 0,014 los otros días) pero cuesta 0,082: no se nomina.
## Segunda lista cerrada (escrita con las tres pruebas ya leídas; mismas reglas: impares eligen, pares prueban)

| # | Quién tiene que operar | Regla | Variantes |
|---|---|---|---|
| 9 | Cobertura cambiaria fuera de fin de mes, sólo tras golpes grandes | ES de ayer más de 1 o 1,5 rangos, o de 5 días más de 2 o 3: vender dólares hacia Londres si subió (18:05 u 08:00) | 8 |
| 10 | Quien no puede dormir el fin de semana con posición | viernes, contra lo movido en la semana, desde 09:00, 11:00 o 14:00 hasta 16:50, si la semana movió más de 1 rango | 9 |
| 11 | Cuentas de fondeo y minoristas que deben quedar planos | a favor de lo movido en el día, 16:00 a 16:50, si pasó de 0,5 o 1 rango | 6 |
| 12 | Carteras de pesos fijos | último hábil, vender lo que subió más de 1 o 2 rangos en el mes: oro, plata, cobre, crudo, gas, índices; 18:05 u 09:30 a 15:55 | 8 |
Nominadas de la segunda lista antes de abrir los pares: (9) ES de 5 días más de 3 rangos, vender dólares 08:00 a Londres (impares: neto +0,052, t 1,2, 6 de 6 mercados); (12) último hábil contra el mes más de 2 rangos en índices, 09:30 a 15:55 (impares: neto +0,115, t 1,2, 4 de 4). Las familias 10 y 11 se cierran.
Yen (las dos filas de la familia 2 que esperaban datos, con 4 filtros y 2 ventanas más, 16 miradas en impares 2000-2019): **vender USDJPY (comprar 6J) del fix de Tokio, 09:55, hasta las 02:00 NY** da bruto +0,036 ATR, t 4,9; con rango medio mayor que 0,9 % del precio, neto +0,034, t 2,9. Nominada antes de abrir los pares: esa regla con ese filtro. Descriptivo: sin filtro y sólo días de pago. Prueba aparte: 2021-2026 (años impares y pares, sin bajar todavía) y EURJPY para saber si es el yen o el dólar.
Resultado de los pares: la nominada queda en +0,013 (t 1,0). La fila descriptiva de **días de pago** (5, 10, 15, 20, 25 y último, o el viernes anterior) se repite: impares +0,030 (t 2,2), pares +0,032 (t 1,7). Se congela así para su única prueba en años que nadie miró en esta tanda, **2021-2026**: comprar 6J (vender USDJPY) a las 09:55 de Tokio y salir 02:00 NY en días de pago. Pasa si el neto es positivo y supera a los demás días.
Resultado en 2021-2025 de los días de pago: neto +0,004, no pasa. El 25 y el último, que en impares ya eran los dos mejores tipos de día de los seis, aguantan; se rematan en `yen4.py` a `yen6.py`, avisando que los pares ya se habían visto juntos.
## Segunda ronda: lista cerrada (escrita antes de medir, 2026-12-25 05:55 UTC)
Se busca algo de 6 o más operaciones por mes. **Años impares eligen; años pares prueban, una sola lectura.** En C y E hay además mercados guardados. Lo leído para esta ronda:
- **La deriva nocturna se está apagando.** El propio Banco de la Reserva de Nueva York (Liberty Street, julio de 2026, «The disappearing overnight drift») dice que cayó porque los cierres con desbalance extremo son hoy más raros. En el repo ya está cerrada con la condición «día en el tercio más bajo» (F-DERIVA-APERTURA-EUROPEA-APAGADA). Acá sólo vale lo distinto: desbalance EXTREMO del cierre, medido con volumen, y tenencia más larga por el mismo costo.
- **Volumen y seguimiento en futuros.** Jin y otros 2020 (cuatro futuros chinos, resumen): la primera media hora predice la última, más con volumen alto. Baltussen y otros 2021 (más de 60 futuros, resumen): el día predice la última media hora. Ninguno muestra el neto. En el repo, materias con volumen alto dan 0,043 bruto contra 0,038 de costo.
- **Misma media hora de días previos** (Heston y otros 2010): 3 pb por media hora en acciones; la esperanza en futuros es baja.

| | Regla | Mercados que eligen | Variantes |
|---|---|---|---|
| D | A las 10, 11, 12 y 13 NY: volumen desde 18:00 contra su media de 20 sesiones a esa hora. Seguir hasta 15:55 el movimiento (desde el cierre de ayer, desde 08:00, o ruptura del rango 08:00 a T−30). Elegir: el 1 de más volumen, los 2, todo mayor que 1,5, o mayor que 1,5 y movimiento mayor que 0,5 ATR | los 14 futuros | 48 |
| A | Volumen con signo 15:00 a 16:15 en el 20 % o 10 % más vendedor de 250 sesiones; día peor que −0,5 ATR; las dos; con VIX mayor que 20. Comprar 18:05 a 09:25, 18:05 a 03:30, 00:00 a 09:25, 01:00 a 03:30 | ES, NQ, YM, RTY (EMD guardado) | 20 |
| C | En su sesión local: salto de la noche (0,3 y 0,6 ATR) hasta el cierre; primera hora (0,2 y 0,4; sola y de acuerdo con el salto) hasta el cierre; última hora y media hora a favor del día (0,5 y 1); día siguiente a una caída (0,5 y 1) | DAX, CAC, Nikkei (FTSE y ASX guardados) | 12 |
| E | Orden límite a 0,1, 0,2 o 0,3 ATR del precio de 18:05 (vale hasta 20:00) o de 12:00 (hasta 13:30); salida 20:00 u 02:00; 14:00 o 15:55. Llena sólo si el precio la atraviesa | 6E, 6B, GC, SI, HG (cinco pares al contado guardados) | 12 |
| F | Comprar 18:05 a 02:00, 20:00 a 03:00, 18:05 a 08:20; vender 03:00 a 08:20, 08:20 a 13:30, 10:00 a 13:30; siempre, con tendencia de 20 días a favor o en contra | GC y SI | 36 |
| G | Media de esa misma media hora (o de ese bloque: 18 a 02, 02 a 08, 08 a 12, 12 a 16:55) en 1, 5, 20 y 60 sesiones previas; comprar los 3 mejores y vender los 3 peores, o seguir el signo de cada uno | los 14 futuros | 16 |

B (Tokio diario) no se mide: el día de la semana, el signo previo y el rango ya se miraron en la primera ronda y el filtro falló en la reserva. Placebos: D, los mercados con volumen normal ese mismo día y hora, con el mismo movimiento; A, las demás noches; C y F, los demás días con el mismo horario; E, la misma orden en hora cargada (09:30) y entrar a mercado; G, señal corrida a otra hora. Todas con el signo contrario a la vista: una fila muy negativa también se cuenta. Costo: canónico en futuros; en índices CFD 1,25 veces su spread de esa hora más 0,6 pb.
### Nominadas de la segunda ronda (06:02 UTC, antes de abrir años pares y mercados guardados)
Miradas en impares: D 70, A 29, F 36, G 16, C 12, E 33: 196 variantes. F y G se cierran sin prueba (ninguna llega al costo ni en bruto). Van a la reserva cuatro, tal como están escritas acá:
1. **D, en juego a las 10:00.** Volumen desde 18:00 mayor que 1,25 veces lo normal, movimiento desde 08:00 mayor que 0,5 ATR, costo previsto menor que 0,04 ATR: seguir de 10:00 a 15:55. Impares: bruto +0,067, neto +0,040 (t 1,3), 7,7 por mes, placebo +0,021.
2. **A, cierre muy vendedor.** Volumen con signo 15:00 a 16:15 en el 20 % más bajo de 250 sesiones: comprar ES, NQ, YM y RTY de 18:30 a 09:25. Impares: neto +0,039 (t 2,4), 14,8 por mes; pero desde 2017 casi nada. Prueba también en EMD.
3. **E, límite nocturno.** Orden a 0,2 ATR del precio de 18:05, vale hasta 20:00, sale 02:00: 6E, 6B, GC, SI, HG. Impares: neto +0,036 (t 2,6), 11,9 por mes; viene de cobre y plata. Pasa sólo si no depende de un mercado.
4. **C, primera hora de acuerdo con el salto** (mayor que 0,2 ATR) hasta el cierre en DAX, CAC y Nikkei. Impares: neto +0,026 (t 0,9), casi todo DAX. Prueba también en FTSE y ASX, todos los años.
Pasa quien tenga neto positivo y mayor que su placebo, sin depender de 10 días ni de un mercado, y con un minuto de atraso.
