# Ideas nuevas de la web para futuros, índices, divisas, bonos, materias primas y volatilidad

Estado: INFORME DE SUBAGENTE (2026-12-24). Insumo de `EXPLORACION.md`; propuestas sin aprobar.

Fecha: 2026-12-24. Investigación en internet; ningún backtest corrido y ningún archivo del repo tocado.

**Cómo leer las fuentes.** [L] = leí la página o un extracto largo con las cifras que cito. [R] = sólo leí el resumen. Todas las reglas exactas son traducciones mías a nuestros horarios, salvo que diga "regla publicada". "Cálculo mío" = cuenta aproximada que no está en la fuente.

**Balance honesto.** Ninguna idea llega con evidencia neta, reciente e independiente a la vez. Son 11: cinco no tienen parentesco con lo que tenemos (4, 5, 7, 8, 9). Las aptas para cuentas de fondeo de futuros son 1, 3 (versión de sesión), 6 y, con dudas, 4 y 8. El resto es para capital propio o FTMO.

| # | Idea | Instrumento | Lado | Frecuencia | Apta prop de futuros | Prioridad |
|---|---|---|---|---|---|---|
| 1 | Día de liquidación neta del Tesoro | ES, NQ, RTY | corto; y filtro de compras | 5–8 días/mes | sí | alta |
| 2 | Cobertura de fin de mes por país | 6E, 6B, 6J + divisas Dukascopy | ambos | 1–2 días/mes, varios pares | parcial | alta |
| 3 | Venta de caja antes de fin de mes, ventana T+1 | corto RTY contra ES | neutral o corto | 5–6 días/mes | sí (por sesión) | media-alta |
| 4 | Frío extremo pronosticado en gas | NG | largo | 3–8 días/mes en invierno | dudosa | media-alta |
| 5 | Reversión semanal de la base cercana | diferenciales de materias primas | neutral | semanal | no | media-alta (faltan datos) |
| 6 | Desequilibrio de cierre como interruptor nocturno | ES, NQ | filtro | 5–10 noches/mes | sí | media |
| 7 | Futuro de índice caro o barato contra el contado | 6–10 índices | ambos | semanal | no | media |
| 8 | Subastas japonesas | 6J, NKD | ambos | 4–6 días/mes | dudosa | media-baja |
| 9 | Futuros del VIX: caída mientras se tienen | VX/VXM | corto vol | semanal | no | media-baja |
| 10 | Bonos: pata corta de comienzo de mes | ZN, ZB, ZF | corto | 1 op/mes | parcial | media-baja |
| 11 | Demanda de productos de VIX 16:00 | ES | reversión | según señal | sí | baja |

---

## 1. Corto en índices el día de liquidación neta del Tesoro (y no comprar ese día)

**Mecanismo.** Cuando el Tesoro liquida más deuda de la que vence, compradores e intermediarios entregan efectivo esa mañana. Con reservas escasas suben las tasas repo y se achica el financiamiento de posiciones apalancadas. Paga quien está largo apalancado y no puede elegir el día. El calendario se conoce varios días antes.

**Regla.**
- Neto = emisión que liquida ese día menos vencimientos, letras más cupones, sin la parte que recompra la Fed.
- Día D si el neto supera +25.000 millones de USD. Fijar el umbral antes de mirar precios.
- Vender ES a las 09:30, salir 15:55. Segunda ventana declarada: 18:05 de la víspera a 15:55.
- Régimen obligatorio: sólo cuando el uso del RRP de la Fed está cerca de cero.
- Versión filtro: no abrir IBS ni PÁNICO en día D; permitirlos en días de devolución neta.

