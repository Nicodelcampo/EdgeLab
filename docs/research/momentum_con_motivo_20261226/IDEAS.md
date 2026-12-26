# Doce estrategias de momentum con motivo (escritas antes de medir)

El precio solo no alcanza (24 variantes lentas sin neto). Acá cada regla sigue un movimiento **porque** alguien queda obligado a seguir operando para ese lado.
El control es siempre el mismo movimiento **sin** el motivo: si rinden igual, el motivo no aporta nada.

Común a todas: sólo DESC; decide con velas cerradas y entra en la apertura del minuto siguiente; plana antes de las 16:00 NY; stop en rangos medios de 20 sesiones (ATR);
costo de `edgelab/costos.py` con el spread de cada hora; sin las sesiones de cambio de contrato.

| # | Nombre | Quién está obligado | Regla base | Control |
|---|---|---|---|---|
| 1 | CONTROL_VOL | Fondos con volatilidad objetivo: si sube la volatilidad venden exposición, si baja compran | Cambio de exposición 1/vol de ayer mayor a 1 desvío → a favor de ese flujo, 09:31–15:55, 4 índices | mismo lado, cambio chico |
| 2 | GIRO_TENDENCIA | Fondos de tendencia que dan vuelta la posición al cruzar sus medias | A las 11:00 el precio cruzó 2 o más de sus medias de 10, 20, 50, 100 y 200 → seguir a 15:55, 16 mercados | igual movimiento sin cruzar |
| 3 | CIERRE_APALANCADOS | ETF apalancados que rebalancean al cierre | Movimiento del día dividido el volumen habitual del final, tercil alto → seguir 15:30–15:59, 4 índices | tercil bajo |
| 4 | STOPS_VIEJOS | Stops juntados detrás de un extremo que nadie toca hace días | Primer cruce del extremo de 20 sesiones con 5 o más de antigüedad → seguir a 15:55, 16 mercados | extremo de ayer u hoy |
| 5 | SQUEEZE_COT | Especuladores muy cargados que cierran cuando el precio va en contra | Posición en el quintil extremo y el precio cruza el extremo de 5 sesiones contra ellos → seguir | el mismo cruce sin carga |
| 6 | MARGEN | Llamados de margen tras un golpe en materias primas | Ayer se movió más de 1,5 ATR → seguir 08:21–15:55 en CL NG GC SI HG | días normales |
| 7 | NOCHE_ATRAPADA | Los que compraron o vendieron de noche y quedan perdiendo | La noche corrió más de 0,3 ATR y en NY vuelve a cruzar el cierre anterior → contra la noche | noche chica |
| 8 | POST_VENCIMIENTO | Tras el vencimiento mensual, los creadores de mercado dejan de frenar el precio | Movimiento a las 10:30 mayor a 0,3 ATR → seguir a 15:55, sólo en las 4 sesiones siguientes al vencimiento | los demás días |
| 9 | COBERTURA_DIARIA | Fondos extranjeros con índices de EE. UU. que ajustan la cobertura en el fix de Londres | ES se movió fuerte desde el fix anterior → si subió, vender dólar 10:00–11:00 (6E, 6B, 6J) | ES quieto |
| 10 | ACUERDO_DE_CLASES | Fondos mixtos que achican todo junto | A las 10:00, bonos, yen, cobre y petróleo confirman al ES → seguir índices a 15:55 | igual movimiento del ES sin confirmación |
| 11 | RETROCESO_VWAP | Órdenes grandes partidas en el día que compran cuando vuelve al promedio | Tendencia firme a las 11:00, primer toque del VWAP → a favor, stop 0,3 ATR | toque sin tendencia |
| 12 | MARGEN_JAPON | Minoristas japoneses vendidos en yenes, cerrados a la fuerza en Tokio | El yen subió más de 1 ATR en la sesión → seguir 18:05–02:00 | el yen bajó (no obliga a nadie) |

## Con qué se juzga cada una
1. Primero la regla base sola. Después una grilla chica alrededor para ver si es meseta o pico; la regla base **no** se cambia por la mejor.
2. Pide: bruto mayor al costo, neto positivo en las dos mitades de años, gana al control, 200 o más días operados, y que la mayoría de las vecinas gane.
3. Se cuentan todas las celdas miradas. El promedio se agrupa por día, no por operación.
4. Lo que pase se compara con lo que ya tenemos (ORB, ruptura, PÁNICO, IBS) para saber si es otra apuesta.

# Segunda vuelta (escrita después de la primera y antes de medir ésta)

Aprendido en la primera: el momentum paga cuando es **fresco** (ayer no fue para el mismo lado) y se agota cuando ya corrió. «Fresco» queda fijo para todas:
el movimiento de ayer a favor no pasa de 0,3 ATR. Seis reglas muertas se reemplazan.

| # | Nombre | Combinación | Control |
|---|---|---|---|
| 1 | STOPS_FRESCOS | STOPS_VIEJOS (20 sesiones, antigüedad 5) + fresco | lo mismo, no fresco |
| 2 | ACUERDO_FRESCO | bonos, yen, cobre y petróleo confirman (2 netos), ES más de 0,4 ATR + fresco | no fresco |
| 3 | NOCHE_ATRAPADA_FRESCA | la noche (0,3 ATR) se da vuelta y cruza su apertura + fresco | no fresco |
| 4 | CIERRE_CONFIRMADO | flujo de apalancados desde 14:30 + los otros índices confirman + VIX alto | sin confirmación |
| 5 | COBERTURA_FRESCA | cobertura 08:00–11:00 + fresco | no fresco |
| 6 | SQUEEZE_FRESCO | especuladores cargados en contra, cruce del extremo de 20 + fresco | no fresco |
| 7 | ENVOLVENTE | ayer corrió 0,5 ATR para un lado y hoy cruza el extremo opuesto de ayer: los que entraron ayer quedan atrapados | mismo cruce sin movimiento ayer |
| 8 | IMAN_DE_STOPS | a menos de 0,3 ATR de un extremo intacto de 5 o más sesiones y en el extremo del día → entrar antes del cruce | sin extremo cerca |
| 9 | REBOTE_FALLIDO | ayer cayó fuerte, hoy abre comprando y pierde el mínimo de la primera media hora: salen los que compraron la caída | igual ruptura sin caída ayer |
| 10 | RUPTURA_FRESCA | ORB_NQ y RUPTURA_PREVIA que ya tenemos + fresco | no fresco |
| 11 | ATRAPADA_MATERIAS | la noche atrapada en metales, energía, bonos y divisas + fresco | no fresco |
| 12 | STOPS_VARIOS_DIAS | STOPS_FRESCOS sostenida 1, 2, 3 y 5 sesiones (swing) | extremo joven |

# Prueba en mercados que no eligieron nada (escrita antes de medir)

Reglas base de la segunda vuelta, sin tocar un número: STOPS_FRESCOS, IMAN_DE_STOPS, STOPS_VARIOS_DIAS y NOCHE_ATRAPADA_FRESCA en DAX, CAC, FTSE, Suiza, Australia y Nikkei
(con el reloj corrido para que su apertura caiga a las 09:30), y las tres primeras en AUDUSD, USDCHF y GBPUSD al contado, con reloj de Nueva York. NOCHE, ACUERDO y CIERRE además en EMD, que no se usó.
Se espera bruto positivo. Sólo DESC. Una lectura; lo que salga se escribe tal cual.

**Corrección, después de medir:** el DAX se leyó con el reloj corrido. Se rehízo sólo ese mercado, con la misma regla; van las dos lecturas en `EXPLORACION.md`.
