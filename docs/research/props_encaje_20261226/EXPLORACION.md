# EXPLORACIÓN — qué cuenta de fondeo aprovecha mejor una ventaja chica (2026-12-26)

Estado: EXPLORACION, sólo DESC. Nada confirmado.

## Respuesta
**Mirar primero Lucid Flex 50K, con límite diario y consistencia del 50 %, a 1 micro.** Con +0,045 ATR netos por operación deja +674 USD a 12 meses con unas 11 operaciones por mes y +1.566 con 21. Es la que menos veces pierde de todas las que comparé (0,41 y 0,29). No es la de media más alta con 21 operaciones: MFFU Builder da +1.731 contra +1.566, una diferencia chica para el error de cada número (±72 y ±63), y pierde más veces (0,40).

**Pero la ventaja chica no alcanza cómoda:** a mitad de ventaja, Lucid pierde en más de la mitad de los caminos (0,60 y 0,56). Sin ventaja pierde 0,77. Importa más tener más operaciones que cambiar de firma.

**Qué estructura ayuda:** 2.000 USD de pérdida máxima medida al cierre, pago único, sin colchón antes de cobrar y sin consistencia en la fondeada. **Qué la arruina:** pérdida máxima de 500 a 1.000 USD, colchón de 2.100, mensualidad y pasar a 2 micros.

## Números
Neto a 12 meses en USD (entre paréntesis, probabilidad de perder). Una cuenta a la vez, 500 USD de reserva, 1 micro de MNQ.

| Plan (precio usado) | 11 op/mes, +0,045 | 21 op/mes, +0,045 | 21 op/mes, mitad | 21 op/mes, sin ventaja |
|---|---:|---:|---:|---:|
| **Lucid Flex 50K, 50 %** (97,60) | **674 (0,41)** | **1.566 (0,29)** | **514 (0,56)** | −79 (0,78) |
| La misma, sin cupón (139,43) | 515 (0,52) | 1.084 (0,48) | 185 (0,72) | −225 (0,90) |
| MFFU Builder 50K (92) | 530 (0,57) | 1.731 (0,40) | 447 (0,66) | −146 (0,85) |
| Tradeify Select Flex 50K (107) | 566 (0,50) | 1.274 (0,42) | 259 (0,66) | −158 (0,84) |
| Lucid Daily 50K, pérdida al cierre en las dos etapas (170) | 498 (0,72) | 1.116 (0,68) | 166 (0,86) | −214 (0,95) |
| Lucid Pro 50K (127) | 425 (0,65) | 1.548 (0,54) | 311 (0,78) | −194 (0,92) |
| MFFU Rapid EOD 50K (165) | 377 (0,72) | 1.318 (0,58) | 142 (0,80) | −329 (0,93) |
| MFFU Signature 20K, pérdida fija, retira desde 1.000 (233,50) | 593 (0,66) | 1.122 (0,68) | 164 (0,84) | −280 (0,94) |
| Topstep Combine 50K (85 al mes) | 109 (0,79) | 990 (0,58) | 139 (0,78) | −261 (0,91) |
| Lucid Flex 25K (54,20) | −14 (0,72) | 166 (0,72) | −266 (0,87) | −432 (0,96) |
| MFFU Signature 10K (116,50) | −164 (0,86) | −290 (0,93) | −407 (0,97) | −457 (1,00) |

- **Dos micros:** en Lucid Flex baja de 1.566 a 587 y la probabilidad de perder sube de 0,29 a 0,78.
- **Pérdida máxima fija (Signature):** suena ideal, pero 1.000 USD son pocos días malos de un micro (desvío: 414 USD por día operado) y el precio es alto. A precio de lista (467) queda en cero.
- **Control:** la misma forma de días con ventaja cero. Todos los planes pierden.

**Cómo se midió.** `rotacion.py` sin cambios, 1.200 caminos por fila. La forma de los días sale de la ruptura propia del Nasdaq en DESC (568 días operados); le corrí la media para que rinda 0,045 ATR = 38 USD por día operado, con ATR de 1,5 % del precio (supuesto: la mediana anual va de 1,2 % a 3,3 %). La fila de 21 operaciones quita los días sin operar: supone más operaciones igual de buenas, cosa que no está medida. Miré **126 combinaciones**: 13 filas de plan, 8 de ellas también con 2 micros, por 3 ventajas y 2 frecuencias (`ENCAJE.csv`). La t de la serie ya corrida es 2,2, pero esa media la puse yo: no prueba ninguna ventaja.

