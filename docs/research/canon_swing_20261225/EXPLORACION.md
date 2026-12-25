# Vías para operar swing: qué cuenta, cuántas y con qué riesgo

Estado: EXPLORACIÓN, sólo DESC, 25-dic-2026. Nada confirmado. Se miraron 5.504 combinaciones de rotación (40 de FTMO Instant se quitaron de la tabla porque el modelo no la representa), 96 de capital propio y 4 pesos para calibrar T+R+Z.
## 1. Recomendación
> **Corregida el mismo día** (`docs/cartera/CUENTAS_Y_ROTACION.md`): RUPTURA_NY no se repitió en 2013–2019. Lo que queda es COMBO sola al 12 % de volatilidad.
1. **Las swing de índices (IBS_US2, PÁNICO) van con capital propio, no en pruebas.** A mitad de ventaja, PÁNICO+IBS en FTMO pierde plata a 24 meses en 8 de cada 10 casos. Aun con toda la ventaja medida pierde en 56 %.
2. **La cripto sí entra en HyroTrader: una sola cuenta, un paso, 15 % de volatilidad anual.** COMBO sola es la única confirmada. Con RUPTURA_NY rinde casi el doble, pero ese agregado es una pista.
3. **T+R+Z en FTMO es lo que más daría, pero todavía no se compra:** el robot de MT5 no se comparó en demo. Es intradía y el repo espera en vivo bastante menos que la mitad de lo medido.
4. **Regla de compra y retiro:** empezar con una cuenta, sumar otra por cada cobro (hasta 3), reponer enseguida la que se quema y retirar con 1 % de ganancia.
5. **TEMPORADA_INTL4 no va en ningún CFD.**

**Aviso:** el modelo da ganancia media aun SIN ventaja (sección 4). Esa parte sale de la forma de las reglas y depende de que la firma pague siempre. No es una ventaja propia.
## 2. Planes por bolsillo (USD, 24 meses, caminos nuevos)
«Pierde» es la probabilidad de terminar con menos plata que al empezar.

| Bolsillo | Plan | Mitad: medio / mediano | Pierde | Tres décimos: mediano | Cero: medio / mediano | Pierde a cero | Primer cobro |
|---:|---|---:|---:|---:|---:|---:|---:|
| 200 | COMBO en Hyro Core 10K (39 USD), 10 % de volatilidad | 590 / 399 | 0,26 | 138 | 173 / −39 | 0,53 | 9 meses |
| 500 | COMBO+RUPTURA en Hyro un paso 10K (129) | 1.578 / 1.466 | 0,11 | 835 | 323 / 39 | 0,49 | 6 |
| 1.000 | Igual, 25K (299) | 3.981 / 3.706 | 0,11 | 2.127 | 871 / 176 | 0,47 | 6 |
| 2.500 | Igual, 50K (499) | 8.240 / 7.582 | 0,06 | 4.494 | 2.046 / 926 | 0,41 | 6,5 |
| 5.000 | Igual, 100K (749) | 16.856 / 15.414 | 0,06 | 9.672 | 4.871 / 2.699 | 0,37 | 6,5 |

Con COMBO sola (la confirmada), en los mismos planes de un paso: medio 823, 2.116, 4.849 y 10.415; pierde 0,32, 0,31, 0,22 y 0,19.

T+R+Z en FTMO un paso, 0,75 % por operación, de 1 a 3 cuentas (**sólo después de la demo**):

| Bolsillo | Cuentas de | Mitad: medio / mediano | Pierde | Tres décimos: mediano | Cero: mediano | Pierde a cero |
|---:|---|---:|---:|---:|---:|---:|
| 200 (una sola) | 10K | 1.728 / 1.547 | 0,18 | 498 | −185 | 0,67 |
| 500 | 10K | 3.253 / 2.099 | 0,13 | 522 | −245 | 0,61 |
| 1.000 | 25K | 8.119 / 5.236 | 0,13 | 1.299 | −698 | 0,64 |
| 2.500 | 50K | 16.782 / 11.305 | 0,10 | 3.060 | −746 | 0,56 |
| 5.000 | 100K | 34.508 / 23.844 | 0,08 | 7.162 | −225 | 0,50 |
- **Desde 10.000 USD** se topa el límite de las firmas (400K en FTMO, 200K fondeadas en Hyro). Pasar de 3 a 4 cuentas de 100K no mejora la mediana. Lo que cambia es que el resto ya alcanza para IBS con micros (unos 9.100 USD) o PÁNICO en Dow y Russell (unos 10.000).
- A 12 meses pierde entre 3 y 4 de cada 10 aun a mitad de ventaja: hay que poder esperar.
## 3. ¿Cuánto conviene quemar?
T+R+Z en FTMO dos pasos 10K, 1.000 USD de bolsillo, 3 cuentas, mitad de ventaja:

| Riesgo por operación | Quemadas en 24 meses | Medio | Mediano | Pierde | Medio a cero |
|---:|---:|---:|---:|---:|---:|
| 0,4 % | 0,2 | 1.030 | 403 | 0,44 | −314 |
| 0,75 % | 2,7 | 4.130 | 3.508 | 0,15 | 342 |
| 1,25 % | 9,4 | 7.746 | 7.173 | 0,16 | 1.391 |
| 2 % | 21 | 11.057 | 9.836 | 0,30 | 2.041 |
- **Ir demasiado despacio también pierde:** con 0,4 % casi no se quema nada, pero no se cobra a tiempo.
- El punto sano es **quemar unas 3 a 6 cuentas en dos años, sumando las tres** (0,75 a 1 %). Más arriba la media sube, pero buena parte también aparece sin ventaja, y FTMO prohíbe el tamaño excesivo.
- **Diez cuentas juntas con 1.000 USD es peor:** a 1 % pierde en 47 % de los casos contra 14 % con tres. Son la misma apuesta repetida y se acaba la plata para reponer.
- **En Hyro el techo está en 15 % de volatilidad** (cuenta 10K, 1.000 USD): 893 al 10 %, 1.556 al 15 %, 1.496 al 20 %, 1.059 al 25 % y −536 al 40 %.

Qué regla importa y cuál no (768 combinaciones):

| Decisión | Efecto |
|---|---|
| Sumar una cuenta por cobro en vez de todas juntas | Baja la chance de perder (con 1.000 USD, 0,22 a 0,13) y resta 23 a 32 % de media; con PÁNICO+IBS en cuentas de 10K no bajó |
| Reponer enseguida contra esperar un mes | 0 a +18 % |
| Reinvertir lo cobrado contra guardarlo | 0 a +18 % y hasta 4 puntos más de chance de perder |
| Retirar con 1 % contra 5 % | FTMO: 1 a 9 %. Hyro: 1 % rinde 13 a 30 % más; lo que pasa de 5 % no se paga |
| Escalonar las compras cuatro semanas, o tope de una por mes | Casi nada |
## 4. Golpes (mitad de ventaja, 24 meses, neto medio)
| Plan | Base | 3 meses flojos | Niega 1 de 5 | Cierra al mes 9 | Los tres | Sin ventaja |
|---|---:|---:|---:|---:|---:|---:|
| COMBO+RUPTURA, 500 | 1.578 | 1.490 | 1.219 | 352 | 178 | 323 |
| T+R+Z, 500 | 3.253 | 3.006 | 2.356 | 288 | 129 | 308 |
| COMBO+RUPTURA, 5.000 | 16.856 | 16.138 | 13.211 | 4.071 | 2.404 | 4.871 |
- **El peor golpe es que cierre la firma,** no que baje la ventaja unos meses. Con los tres juntos, T+R+Z termina perdiendo en 6 de cada 10 casos. Por eso conviene no tener todo en una sola firma. No lo simulé con billetera común.
## 5. La misma plata en cuentas o propia (24 meses, mitad de ventaja)
| Caso | Todo cuentas | Mitad y mitad | Todo propio (15 % de volatilidad) |
|---|---:|---:|---:|
| COMBO+RUPTURA, 500 | 1.544 (pierde 0,12) | 1.188 (0,37) | 163 (0,12) |
| COMBO+RUPTURA, 5.000 | 16.589 (0,07) | 17.049 (0,10) | 1.635 (0,12) |
| COMBO sola, 1.000 | 2.294 (0,29) | 1.463 (0,56) | 260 (0,22) |
| PÁNICO+IBS, 500 | −130 (0,78) | −31 (0,83) | 59 (0,28) |
- En cripto, las cuentas rinden unas 10 veces más por dólar. Lo que se arriesga es la cuota entera; en lo propio se pierde una parte. Con poca plata la mitad y mitad es peor: no queda para reponer. Con 5.000 da lo mismo y reparte el riesgo de la firma.
- Sin ventaja, lo propio queda en cero. En propio no conté los mínimos de contrato (ver `MINIMOS.csv`) ni el interés del efectivo.
- Propio al 15 %, mitad de ventaja, por dólar a 24 meses: C2R1 +33 %, COMBO +27 %, Núcleo 3P +17 %, PÁNICO +14 %, IBS +9 %.
## 6. Capital ajeno
| Vía | Qué pide | Qué paga | Lectura |
|---|---|---|---|
| Darwinex Zero | 50 USD por mes (56 futuros) | 15 % de la ganancia sobre 30.000 a 375.000 EUR asignados | Sin regla que queme la cuenta. Con 30.000 EUR al 10 % anual son 450 EUR contra unos 600 USD de cuota: es para hacer historial, no para vivir |
| Operador líder en Bybit | 100 USDT | 10 %, hasta 15 % | Suma sobre COMBO propia, acepta robot |
| Operador líder en Binance | 500 USDT | 10 % público, hasta 30 % privado | Igual; no está en todos los países |
| Bóveda Hyperliquid | 10.000 USDC que no vuelven | 10 % | Descartada: hacen falta 100.000 de ganancia ajena para empatar |
| Bóveda Lighter | Permiso previo | 10 a 30 % | Preguntar cuando haya historial |
| MQL5 / Collective2 | Cuenta real / alta | 80 % / 50 % del abono | Después de 6 a 12 meses reales |

