# Ideas nuevas para cripto y mercados alternativos (web, 2026-12-24)

Estado: INFORME DE SUBAGENTE (2026-12-24). Insumo de `EXPLORACION.md`; propuestas sin aprobar.

**Cómo leerlo.** Todo número es de terceros y no se verificó acá: no se corrió ningún backtest. **[L]** = leí la página (o el tramo principal). **[E]** = sólo resumen, extracto del buscador o fuente secundaria. «pb» = puntos básicos (0,01 %). Los umbrales marcados *(mío)* son propuestas para pre-registrar, no hallazgos.

**Panorama.** La evidencia independiente más seria con monedas muertas incluidas es dura: 8 factores clásicos y ~110 reglas de eventos, ninguna pasa t > 3 fuera de muestra [L]. No encontré un «factor milagro». Lo más valioso es mejorar cómo se arma, se dimensiona y se protege lo que ya rinde (1–5). El resto son satélites chicos.

| # | Idea | Pedido | Pata que potencia | HyroTrader | Datos gratis | Confianza |
|---|---|---|---|---|---|---|
| 1 | Reducir según dispersión entre monedas | (3) señal | XSMOM y CM4 del combo; FC84 | Sí | Sí, ya están | Media |
| 2 | Un libro por factor + ranking contra la propia historia | (1) | COMBO y FC84 (OFI, funding) | Sí | Sí, ya están | Media-baja |
| 3 | Banda que opera hasta el borde + funding suavizado | (2) costo | Patas 4H/8H y FC84 | Sí | Sí, ya están | Media |
| 4 | Escudo de la pata corta y vetos por evento | (2) caída | Cortos del combo | Sí | Sí | Media (riesgo), baja (retorno) |
| 5 | Rachas de flujo + interés abierto, 15 días | (1) | Se suma a OFI | Sí | Sí, hay que construirlo | Media-baja |
| 6 | Cortos amontonados, 72 h | (1) | Compensa la pata corta de XSMOM | Sí, sin monedas chicas | Sí | Baja |
| 7 | Cobrar funding de oro/plata contra futuro o ETF | sin parentesco | Ninguna; 4.ª fuente | No | Sí, historia corta | Media en mecanismo, baja en tamaño |
| 8 | Corto tras listado en Upbit KRW, 72 h | sin parentesco | Ninguna | Casi no | Sí | Media-baja |
| 9 | Vender cóndor semanal con volatilidad corta invertida | sin parentesco | Ninguna | No (opciones) | Parcial | Baja; sólo papel |
| 10 | Corto a deslistados de Binance, 6 h | sin parentesco | Alimenta el veto de 4 | Casi no | Sí | Baja |

---

## 1. Bajar el combo cuando la dispersión entre monedas es extrema
- **Mecanismo.** Con saltos enormes y dispares, el ranking de ganadoras y perdedoras se vuelve ruido, y los cortos apretados revientan. No es una fuente de retorno: evita operar cuando la señal vale poco.
- **Regla exacta (del paper, vía la réplica pública).** Cada día a las 00:00 UTC, D = desvío entre monedas del retorno de 1 día. Exposición = min(1, max(0,10; mediana histórica expansiva de D / D)). Suavizado: 0,8 × exposición anterior + 0,2 × nueva. Aplicar con un día de retraso. No agrega parámetros propios.
- **Universo, lado y frecuencia.** El del combo; neutral; ajuste diario.
- **Evidencia.** Universo top 500 con criterio de supervivencia cuidado. La dispersión predice peor momentum después de controlar por volatilidad de BTC y correlación, con el efecto en la cola alta. Sharpe 0,63→0,80 y caída máxima −42,5 %→−17,1 % [E, dato de un boletín, no del paper].
- **Alerta importante.** La réplica pública en QuantConnect da Sharpe 0,58 y caída de 43 % [E]: no muestra la mejora de caída, aunque usa otro universo y apalancamiento 2. Otro estudio de tendencia semanal encuentra lo **contrario**: rinde más con dispersión alta, pero ese es un modelo de reversión en monedas chicas [E].
- **Alternativa ya estudiada.** Escalar por la volatilidad del propio libro de momentum (4–12 semanas): Sharpe 1,12→1,42 en un estudio [E]; otro confirma menos colas [E]. Sirve como control: si la dispersión no le gana a esto, no aporta.
- **Costo contra movimiento.** Agrega rotación: cada recorte y recuperación paga. Por eso el suavizado.
- **HyroTrader.** Sí, y apunta a su problema: la caída, no el retorno.
- **Antecedente.** F-CRIPTO-ID44-DISPERSION-FUNDING mira dispersión de *funding* para alternar entre dos estrategias. Acá es dispersión de *retornos* y sólo reduce tamaño.
- **Qué la mata.** (a) Que no supere a un recorte al azar con la misma exposición media. (b) Que la mejora venga de una sola fecha, como el 10-oct-2025. (c) Que en 4H el resultado cambie de signo.
- **Enlaces.** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6648082 [L resumen] · https://www.quantseeker.com/p/weekly-research-recap-a23 [E] · https://www.quantconnect.com/terminal/cache/embedded_backtest_9c87132e5d2237b0ffef0277006c2e6b.html [E] · https://link.springer.com/article/10.1007/s11408-025-00474-9 [E] · https://ideas.repec.org/a/eee/finlet/v85y2025ipas1544612325011377.html [E] · https://doi.org/10.5281/zenodo.20404223 [E]