## Qué dicen hoy las páginas oficiales
Leídas el 2026-12-26. Algunas llegaron por una copia guardada de hasta un día. Datos del 50K salvo aviso.

| Firma | Precio | Pérdida máxima | Consistencia | Límite diario | Retiro mínimo y reparto | Robots | Fecha de la página |
|---|---|---|---|---|---|---|---|
| Lucid Flex | 128,43, más 11 por la consistencia de 50 %; **con cupón de 30 %: 89,90 y 97,60** | 2.000 al cierre | prueba 40 % (50 % con agregado); fondeada no | 1.200, opcional | 500; 90 % | sí | [prueba](https://support.lucidtrading.com/en/articles/12945790-lucidflex-evaluation-account) 19-oct; [retiros](https://support.lucidtrading.com/en/articles/12945796-lucidflex-payouts) 28-jul; [precio](https://lucidtrading.com/) 21-dic; [robots](https://support.lucidtrading.com/en/articles/11404728-other-trading-activities) 16-nov |
| Lucid Pro | 181,43; **127 con cupón** | 2.000 al cierre | no releída | opcional | no releído | sí | [inicio](https://lucidtrading.com/) 21-dic |
| Topstep Combine | 49 al mes; activación no releída | 2.000 | prueba 55 %; fondeada 40 % sólo en un camino | 1.000, opcional | 125; 90 % | sí, con condiciones | [precio](https://www.topstep.com/pricing/) sin fecha; [parámetros](https://help.topstep.com/en/articles/8284197-trading-combine-parameters); [retiros](https://help.topstep.com/en/articles/8284233-topstep-payout-policy) «esta semana» |
| Tradeify Select Flex | 165; cupón de 30 a 35 % hasta el 31-dic | 2.000 al cierre | prueba 40 % (30 o 50 % a elección); fondeada no | no | **250**; 90 % | propio y **exclusivo de esta firma** | [prueba](https://help.tradeify.co/en/articles/12853921-select-evaluation-accounts) y [retiros](https://help.tradeify.co/en/articles/12853966-select-flex-and-select-daily-payout-policies) 20-dic; [robots](https://help.tradeify.co/en/articles/10468318-guidelines-for-traders) 17-oct; [precio](https://tradeify.co/) |
| MFFU Rapid EOD | **275; 165 en promoción** | 2.000 al cierre | prueba 30 %; fondeada no | no releído | 500; 90 % | sí | [inicio](https://myfundedfutures.com/) sin fecha; [robots](https://help.myfundedfutures.com/en/articles/8444599-fair-play-and-prohibited-trading-practices) 30-oct |
| MFFU Builder | 153; **92 en promoción** | 1.500 o 2.000 al cierre | 50 % | no releído | no releído; 80 % | sí | [inicio](https://myfundedfutures.com/) sin fecha |
| MFFU Signature 5K / 10K / 20K | 125 / 233 / 467; 62,50 / 116,50 / 233,50 en promoción | **250 / 500 / 1.000 fija** | no | no | 100 / 250 / 250; 80 % (90 o 95 % pagando, desde el 17-dic) | sí en la regla general | [guía](https://help.myfundedfutures.com/en/articles/18543937-signature-plans-a-comprehensive-guide) 17-dic; [precio](https://myfundedfutures.com/plans/signature) |
| Apex (25K intradía) | 219; 21,90 con cupón, más 79 de activación | 1.000 intradía | fondeada 50 % | sí, en fondeada | 500; 100 % | **prohibidos** | [inicio](https://apextraderfunding.com/) 9-dic; [retiros](https://apextraderfunding.com/help-center/intraday-trailing-drawdown-accounts/intraday-trailing-drawdown-payouts/) 8-dic; [robots](https://apextraderfunding.com/help-center/performance-accounts-pa/legacy-performance-account-pa-compliance/) |
| Take Profit Trader (25K) | 110 / 150 / 160 al mes; 40 % menos con cupón | 1.000; intradía, mixta o al cierre | prueba 50 %; fondeada no | 500, sólo en el plan EOD | mínimo no leído; 80 % | **prohibidos** | [inicio](https://takeprofittrader.com/); [planes](https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/40739474201501-Classic-vs-EOD-vs-Intraday-Which-Plan-Is-Right-for-You) 23-nov; [robots](https://takeprofittraderhelp.zendesk.com/hc/en-us/articles/34431153546397) 6-mar |

**Cambios de diciembre con fecha oficial:** reparto a elección en MFFU Signature (17-dic); en Topstep, quien se sumó después del 15-dic desde ciertos países sólo compra Challenges ([página](https://help.topstep.com/en/articles/8284116-am-i-eligible-to-trade-with-topstep); que Argentina esté en la lista lo dice nuestro canon, no lo releí) y un Combine de 500K a 1.499 USD ([página](https://help.topstep.com/en/articles/18515544-topstep-limited-products)). En lo demás no encontré un cambio fechado en diciembre; las páginas no muestran historial.

## Qué quedó viejo en `config/propfirms/canon_cuentas.json` (no lo toqué)
1. **MFFU Signature no figura.** Es la única pérdida máxima fija de MFFU que encontré.
2. **MFFU Rapid EOD 50K:** 165 figura como precio de lista; es el de promoción. La lista es 275.
3. **MFFU Builder 50K:** la promoción es 92, no 107.
4. **Lucid Pro:** 117,43 / 181,43 / 280,16 / 375,96, y con cupón 82,20 / 127 / 196,11 / 263,17. Ahora hay fuente oficial; el canon usa terceros y queda entre 1 y 11 USD abajo.
5. **Lucid Flex:** los precios de terceros quedan confirmados. 77,43 / 128,43 / 221,46 / 332,69 y agregado de consistencia, igual que en el canon.
6. **Lucid Daily 50K:** 129,14 de lista (90,40 con cupón), no 122. La página trae además un recargo de 114 por pérdida al cierre también en la fondeada: unos **170 con cupón**. El estudio del 25-dic usó 122, así que su resultado para Daily es demasiado bueno.
7. **Tradeify Select Flex:** las reglas siguen iguales; pasa de «leído antes» a verificado y se agrega el retiro mínimo de 250.
8. **Take Profit Trader Classic:** el canon dice pérdida al cierre; en la fondeada (PRO) es **intradía**. Desde el 23-nov hay tres planes.
9. **Apex:** faltan los planes nuevos, posteriores al 1-mar. No cambia nada: la prohibición de robots dice «todos los tipos de cuenta», aunque está en la página de cuentas viejas.

## En contra
- **Lucid depende del cupón de 30 %.** Los precios de Flex y Daily salen de los datos internos de la página oficial, no de la pantalla de pago; la suma de agregado y cupón la hice yo. Sin cupón la probabilidad de perder pasa de 0,29 a 0,48.
- Es una sola forma de días. Otra estrategia con más días malos seguidos daría peor.
- Las promociones de Tradeify vencen el 31-dic; las de MFFU no muestran una fecha clara.
- Builder admite una sola fondeada y Signature una sola cuenta activa: no se escalan. La guía de Signature se contradice sobre la plataforma: en un lugar dice «sólo Hyperprop» y en otro nombra Tradovate. Preguntar antes.
- El motor no mide la pérdida intradía, así que no comparé Apex, Take Profit Trader ni MFFU Rapid común. Tampoco cobra impuestos ni la interfaz para robots de Topstep.
- La mensualidad de Topstep (85) es la del canon, no la de hoy.

## Qué sigue
1. Antes de comprar, comprobar que la pantalla de pago de Lucid Flex 50K dé cerca de 97,60. **Sin el cupón, no comprar.**
2. No comprar para una ventaja de +0,045 sin confirmar: a la mitad, la cuenta pierde más veces de las que gana.
3. Buscar más operaciones con ventaja propia antes que otra firma. Segunda firma razonable: MFFU Builder 50K. Tradeify exige que el robot no se use en otra firma, así que es una u otra.

## Líneas propuestas para FACTORES (no las cargué)
- **F-PROP-VENTAJA-CHICA-ENCAJE** — con +0,045 ATR y 1 MNQ, Lucid Flex 50K es la que menos pierde; a mitad de ventaja pierde más de la mitad de las veces. PISTA.
- **F-PROP-PERDIDA-FIJA-CHICA** — una pérdida máxima fija de 500 a 1.000 USD no compensa el precio con 1 MNQ. PISTA.