Impuestos: consultar con un profesional los cobros de firmas del exterior, cripto, ETF y futuros de EE. UU.
## 7. Qué cambió respecto del catálogo viejo
| Dato | Antes | Hoy |
|---|---|---|
| FTMO un paso 100K | 580 USD sin verificar | 499 EUR (oferta 399) |
| FTMO dos pasos 100K | 580 USD | 540 EUR (oferta 439) |
| FTMO Standard | «no deja dormir» | Fondeada: noche de semana en índices sí, fin de semana no |
| Swap US30 | −6,44 puntos (16-dic) | −12,68: IBS en CFD baja de 0,49 a 0,43 de Sharpe diario |
| PÁNICO en CFD | «paga swap» | No paga: de 18:05 a 15:55 no cruza el cambio de día |
| Hyro, varias cuentas | sin regla | Repetir operaciones entre cuentas propias está prohibido |
| Hyro, retiro | desde 5 % | Desde 25 USD; tope 5 % y el exceso se pierde |

Propongo para `cuentas_saldo_fijo.json`: precios de FTMO, `retiro_min` de Hyro a 1 % y los topes por persona. No toqué `config/`.
## 8. Descartadas, una línea cada una
- **FTMO Instant:** 30 centavos por dólar de colchón contra 5; no simulada.
- **FTMO Swing países seleccionados (3 %):** alcanza para T+R+Z; hunde a IBS y PÁNICO.
- **The5ers y FundedNext CFD:** parecidas o algo mejores que FTMO en el modelo (25K), pero sus precios son de terceros, cobran 3,5 % por retiro y FundedNext prohíbe robots desde 50K.
- **Breakout:** 12 % anual por mantener, 4 pb por lado y no dice si acepta robots.
- **Phidias Premium y The5ers Futures Swing:** dejan dormir, pero prohíben robots.
- **DayTraders:** su ayuda y sus términos se contradicen sobre dormir posición. **FTMO Futures:** fuentes contradictorias; manda «plano 16:10 ET».
- **PropEd Capital:** promete noche y robots en futuros; falta leer pérdida, objetivo y pagos.
## 9. Cláusulas que rozan estos planes
- FTMO desaprueba **comprar muchas cuentas y quemarlas** y subir mucho el tamaño. Tres cuentas y recompra moderada es lo máximo que propongo.
- Hyro: nunca dos cuentas con COMBO. Fondeada: nocional hasta 2x, monedas chicas hasta 5 % cada una. Con ese tope el Sharpe de COMBO baja de 1,46 a 1,41; **la simulación usa la versión sin tope**. FTMO Standard: no abrir en las 2 h previas a un cierre largo.
## 10. Cómo se hizo y límites
- **Reproducción antes de medir:** COMBO en Hyro da 0,503 y 2.613, idéntico a lo publicado. T+R+Z en FTMO da 0,29, 0,56 y 0,72 contra 0,29, 0,55 y 0,72.
- La rotación usa `cuenta.py` como árbitro de cada cuenta: 180 caminos encadenados dan 0,00 USD de diferencia contra la corrida larga (`rotacion.py`).
- T+R+Z usa resultados diarios de NQ, no de US100, con R y Z a mitad de peso. Ese peso se eligió entre cuatro para igualar lo publicado, y el peor mínimo del día es aproximado.
- Se eligió con la mitad de los caminos y se informa con caminos nuevos. Los caminos salen de los mismos días DESC: no es prueba fuera de muestra.
- El Sharpe diario de PÁNICO+IBS es 0,84; el mensual publicado, 1,26. Con bloques de 10 días manda el diario, que es más duro. EUR/USD 1,17 es un supuesto. No conté atrasos de pago mayores a 3 días hábiles ni la cuota de 3,5 % en FTMO (no cobra).
- `cuenta.py` no tiene riesgo según distancia al piso: el repo ya midió +21 a +27 % con ventaja y nada sin ella. La residencia no está en el repo: revisar `paises_excluidos` en `CANON.json`.
## 11. Sigue
1. Prueba gratis de Hyro con COMBO y comparar fricción real.
2. Demo de FTMO con el robot T+R+Z contra Python; medir el spread de US30 y US2000 a las 18:05.
3. IBS_US2: corregir la boleta (rango 09:30 a 15:55) antes de poner plata propia.