## 2. Un libro por factor, y cada moneda comparada consigo misma
- **Mecanismo.** Mezclar puntajes cancela señales y deja mandar al factor de escala más grande. Comparar flujo o funding entre monedas muy distintas mide características fijas, no cambios.
- **Regla exacta.** *(ventanas mías)* Por factor (CM4, XSMOM, OFI 84 velas 4H, −funding): z de cada moneda contra sus 60 días previos; largo el quintil alto, corto el bajo; neutral en dólares; volatilidad igualada con 60 días previos. Se suman los **retornos/pesos** de los cuatro libros a partes iguales y recién ahí se netean las órdenes. Mismos 6 tramos cada 4 h de FC84.
- **Diseño.** Matriz 2×2: {ranking entre monedas, contra sí misma} × {mezclar puntajes, sumar libros}. Son 4 pruebas, declaradas antes.
- **Evidencia.** 112 perpetuos, 363 semanas: compararse consigo misma gana en 9 de 11 factores (Sharpe medio 1,01→1,45); sumar libros agrega 0,665 de Sharpe (t 5,82). Aguanta costos ×4 y selección caminando hacia adelante. **Autor independiente, sólo leí el resumen, y el universo puede tener sesgo de supervivencia.**
- **Contraevidencia.** Con 918 perpetuos incluidas muertas, sumar 8 factores a partes iguales dio t 2,44 dentro y **−0,12 fuera** [L]. Sumar libros no arregla factores que se dieron vuelta.
- **Costo.** Neutro a algo mayor: netear antes de operar es obligatorio.
- **HyroTrader.** Sí; mismos instrumentos.
- **Antecedente.** F-CRIPTO-FC84 mezcla **puntajes** 0,35/0,35/0,30 (+0,5·funding). Cambian construcción y normalización, no las señales.
- **Qué la mata.** Que la diferencia contra FC84 no salga positiva en ambas mitades y en los 6 tramos por separado, a 20 pb.
- **Auditoría previa casi gratis (recomendada).** Repetir el COMBO con top 40 por **capitalización** en vez de volumen. A un XSMOM neutral con Sharpe 0,93/0,87 eso lo dejó en 0,56/**0,02** en 2026, y casi todo su resultado era funding de monedas apretadas [E extenso]. Si al combo le pasa lo mismo, conviene saberlo antes de financiarlo.
- **Enlaces.** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7301919 [L resumen] · https://goingstellar.ro/research/alpha-search-crypto-factors/ [L] · https://dimaquant.substack.com/p/trading-rob-carvers-ewmac-in-crypto [E extenso]

## 3. Bajar el costo: banda hasta el borde y funding menos nervioso
- **Mecanismo.** Con comisión proporcional, lo óptimo al salirse de la banda es volver **al borde**, no al centro: el último tramo paga comisión y casi no agrega señal.
- **Hallazgo en el repo.** `tools/cripto_deadband_v2.py` salta **al objetivo** cuando sale de la banda. La variante «al borde» no está probada en ese experimento.
- **Regla exacta.** *(anchos míos)* Banda = 20 % y 40 % del peso de referencia de cada moneda (no un valor fijo de 0,01). Fuera de banda, operar sólo hasta el borde. Objetivo cero: cerrar. Tras las bandas, restaurar neutralidad con BTC/ETH, que son lo más barato. Sólo dos anchos.
- **Segundo cambio.** FC84 usa el funding del **día previo**. Probar el promedio de 6 días. En top 50, 3→6 días bajó rotación 178→120 por año y pasó el neto de −0,47 a +0,22 [E extenso]. Suavizar además el puntaje final **empeoró** (0,32→0,07): no hacer las dos cosas.
- **Expectativa honesta.** La banda del 20 % bajó rotación 12,0→9,3 y el Sharpe apenas 0,32→0,33 en ese estudio. Esto ahorra algo; no crea ventaja.
- **Costo por venue (oficial, dic-2026).** Bybit perps VIP 0: 2,0 pb maker / 5,5 pb taker. Hyperliquid: 1,5 / 4,5. Lighter cuenta estándar: 0 / 0, con 300 ms de demora en órdenes taker y cancelaciones. Costo taker ida y vuelta medido en Hyperliquid para 10.000 USD: 9 pb en BTC/ETH/SOL, 14 en el top 20, 20 del 21 al 60, **53** más abajo [L]. Limitar altcoins de Hyperliquid al top 60.
- **Ejecución pasiva, con cuidado.** Órdenes maker recuperaron 6–20 pb en papel, pero perdieron 4–10 pb por no llenarse en las ganadoras; recuperación realista: cero o menos en señales rápidas [L]. En BTC, el llenado pasivo pierde ~0,8 pb a 5 s [E]. En señales de 14 días debería doler menos: medirlo. Regla: post-only 30 min en la punta, después cruzar el resto *(mío)*; registrar precio medio a decisión, llenado, 1 min y 1 h.
- **Horario.** Los spreads se ensancharían ~2 h tras 00/08/16 UTC [E]. No vale la pena mover la rotación para cobrar el cupón: el precio ya descuenta entre la mitad y más que todo el pago [E].
- **HyroTrader.** Sí.
- **Antecedente.** F-CRIPTO-DEADBAND-V2 (SIN_FACTOR; «la rotación no es la palanca»). Eso baja la expectativa en V2 1D; el caso a favor es 4H/8H y FC84, que rotan más.
- **Qué la mata.** Que la mejora neta desaparezca al igualar exposición bruta: una banda ancha también «ahorra» por tener menos posición.
- **Enlaces.** https://dimaquant.substack.com/p/can-we-trade-funding-information [E extenso] · https://robotwealth.com/a-simple-effective-way-to-manage-turnover-and-not-get-killed-by-costs/ [E] · https://goingstellar.ro/research/alpha-search-trading-costs/ [L] · https://arxiv.org/abs/2502.18625 [E] · https://maza.trade/research/funding-rate-timing-arbitrage/ [E] · tarifas [E]: https://docs.lighter.xyz/trading/trading-fees , https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees , https://www.bybit.com/en/help-center/article?id=000001634&language=en_US

## 4. Escudo de la pata corta: vetos por evento y tope por moneda
- **Mecanismo.** Las caídas dentro de la hora de un libro neutral salen sobre todo de un corto apretado. Ejemplo: MYX pasó de 1,16 a 14,48 USD en cuatro días y costó 162 % del capital de una pata [E].
- **Reglas exactas** *(umbrales míos)*. Todas sólo **reducen**:
  1. Tope de 5 % del bruto por moneda en cortos y 10 % en largos.
  2. No abrir cortos con funding de 24 h peor que −0,30 % (los cortos pagan); reducir a la mitad los existentes.
  3. Al publicarse un aviso de baja o «Monitoring Tag» en Binance: cerrar largos de esa moneda y no abrir nuevos. No usarlo para agrandar cortos.
  4. Sin largos desde 7 días antes de un desbloqueo ≥10 % del circulante hasta el evento.
  5. Freno en vivo: si la profundidad mediana de los libros cae a la mitad de su media de 45 min, suspender órdenes pasivas y nuevas aperturas; no liquidar a mercado.
- **Evidencia.**
  - Aviso de seguimiento: −3,2 % en el minuto y −9,6 % al día siguiente, sin recuperación al mes; 155 casos [L parcial].
  - Desbloqueos ≥10,4 %: −7,3 % contra BTC en la semana previa, caen 78 de 100 [L]. Contra: otra muestra nueva dio −3,1 % para el corto (n 49) [L] y otra, ventaja cercana al azar [L].
  - 10-oct-2025: la profundidad mediana se redujo a la mitad en 6 minutos con el precio sólo 4 % abajo; después la mediana cayó 64 % [E]. Es **un** caso: en 7 cascadas no hubo señal previa que se repita [E].
- **Cierre forzoso de ganadoras (ADL).** El 10-oct los exchanges cerraron cortos ganadores y dejaron largos sin cobertura. Defensa: apalancamiento ≤2× y margen libre para recubrir. El tope de 2× de Hyro financiada ya empuja en esa dirección.
- **HyroTrader.** Sí; es donde más vale, por el límite diario con ganancias no realizadas. Además la regla de baja capitalización (≤5 % del balance) ya obliga a algo parecido.
- **Datos.** Avisos de Binance por su página pública y emisiones de DefiLlama: gratis. El calendario de DefiLlama se corrige hacia atrás: guardar copias diarias.
- **Antecedente.** Ninguno para bajas, avisos ni desbloqueos en FACTORES. F-CRIPTO-MN-ORTOGONAL usa asimetría como factor, no como veto.
- **Tensión a vigilar.** Parte de la ganancia del XSMOM viene de largos que cobran funding de cortos apretados. Por eso el veto 2 sólo toca cortos.
- **Qué la mata.** Que la caída mínima de 1 h del combo no baje al menos 15 % *(mío)* con pérdida de Sharpe <0,05; o que ganen lo mismo vetos al azar con igual frecuencia.
- **Enlaces.** https://doi.org/10.21203/rs.3.rs-11588547/v1 [L parcial] · https://billibo6.github.io/unlockpulse/tested.html [L] · https://goingstellar.ro/research/alpha-search-token-unlocks/ [L] · https://altermetrix.com/tests/ [L] · https://hackernoon.com/the-highest-funding-rate-on-binance-is-usually-a-delisting-in-disguise [L] · https://github.com/ayushk2s/crypto-momentum-survivorship-audit-CRYPTO_XSMOM- [E] · https://aperiodic.io/replays/2025-10-10 [E] · https://arxiv.org/abs/2607.27070 [E] · https://www.hyrotrader.com/challenge-terms/ [L]

## 5. Rachas de flujo del mismo lado + interés abierto, a 15 días
- **Mecanismo.** Una racha larga de ventas seguidas revela un vendedor grande partiendo una orden. El interés abierto alto marca apalancamiento. Lo paga quien necesita salir y quien paga por estar apalancado.
- **Regla exacta.** Universo: 100 perpetuos más líquidos (30 días, armado al momento). Señales: z a 60 días de (a) racha máxima de ventas agresoras / volumen del día, (b) interés abierto en USD, (c) base media y (d) porcentaje del lado vendedor del libro. Signos fijados sólo con 2020–2023. Cada posición cubierta con BTC según beta de 60 días; mantener 15 días en 15 tramos.
- **Evidencia.** 195 medidas en 559 contratos (110 deslistados). A escala diaria **ninguna** predice el retorno sin cubrir. Cubierto con BTC, la canasta de 4 fijada en 2020–23 dio Sharpe 1,00 bruto y **0,80 neto** en 2023–26 (t 2,13; error estándar 0,66), con costo de equilibrio de 38 pb. Ninguna de las cuatro es significativa sola. Los autores venden los datos.
- **Costo contra movimiento.** Bueno: 38 pb de equilibrio frente a ~10–20 reales.
- **HyroTrader.** Sí, con perps USDT de Bybit; excluir monedas chicas.
- **Datos.** Rachas: se construyen con las operaciones agregadas públicas de Binance (gratis, pesado). Interés abierto: archivo público desde fines de 2021. El libro (d) es lo más difícil: empezar con (a)+(b).
- **Antecedente.** F-CRIPTO-TAKER-FLOW-7D y OFI usan desbalance **neto**; acá importa la **persistencia** del mismo lado. F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA probó OI semanal entre monedas y falló: por eso (b) sola no alcanza.
- **Qué la mata.** Correlación >0,6 con OFI o aporte nulo tras descontarlo; fallar con (a)+(b).
- **Enlaces.** https://blog.aperiodic.io/p/microstructure-5-minute-vs-daily [E extenso] · https://aperiodic.io/research/papers/microstructure-signals-crypto-perpetual-futures-2026.pdf [L primeras páginas]

## 6. Cortos amontonados: comprar lo que la mayoría de cuentas vende
- **Mecanismo.** Si la mayoría de cuentas minoristas está corta, su cierre forzado empuja el precio. Pagan esos cortos.
- **Regla.** A las 00:00 UTC, moneda con más de 50 % de cuentas cortas (relación largo/corto de cuentas <1): largo 72 h, cubierto con canasta. El punto de corte exacto hay que tomarlo de la fuente antes de registrar.
- **Evidencia.** +1,01 % neto por operación, t 2,31 desde sep-2023; +1,10 % antes. **Débil:** es 1 de 10 pruebas, acierta 45 %, la operación típica pierde 1,18 %, y sin las 5 mejores semanas queda t 1,08 [L].
- **Costo.** ~100 pb contra 20–30: alcanza.
- **HyroTrader.** Sí, salvo monedas chicas. Datos gratis: métricas de Binance, desde ~2021.
- **Antecedente.** F-CRIPTO-OI-POSICIONAMIENTO (minoristas contra cuentas grandes, semanal, ranking; +0,39 de Sharpe sin significancia). Acá es nivel absoluto, evento y 72 h. Parentesco cercano: gastar **una** sola prueba.
- **Qué potencia.** Va contra la pata corta de XSMOM: si no gana sola, puede servir de veto en la idea 4.
- **Qué la mata.** Mediana negativa y resultado que se borra sin las 5 mejores semanas.
- **Enlace.** https://www.sentineltradingbots.online/proving-ground [L]

---
# Sin parentesco con lo que tenemos

## 7. Cobrar el funding del oro y la plata en perpetuos
- **Mecanismo.** Quien quiere oro apalancado 24/7 en exchanges cripto paga por estar largo. La tasa base de Hyperliquid para estos mercados ya es ~5,5 % anual. Persiste porque unir IBKR y un exchange cripto exige dos cuentas y margen inmovilizado.
- **Regla exacta** *(umbrales míos)*. Largo micro oro CME (con efectivo en letras) y corto igual nocional en el perp de oro. Entrar si el funding medio de 7 días, anualizado, supera en 3 puntos el interés implícito del futuro; salir por debajo de +0,5. Margen del perp ≥40 % para aguantar un salto de fin de semana. Una revisión diaria a las 21:00 UTC.
- **Evidencia.** Pagado por largos, media dic-2025→nov-2026: oro 8,4 %, plata 10,0 %, 8 acciones grandes 6,8 % (91 % de las horas en oro) [L]. Otra medición: oro 13,2 % en Binance, 4,6 % en Bybit, 8,4 % en Hyperliquid [E]. Diferencia media de precio en metales: 2–3 pb, desvío 6–10, picos de 130–260 [E].
- **Aritmética honesta.** El futuro ya cobra ~4 % de interés, así que el exceso es ~4 % sobre nocional en Hyperliquid, no 8,4 %. **Y hoy no entra:** en la última semana el oro pagó ~3,6 % [E]. Es una pata para encender por umbral.
- **Costo.** ~10–15 pb por ida y vuelta entre ambas patas: se recupera en 2–3 semanas a 4 % de exceso (cálculo propio).
- **HyroTrader.** No: exige la otra pata afuera.
- **Tamaño.** Un micro de oro son 10 onzas, ~36.000 USD a 3.596: demasiado para una cuenta chica. Con GLD fraccionado entra, pero inmoviliza efectivo que rendiría ~4 %.
- **Riesgo.** Fin de semana con una sola pata abierta, cambios de fórmula, riesgo del operador del mercado. Un año de historia no prueba nada en regímenes malos.
- **Antecedente.** LISTA.md #13 (funding cripto, id 6) y F-CRIPTO-FUNDING-CARRY-PIT son cripto; acá la demanda y el activo son otros.
- **Qué la mata.** Exceso anual <3 % tras costos, o pasar menos del 40 % del tiempo dentro.
- **Enlaces.** https://www.kumocast.io/research/stock-perps-funding-rates [L] · https://terminalgremlin.com/lab/ta2-gold/ [E] · https://cesare-fracassi.github.io/files/pdf/Research/Fracassi_2026_CFTC_247_Perpetuals.pdf [E] · https://optimistfi.com/perps/news/longs-make-up-60-of-sampled-exposure-to-gold-silver-and-other-metals-on [E]

## 8. Corto después del anuncio de listado en Upbit (won), 72 h
- **Mecanismo.** El minorista coreano compra el anuncio y los tenedores previos le venden. El precio ya subió ~9,8 % en los 10 minutos anteriores a la hora publicada.
- **Regla exacta.** Corto del perp 15 minutos después del aviso de par KRW; salida a las 72 h; sin exigir vela roja. Sólo monedas con perp de ≥7 días. Cobertura con BTC como segunda lectura, no como prueba extra.
- **Evidencia.** 84 eventos: +7,7 % medio (desvío 22,4 %). Fuera de muestra (n 57): +6,8 a +7,4 % neto, t 2,1–2,2, acierto 61–68 %. 2024 −3,3 %, 2025 +6,8 %, 2026 +9,6 %. Demorar 1 a 60 minutos no cambia nada. **0 de 64 casillas pasó la corrección, y las 72 h se eligieron mirando.** Funding y liquidación no modelados [L].
- **Costo.** Sobra (30–60 pb contra 700). El límite es la varianza: los 3 peores promedian −49 %.
- **Tamaño.** Riesgo ≤0,5 % por evento, sin apalancar, ~10–30 eventos por año.
- **HyroTrader.** Casi no: suelen ser monedas de baja capitalización, y pesa la prohibición de depender sólo de noticias.
- **Antecedente.** UPBIT_KRW_LISTING_SHORT en la rama ideas-web-neon (primera vela roja, 01:00 UTC, +280 pb a 3 días). Lo nuevo es una **medición independiente** del mismo signo, más simple y sin necesidad de velocidad. No abrir otra familia: usar esto como regla rival en la misma.
- **Qué la mata.** Que sin los 3 mejores eventos quede ≤0 con funding real incluido. No llega a significancia en años: tratarla como satélite.
- **Enlace.** https://goingstellar.ro/research/alpha-search-new-listings/ [L]

## 9. Vender cóndor semanal de BTC/ETH cuando la volatilidad corta supera a la larga
- **Mecanismo.** Tras un susto se paga de más por protección a 7 días.
- **Regla exacta.** Viernes 07:00 UTC, Deribit. Si la volatilidad implícita a 7 días supera a la de ~30 días: vender call y put en el dinero, comprar alas a 10 %; mantener al vencimiento (08:00 UTC).
- **Evidencia.** Es el espejo de una regla que **perdió**: comprar el straddle dio −19,5 % en BTC (n 79) y −21,3 % en ETH (n 55), a precios reales de compra. **El espejo no está medido:** sólo hubo 15 semanas con las cuatro patas negociadas contra 50 exigidas. Está en prueba en papel desde el 9-oct-2026 [L].
- **Advertencias.** Pérdida del comprador no equivale a ganancia del vendedor: faltan dos spreads y las alas. La prima de volatilidad general se desplomó: Sharpe 2,82 (2021–23)→0,27 (2024–26) en BTC [L]. Bruto parecido por año: 2023 y 2024 casi cero.
- **HyroTrader.** No: opciones prohibidas.
- **Datos.** Operaciones históricas de Deribit gratis; cotizaciones, no. Empezar a guardar el libro cada viernes cuesta poco.
- **Antecedente.** Ninguno en cripto. Prima de volatilidad del Nasdaq (0,73) y VIX9D/VIX (ID08) son la misma idea en índices: comparar en qué semanas coinciden.
- **Qué la mata.** Precio de venta a la punta compradora que coma >30 % del crédito; o pérdidas de ala >3 créditos medios.
- **Enlaces.** https://raysize.eu/options.html [L] · https://bryanvine.github.io/alpha-research/paper1.html [L]

## 10. Corto a deslistados anunciados por Binance, 6 h
- **Mecanismo.** Tenedores y creadores de mercado deben salir antes de una fecha fija.
- **Regla exacta.** Corto del perp 60 minutos después del aviso; salida a las 6 h; sólo avisos de Binance; sólo si el perp sigue operable; stop +15 % *(mío)*.
- **Evidencia.** +7,0 % a 6 h (t 3,54; neto conservador t 2,23). Sólo 58 de 441 eventos tenían perp. Todo el efecto está en Binance (+6,8 %; 19 días distintos); Bybit −1,3 %, OKX +0,3 %. Esa división se eligió **después** de mirar [L parcial]. En contra: otra réplica dio +1,28/−1,29/+0,01 % en tres tramos [E], y otra vio un apretón de 30× a una semana [L].
- **HyroTrader.** Casi no (regla de baja capitalización, noticias).
- **Antecedente.** Ninguno. F-CRIPTO-T3 no tuvo eventos de listado porque el universo exigía 30 días de volumen; acá la moneda ya es madura.
- **Qué la mata.** Menos de 25 días distintos o t <2 agrupando por día de aviso. Lo más probable es que valga sólo como veto (idea 4).
- **Enlaces.** https://papers.sirschrodinger.com/feasibility-leakage.pdf [L parcial] · https://www.sentineltradingbots.online/proving-ground [L]

---
# Reserva (no gastar pruebas todavía)
- **Baja volatilidad propia y «sin saltos»** entre top 50: +41 % y +38 %/año fuera de muestra, pero t ~1,1 y el funding se come la mitad [L]. Ya hay BAB LowVol y el 14D-LVOL falló.
- **Inclinarse a grandes y líquidas** (>365 días): +48 a +76 %/año, t ~2, pero **perdía** antes de 2024 [L]. Es un régimen. Úsese como exposición a vigilar dentro del combo.
- **Concentración de tenedores / saldo en exchanges** (tokens de Ethereum): lo mejor de 27 factores on-chain y distinto de momentum [L resumen]. Falta historia gratuita y fechada: por eso no entra.
- **Sorpresa de ingresos de protocolos DeFi**: +29 pb a 3 días por desvío estándar [E]. No cubre costos sola; datos de DefiLlama gratis.
- **Funding de BTC muy negativo → largo 24 h**: +0,51 % bruto [E]. Es direccional y se superpone con cascadas.
- **Cortos a desbloqueos grandes como operación**: +2,8 % en 485 casos, con caída de 70 % entre muestras (+4,1→+1,3 %) https://charliewytk.github.io/work/ [L]; refutado en otra muestra. Mejor como veto.

# Descartado y por qué
| Idea | Motivo |
|---|---|
| Arbitraje de funding entre exchanges | En pares líquidos 0 de 14 pasan; 15–25 pb contra 29–40 de costo. Donde paga, entran ~8.000 USD [E] |
| Capturar el cupón, 08:00 de Deribit, ventana de ETF | Reales pero de 1–12 pb contra 11 de costo [L resumen] https://doi.org/10.5281/zenodo.23401075 |
| Hora y día de la semana | 0 de 99 casillas [L] https://goingstellar.ro/research/alpha-search-event-patterns/ |
| Rebote tras cascada | t 1,85, 70 % de la ganancia en 2 días, 2026 negativo [L]; ya falló en el repo |
| Fin de semana de acciones en Hyperliquid | +53 pb, t 1,22, 26 fines; con umbral 200 pb da −4 [L]. Otro estudio lo ve eficiente [E] |
| Corto a todo perp nuevo | +5,95 % pero t 1,31, 21 % toca el stop [L] |
| Vender volatilidad siempre | Se evaporó desde 2024 [L] |
| Polymarket contra opciones | Diferencia menor que el spread [E] |
| Favoritos, improbables y «No» en Polymarket | Señales con libro real: −15 a −53 % netas. Proveer liquidez: +12 % con 10 USD por mercado, negativo desde 20 [E] https://arxiv.org/html/2612.15568 |
| Proveer liquidez en Kalshi | Sí hay sesgo (+1,12 % bruto por operación para maker [E] https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7217640), pero lo cobran profesionales, sin comisiones descontadas, y exige software dedicado |
| Valor bloqueado (TVL) y actividad | Nada sobrevive la corrección [E] https://arxiv.org/abs/2610.36274 |
| Rebalanceo de índices cripto | No encontré ningún estudio de efecto |
| Bóvedas HLP/LLP | Rendimiento con riesgo de cola, no una ventaja |

# Orden de trabajo sugerido
1. Auditoría por capitalización (en 2) y dispersión contra recorte al azar (1). Usan datos que ya están.
2. Banda al borde + funding de 6 días (3) y escudo (4), medidos con extremos de 1 h.
3. Rachas de flujo (5), sólo si 1–2 dejan un combo sano.
4. En paralelo, sin gastar historia: guardar avisos de Binance/Upbit, calendario de desbloqueos, cotizaciones Deribit de los viernes y funding de metales.

Las ideas 1–4 tocan el mismo combo: conviene **una** familia con pruebas declaradas juntas, no cuatro aperturas.

**No pude leer:** goingstellar /alpha-search/ (índice) y una nota de MEXC. Las tarifas salen de extractos de las páginas oficiales.