**Ventaja reportada (bruta, cierre a cierre).** [L] [Mott Capital](https://mottcapitalmanagement.com/treasury-bill-issuance-sp-500/), nov-2025 a oct-2026:

| Tipo de día | Días | S&P acumulado |
|---|---|---|
| Liquidación neta | 59 | −5,81 % |
| Devolución neta | 42 | +4,74 % |
| Sin movimiento | 134 | +15,75 % |

- [L] [Otra nota del mismo autor](https://www.investing.com/analysis/sp-500-fading-liquidity-and-the-settlementday-asymmetry-200680837): 30 días de liquidación, 30 % positivos, −13,5 %. Sin liquidación, 62 % positivos. Las dos series no son idénticas.
- Cálculo mío: −5,81 % en 59 días son unos −10 pb por día, con t cercano a −1. No alcanza por sí solo.

**Fuera de muestra y decaimiento.** Con el RRP lleno (jun-2023 a oct-2025) el signo se invierte: +10,12 % en días de liquidación. Eso apoya la condición de reservas, pero también puede ser una explicación armada después.
- A favor del mecanismo: [L] [Copeland, Duffie y Yang](https://www.fmg.ac.uk/sites/default/files/2021-04/CopelandDuffieYang_Feb26.pdf), 50.000 millones de cupones suben el repo 3,2 pb. Mide repo, no acciones.
- En contra: [L] ["Fiscal flows and asset prices"](https://link.springer.com/article/10.1007/s00181-026-02901-w), 2026: el flujo fiscal no aparece como prima (t −0,95).

**Costo contra movimiento.** −10 pb son cerca de −0,09 ATR de ES, contra 0,02–0,05 de costo (cálculo mío). Falta saber cuánto cae dentro de la sesión.

**Datos.** Gratis: TreasuryDirect o fiscaldata para emisión y vencimientos; Fed de Nueva York para RRP y recompras.

**Antecedente.** F-SUBASTAS-TESORO-INTRADIA-NO, F-SUBASTAS-TESORO-CICLO, F-SUBASTA-TESORO-24H. Esos usan la **fecha de subasta** y el movimiento de los bonos. Acá se usa la **fecha de liquidación**, el neto de vencimientos, las acciones y el régimen de reservas.

**Qué complementa.** Es el hueco E2. Potencia IBS y PÁNICO evitando compras en días de drenaje. Correlación esperada baja o negativa con ellas: es corta y su fecha no depende de la caída previa.

**Qué la mata rápido.** Años de prueba limpios del mismo régimen: 2006–2008 y 2018 a marzo de 2020. Si el día D no rinde menos que otros días con igual día de semana y posición en el mes, se descarta. Los cupones liquidan a mitad y fin de mes, así que ese control es indispensable.

---

## 2. Cobertura cambiaria de fin de mes con acciones relativas por país

**Mecanismo.** Fondos con acciones extranjeras cubren el riesgo cambiario. Si las acciones de un país suben, tienen más de esa moneda que vender en el fixing de fin de mes. Pagan por operar con mandato y hora fija.

**Regla.**
- Señal al cierre del penúltimo día hábil: rendimiento del mes del índice local menos el promedio de los países, en moneda local.
- Vender las divisas de los dos países con más suba relativa y comprar las dos con menos, neutral al dólar.
- Entrada 08:00 y salida 11:00 NY del último día hábil (fixing de Londres).
- Vuelta: signo contrario 11:00 → 15:55.
- La hora sale del paper, no de nuestra tabla. Comparar con 18:05 → 11:00 como segunda lectura declarada.

**Ventaja reportada (bruta).** [L, extracto] [Melvin y Prins](https://www.ecb.europa.eu/events/pdf/conferences/131216/Third_FX_Workshop_MELVIN_PRINS_Equity%20hedging%20and%20exchange%20rates%20Nov%202013.pdf), 10 divisas, 2004–2012:
- 10 % de suba relativa se asocia con unos 14 pb en la hora previa al fixing.
- La reversión hasta el mediodía siguiente devuelve cerca del 72 %.

**Fuera de muestra y decaimiento.** No encontré réplica posterior a 2012 con costos. El fixing cambió en 2015 (ventana de 5 minutos). [R] Ben Zeev y Nathan (2024) ven que los institucionales israelíes reparten la cobertura en el mes.

**Costo contra movimiento.** Es el punto débil: 14 pb por cada 10 % relativo, y un mes típico da 2–4 %, es decir 3–6 pb (cálculo mío). 6E cuesta poco; las cruzadas, no. Operar sólo dispersión extrema.

**Datos.** Los tenemos: Dukascopy de índices y divisas.

**Antecedente.** F-FIX-FIN-DE-MES-FX-IDA-Y-VUELTA (ida neta +0,172 ATR, t 4,07; 08:00 daba t 1,1). Cambia la señal: de "ES subió" (un solo dato por mes para todas las divisas) a sección cruzada por país. Se eliminan la exposición al dólar y la hora elegida mirando.

**Qué complementa.** La pista cambiaria de B. Correlación baja con índices por ser neutral y de divisas.

**Qué la mata rápido.** Que la versión relativa no supere a la señal única de ES en los mismos meses, o que el 08:00 siga en t ≈ 1.

---

## 3. Venta de caja antes de fin de mes, con la ventana corrida por T+1

**Mecanismo.** Fondos y pensiones venden acciones para tener efectivo liquidado a fin de mes. Venden primero las más castigadas y sin dividendos. En mayo de 2024 la liquidación pasó a T+1 y la última venta útil se corrió un día.

**Regla.** T es el último día hábil.
- Desde el 28-may-2024: corto RTY y largo ES, con igual volatilidad, desde T−8 hasta T−3.
- Antes: T−9 a T−4. Para T+3 (antes de sep-2017), un día antes, a fijar en el pre-registro.
- Versión prop: abrir 09:30 y cerrar 15:55 cada día de la ventana.
- Condición única: RTY más lejos que ES de su máximo de 52 semanas. RTY contra ES como sustituto es hipótesis mía.

**Ventaja reportada (bruta).**
- [L] [Etula y otros, RFS 2020](https://academic.oup.com/rfs/article/33/1/75/5494694): el índice de EE. UU. da −17 pb en T−8 a T−4 y +77 pb en T−3 a T+3; signo negativo en el promedio de 22 mercados.
- [L] [Nathan y Suominen, ago-2026](http://danielrnathan.com/assets/pdf/Anomalies_on_a_Schedule.pdf): el 47 % de la prima media de 153 factores cae en seis días. Desde 2010, el 55 %. La ventana se corrió con T+1.

**Fuera de muestra y decaimiento.** Hay réplica independiente y es tibia. [L] [Papers With Backtest](https://paperswithbacktest.com/strategies/the-intramonth-momentum-cycle), 500 acciones, 2003–2026:
- Sharpe 0,45 sobre caja, pero la ventana no supera 10.000 ventanas al azar (p 0,129).
- La mejor ventana tras la reforma ya era la mejor antes. Eso debilita la prueba causal.

**Costo contra movimiento.** −17 pb en 5 días sobre el índice solo no alcanza para un corto. La apuesta es el diferencial, que paga dos patas.

**Datos.** Los tenemos.

**Antecedente.** F-REZAGO-FIN-MES-INDICES-REP-NO y F-FLUJOS-INST-20Y. Aquéllos **compraban** al final o rebalanceaban 60/40. Esto vende lo castigado antes, en posición neutral, con ventana dictada por la norma de liquidación.

**Qué complementa.** Hueco E2. Termina antes de la compra de cambio de mes de Carril 2. Correlación baja por ser relativa.

**Qué la mata rápido.** Placebo de ventanas desplazadas de seis días: si queda fuera del 5 % superior, se cierra. Es la prueba que la réplica no pasó.

---

## 4. Gas natural: pronóstico de frío extremo a dos semanas (sin parentesco)

**Mecanismo.** Ante un pronóstico de frío extremo, los consumidores compran cobertura del mes cercano y quienes venden cobran por el riesgo de que el pronóstico falle. Paga el que necesita gas seguro.

**Regla.**
- Calcular grados-día de calefacción ponderados por población, días 8 a 14, del GEFS de las 00Z.
- Si la anomalía está en el 10 % más frío de su historia móvil, comprar NG a las 09:30 y mantener 5 sesiones.
- Versión prop: 09:30 → 14:30 cada día con señal.
- Noviembre a marzo.
- Una segunda prueba, separada: entrar a las 12:30 según la revisión del GEFS de las 12Z y salir 14:30.

**Ventaja reportada (bruta).** [L] [Monteux y otros, 2025](https://doi.org/10.1016/j.najef.2025.102494) ([PDF](https://iris.unibocconi.it/retrieve/80f68941-b412-43f3-992a-2a2a701b0398/Caselli%20Gandolfi%20et%20al.pdf)), 1990–2019, comprar primer vencimiento y vender el segundo por 5 días:

| Corte de frío | Rendimiento anual | Sharpe |
|---|---|---|
| 10 % más frío | +12 % | 1,3 |
| 20 % | +8 % | 0,7 |
| 30 % | +5 % | 0,4 |

La temperatura observada no rinde. La dosis-respuesta es la mejor señal de seriedad.

**Fuera de muestra y contraevidencia.** Termina en 2019 y no trae prueba posterior.
- [L] [Natural Gas Brief, dic-2026](https://www.naturalgasbrief.com/natural-gas-premarket-overnight-weather-2026-12-05/): 1 °F más cálido va con −1,8 % antes de las 09:30, **pero de apertura a cierre no hay continuación**. Son 36 días.
- [L] [ARC Research](https://www.getarcresearch.com/commodities/natural-gas/case-studies/winter-storm-fern): pronóstico más fondos vendidos dio una suba enorme en ene-2026 y −13 % en nov-2024.
- [L] [HFI Research](https://www.hfir.com/p/why-the-natural-gas-market-needs) operó modelos del tiempo y lo abandonó por falta de resultado.

Conclusión: la **revisión** parece ya descontada al abrir. El **nivel extremo** es la hipótesis principal.

**Costo contra movimiento.** NG se mueve mucho, pero nuestro dato es sólo el vencimiento cercano. Sin el segundo se toma todo el riesgo direccional.

**Datos.** Gratis: GEFS y su repronóstico histórico, de NOAA en la nube. Verificar fechas de cobertura y hora real de publicación. Falta el segundo vencimiento de NG para replicar.

**Antecedente.** F-NG-EIA-CONTINUACION (NO_REPETIR) usa inventarios y precio. Ningún factor usa clima.

**Qué complementa.** Hueco E1. Correlación con índices esperable cercana a cero.

**Qué la mata rápido.** Aplicarla sin cambios a 2020–2026. Si el 10 % más frío no supera al 20 % y al 30 %, no hay mecanismo.

---

## 5. Reversión semanal del diferencial entre primer y segundo vencimiento (sin parentesco)

**Mecanismo.** El primer vencimiento absorbe la presión de flujos y el segundo reacciona después. El desajuste tarda una o dos semanas en cerrarse. Paga quien tiene que rolar o cubrirse ya en el contrato líquido.

**Regla (publicada).**
- Cada viernes, por mercado: rendimiento semanal del primero menos el del segundo.
- Ordenar. Comprar el diferencial en los 4 más negativos, venderlo en los 4 más positivos. Mantener una semana.
- "Primero" es el contrato con al menos un mes de vida.
- En nuestro caso: CL, NG, GC, SI y HG. Son pocos: usar la versión por mercado.

**Ventaja reportada.** [L] [Quantitativo, jun-2025](https://www.quantitativo.com/p/short-term-basis-reversal), réplica con otra fuente de datos, 39 mercados:
- Sharpe 1,45 y 19,2 % anual con 10 pb de costo semanal; sigue por encima de 1 con 20 pb.
- Correlación con el S&P: 0,01. Caída máxima −24,4 %.
- El paper original informa que funciona en 18 de 22 materias primas.

**Fuera de muestra y advertencias.** Es una réplica posterior con otros datos, no una prueba con dinero.
- El mismo autor publicó después un Sharpe 2,12 que un lector mostró inflado por cierres no simultáneos ([L] [Network Momentum](https://www.quantitativo.com/p/network-momentum)). Revisar aquí los cierres viejos del segundo vencimiento: un precio atrasado **fabrica** reversión.

**Costo contra movimiento.** Dos patas por mercado. En agrícolas y ganado el costo real puede superar 10 pb.

**Datos.** Falta el segundo vencimiento, con hora de cierre fiable. No confirmé fuente gratuita. Puede exportarse de la misma plataforma de donde salió el M1.

**Antecedente.** Ningún factor opera diferenciales entre vencimientos. F-MATERIAS-4-CONDICIONES-BRUTO es direccional e intradía.

**Qué complementa.** El Núcleo 3P en capital propio. Correlación casi nula reportada.

**Qué la mata rápido.** Entrar con un día de atraso. Si la ventaja desaparece, era precio viejo.

---

## 6. Desequilibrio de cierre como interruptor de las patas nocturnas

**Mecanismo.** Cuando hay venta apurada al cierre, los intermediarios se quedan con inventario y lo descargan al abrir Europa. Cobran por eso. Sin desequilibrio no hay nada que pagar.

**Regla.**
- Volumen firmado relativo (RSV) 15:15–16:15 en ES, con el signo de cada minuto: (compras − ventas) / total.
- Permitir las patas nocturnas (PÁNICO, C2VZ, POSCIERRE) sólo si el RSV está en el 20 % más vendedor de los últimos 252 días.
- Segundo interruptor: dispersión del RSV en 60 días por encima de su mediana de 3 años.

**Ventaja reportada y fracaso.** [L] [Fed de Nueva York, jul-2026](https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/):
- La suba de 02:00–03:00 pasó de 3,7 % anual a casi cero en 2021–2025.
- La dispersión del desequilibrio cayó de 6,5 % a 2,9 %. Si vuelve, debería volver el efecto.
- Los fondos cotizados que sólo tenían la noche cerraron en 14 meses.

**Contraste.** [L] [TraderInput](https://traderinput.com/research/edges/), unas 10.000 pruebas: la noche del Nasdaq sigue viva desde 2019 (+0,027 ATR, z 3,1), pero más débil el último año (+0,014). Un interruptor vale más que otra pata.

**Costo contra movimiento.** No suma operaciones: las quita. Es el hueco E3.

**Datos.** Los tenemos: volumen M1 de ES. El signo por minuto es una aproximación.

**Antecedente.** F-POSCIERRE-NOCHE-INDICES mira la caída de precio 15:55–16:45. F-C2VZ-GLOBEX-HOLDOUT-A6 pierde unas 3/4 del bruto en costo. Aquí se mide volumen firmado y se usa como condición.

**Qué complementa.** PÁNICO, C2VZ y POSCIERRE. No agrega diversificación: mejora calidad.

**Qué la mata rápido.** Que las noches permitidas no rindan más que las bloqueadas, dado el mismo VIX y la misma caída.

---

## 7. Futuro de índice caro o barato contra el contado (sin parentesco)

**Mecanismo.** Quien quiere apalancamiento compra futuros y los encarece. El intermediario cobra una tasa implícita más alta. Paga el inversor apalancado, y el exceso tiende a revertir.

**Regla.**
- Tasa implícita del futuro (con dividendos) menos la tasa libre de riesgo, por índice, los miércoles.
- Comprar los más baratos y vender los más caros, neutral. Mantener una semana.
- Versión temporal: corto en ES cuando su base está en el 20 % más caro de 3 años.

**Ventaja reportada (bruta).** [L, extracto] [Hazelkorn, Moskowitz y Vasudevan, JF 2023](https://kvasudevan.com/papers/hmv_bbb.pdf), 18 índices, 2000–2017:
- Sharpe 0,86 en sección cruzada y 0,69 temporal; las dos mitades dan 0,80 y 0,91.
- 10 pb semanales de base van seguidos de −38 a −51 pb la semana siguiente.

**Fuera de muestra.** No encontré prueba posterior a 2017.

**Costo contra movimiento.** Rotación semanal en índices líquidos: razonable. El riesgo es medir mal la base.

**Datos.** Faltan segundo vencimiento o contado sincronizado, dividendos esperados y tasas (éstas gratis). Un error de dividendos crea señales falsas alrededor del corte.

**Antecedente.** Ninguno sobre financiamiento implícito.

**Qué complementa.** Hueco E2: da cortos por precio de financiamiento, no por gráfico. Correlación baja con IBS por ser neutral.

**Qué la mata rápido.** Repetir en 2018–2026 con ES, NQ, RTY, DAX y Nikkei. Si con cinco índices no aparece el signo, no comprar más datos.

---

## 8. Subastas de deuda japonesa: presión antes y alivio después (sin parentesco)

**Mecanismo.** Los intermediarios venden futuros de bonos japoneses para hacer lugar a la subasta y recompran después. Paga el que toma la emisión.

**Regla (la transferencia es hipótesis mía).**
- Calendario del Ministerio de Finanzas, subastas de 10, 20, 30 y 40 años.
- El resultado sale 12:35 de Tokio: 22:35 NY en invierno y 23:35 en verano.
- Si la diferencia entre precio promedio y mínimo está en el 20 % peor de 2 años: vender NKD al minuto siguiente y salir 09:25 NY.
- Si es buena, la posición contraria. El 6J se mide aparte, sin fijar signo por el evento.

**Ventaja reportada.** [R] [Iwanaga, 2025](https://ideas.repec.org/a/eee/finlet/v86y2025ipes1544612325019294.html): los futuros de bonos rinden menos la noche y la mañana previas y se recuperan después; más fuerte con volatilidad alta. Sin cifras en el resumen. En la subasta débil del 20-ene-2026 el bono a 30 años subió 27 pb y ES cayó cerca de 1 %: es un caso, no evidencia.

**Costo contra movimiento.** 6J cuesta 1,15–1,2 ticks a esa hora según nuestra medición. NKD es menos líquido.

**Datos.** Calendario y resultados: gratis. Futuros de bonos japoneses: faltan.

**Antecedente.** Cero factores sobre bonos japoneses. F-SUBASTA-INTERRUMPIDA-L1-NO es otra cosa. Las subastas de EE. UU. no pagaron, y eso baja mi expectativa.

**Qué complementa.** Hueco E1, en horario asiático. Correlación baja por fecha y hora.

**Qué la mata rápido.** Movimiento medio 22:35–09:25 en días de subasta contra días comunes. Si no es mayor, no hay nada que operar.

---

## 9. Futuros del VIX: pierden valor mientras se tienen (sin parentesco; capital propio)

**Mecanismo.** Quien compra protección paga una prima que se consume al acercarse el vencimiento.

**Regla.**
- Vender un VXM el viernes 15:55 y recomprar el lunes 15:55. Sólo con VIX3M/VIX por encima de 1,05 y sin FOMC, IPC ni empleo en el medio.
- Tamaño por pérdida ante una suba de 50 % del futuro, no por ATR.
- La ventana de fin de semana es hipótesis a contrastar con la semana completa.

**Ventaja reportada.** [L] [TraderInput](https://traderinput.com/research/edges/): −0,046 ATR por día en 2005–2018 y −0,044 desde 2019 (z −3,3 y −3,0). Es uno de sus tres hallazgos de dirección.

**Lo que resta entusiasmo.**
- La regla semanal de la misma fuente ([L] [VIX Week Short](https://traderinput.com/research/strategies/vx-week-short/), neta): 950 operaciones, Sharpe 0,44, t 1,09; últimos dos años −0,22; caída máxima 47.500 USD por contrato.
- Esa regla nunca cruza el fin de semana. [L, extracto] Una tesis de Aalto (2025) ubica ahí casi toda la caída de la base. Las dos cosas encajan, pero son fuentes distintas.
- [L] [Quantpedia](https://quantpedia.com/strategies/exploiting-term-structure-of-vix-futures) reporta deterioro fuera de muestra en la estrategia de curva.

**Datos.** Liquidaciones diarias por contrato: gratis en Cboe. El M1 falta.

**Antecedente.** MONDAY_INTRADAY_SHORT_VOL_SVXY (propuesta, sólo lunes intradía) y F-IDEAS-BAJISTAS-Y-PRIMA-CBOE-NO. Cambia el instrumento y se cruza el fin de semana.

**Qué complementa.** Gana en mercados quietos (parte de E2). **Advertencia:** pierde cuando caen los índices, junto con IBS y PÁNICO. Su correlación en las colas sería alta. Tamaño chico.

**Qué la mata rápido.** Que viernes-lunes no concentre más caída por día que el resto de la semana en 2008–2026.

---

## 10. Bonos: vender los primeros días del mes

**Mecanismo.** Los índices de bonos alargan duración a fin de mes y los fondos compran. Después esa demanda desaparece.

**Regla.** Vender ZN o ZB el último día hábil a las 15:55 y cubrir el tercer día hábil a las 15:55. Medir esta pata **sola**, aparte de la compra previa.

**Ventaja reportada.**
- [L] [Robot Wealth, ene-2026](https://robotwealth.com/much-ado-about-variance/) opera las dos patas desde hace años: Sharpe cercano a 1, mala racha desde 2023 y 2025 con +15 % y Sharpe 1,8 netos. No separa la pata corta.
- [L] [Schwarz](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf), 1990–2018: +0,25 % en el bono a 10 años en los últimos 3 días; el resto del mes, cerca de cero. **Cero no es negativo:** apoya la compra, no el corto.

**Costo contra movimiento.** ZN y ZB cuestan 0,12–0,14 ATR. En tres días es tolerable.

**Datos.** Los tenemos.

**Antecedente.** F-FIN-DE-MES-TESOROS-TRES-SENALES y F-TESOROS-FIN-DE-MES-PREMUESTRA (compra). F-TOM-DURACION-4-PISTA-20261214 debe revisarse antes: no leí su detalle. Lo nuevo es sólo la venta posterior.

**Qué complementa.** La compra de fin de mes en bonos. Baja correlación con índices esperable, salvo en shocks de tasas.

**Qué la mata rápido.** Rendimiento de T+1 a T+3 no menor que el del resto del mes. Se ve en una tabla.

---

## 11. Demanda de los productos de VIX a las 16:00 y devolución posterior

**Mecanismo.** Los fondos de VIX compran o venden futuros hacia 16:15. Sus contrapartes se cubren vendiendo o comprando ES, y parte del impacto se devuelve.

**Regla.** Estimar la demanda a las 16:00. Si es compradora fuerte (20 % superior), comprar ES a las 18:05 y salir 09:55. No operar 16:05–16:15: es demasiado corto para nuestro costo.

**Ventaja reportada (bruta).** [L, extracto largo] [Bangsgaard y Kokholm](https://pure.au.dk/portal/en/publications/4d4a6ba1-a953-4db4-a8aa-8ac6d926de5c), jul-2012 a sep-2020 ([versión publicada, R](https://doi.org/10.1016/j.jbankfin.2025.107556)): la demanda predice ES 16:05–16:15, con R² fuera de muestra de 4,0 % en el modelo simple, y hay reversión parcial.

**Contraevidencia.** [R] Trabajos de 2021–2022 indican que el impacto se achicó. Además, la demanda es alta justo cuando el mercado cayó y el VIX subió: puede ser PÁNICO con otro nombre.

**Datos.** Patrimonio de los fondos: gratis en parte, sin confirmar historia completa. Futuros del VIX a las 16:00: faltan.

**Antecedente.** F-POSCIERRE-NOCHE-INDICES (+0,052 ATR, Sharpe 0,76) puede ser la huella de esto en el precio.

**Qué la mata rápido.** Que no agregue nada a POSCIERRE con igual caída.

---

## Descartadas, y por qué

| Idea | Motivo | Fuente |
|---|---|---|
| Última media hora en bonos y divisas | Real pero mínima: ZF 0,6 ticks, ZN 0,3, 6E 0,7 por día. Una tesis de 2025 (2008–2024) la da por inviable tras costos, sobre todo en bonos y divisas | [L] [TraderInput](https://traderinput.com/research/edges/), [R] [Aalto](https://aaltodoc.aalto.fi/items/1011f043-edd1-4cb2-9694-b1216d77561f) |
| Tamaño por pronóstico del rango a la primera hora | El pronóstico es muy bueno (R² 43–72 %), pero no da dirección, y ajustar tamaño por volatilidad ya salió mal acá (F-VOL-RUGOSA-PRONOSTICO) | [L] TraderInput |
| Gap bajista del VIX que se cierra | El hallazgo se sostiene (49,4 % contra 39,0 %), pero la ganancia bruta sería del orden del costo del futuro (cálculo mío) | [L] TraderInput |
| Ir contra el cierre la víspera del IPC | +2 años excelentes; a riesgo igual hasta 2024, t 0,10 en ES. Con empleo y PIB no funciona | [L] [TraderInput](https://traderinput.com/research/minor-systems/) |
| Ir contra el cierre de ZN la víspera de la Fed | t 1,10; negativa o plana en 9 de 19 años | [L] ídem |
| Impulso de apertura del NQ | t 4,68 publicado, pero gana casi igual eligiendo el lado al azar: la ventaja es sostener hasta el cierre. Falla en Dow y Russell. Pariente del ORB ya gastado | [L] [TraderInput](https://traderinput.com/research/strategies/opening-drive/) |
| Tres bajas seguidas y comprar la noche del ES | Pariente directo de PÁNICO; 13 operaciones por año; ninguna mitad pasa sola | [L] [TraderInput](https://traderinput.com/research/strategies/three-down-night/) |
| Día del mes y día de semana en 50 futuros | Bruto con Sharpe 0,50–0,75; neto cerca de −4,0 (semana) y −0,5 (mes) | [L] [The Retail Quant](https://theretailquant.cc/systematic-strategies/calendar-seasonality-futures-gross-alpha-vs-turnover) |
| Reuniones de la OPEP | Pocas al año. El FMI (101 reuniones, 1987–2019) no ve sesgo sistemático; dos estudios se contradicen sobre lo que sigue a un recorte | [L] [FMI](https://www.imf.org/-/media/files/publications/wp/2022/english/wpiea2022183-print-pdf.pdf.md), [R] [Demirer y Kutan](https://ideas.repec.org/a/eee/eneeco/v32y2010i6p1467-1476.html), [L] [informe 2009](http://www.hs-stat.com/projects/papers/report_opec_2009-10-29.pdf) |
| Prima del oro en Shanghái | Sin evidencia de que prediga COMEX; el estudio con Sharpe 1,56 correlaciona flujo y precio con posible mirada al futuro. SHFE ya está en nuestra lista | [L, extracto] [estudio 2025](https://doi.org/10.2991/978-94-6463-724-3_32) |
| Impulso en red entre activos | Sharpe 2,12 cae a 0,97 al quitar mercados con otro horario de cierre; la red no agrega nada | [L] [Quantitativo](https://www.quantitativo.com/p/network-momentum) |
| Reponderación anual de índices de materias primas | Una vez al año, 59–72 pb que se devuelven en una semana; otro trabajo no ve efecto | leído en la primera tanda |
| Reconstitución del Russell | Retorno del día cercano a cero y reversión desaparecida; efecto en acciones, no en el índice | ídem |
| Flujos a ETF apalancados como sentimiento | −1,14 % al mes siguiente en 2006–2019, pero un trabajo de nov-2026 dice que no predicen; mensual | [L, extracto] [Davies](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/846E44374D60D2760DFE5CE4B291F4EA/S0022109022000291a.pdf); arXiv 2611.01392 |
| Emisión corporativa y ZN/ZB | Mecanismo creíble, sin calendario histórico gratis ni cifras; bonos caros | notas de mercado |
| Subastas del Tesoro intradía | 0,7–1,2 pb de rendimiento en 6 horas: no paga | [L] [Fed NY SR1188](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr1188.pdf) |
| Comprar ES/NQ tras un pico semanal del VIX | Rechazada por sus autores: Sharpe 0,12 en 2000–2026 | open-familyoffice.com |

## Reportes de fracaso útiles

- **ORB simple de 15 minutos en NQ.** [L, vía [espejo de r/algotrading](https://r.datuan.dev/r/algotrading/)] −98,8 % en 2016–2020 y +315,8 % en 2022–2026 con las mismas reglas. Aun en el tramo ganador, la cuenta cayó 58 % en siete semanas: ninguna evaluación lo sobrevivía.
- **Nivel medio de la sesión, regla del 80 % y perfil de volumen.** [L] [20.241 pruebas en 11 futuros](https://traderinput.com/research/mid-trade/) y ninguna se sostuvo; la [regla del 80 %](https://traderinput.com/research/80-percent-rule/) acierta 50,0 %. Coincide con nuestra sección D.
- **Dejar una estrategia por una mala racha.** [L] Robot Wealth abandonó la de bonos en 2023 y se perdió 2025. Conviene fijar antes la regla de salida.
- **Gas por modelos del tiempo.** [L] HFI Research: la ventaja frecuente se apagó en 2019–2020.

## Lo que no pude cubrir

- **Foros:** poca cosa verificable. Elite Trader y NexusFi devolvieron diarios de seguimiento de tendencia y material general, sin reglas concretas con resultados. No obtuve hilos útiles de QuantConnect, Wilmott, QuantStackExchange ni X.
- **Fixings de divisas recientes (2022–2026):** la última búsqueda fue rechazada y no la repetí. La idea 2 queda sin contraste de decaimiento posterior a 2012.
- Los datos marcados "gratis" son fuentes públicas conocidas; no descargué ninguno ni verifiqué cobertura.

## Orden de prueba sugerido

1. Con datos en mano: tablas descriptivas de 3, 10 y 6.
2. Con descarga pública chica: 1 (Tesoro y RRP). La 2 no necesita descarga.
3. Con descarga grande: 4.
4. Un solo pedido de datos, segundo vencimiento, habilita 5, 7 y la versión original de 4. Es la compra o exportación con más retorno.
