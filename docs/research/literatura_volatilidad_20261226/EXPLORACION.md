# Literatura: patrones intradía según volatilidad, liquidez y creadores de mercado

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta:** ningún trabajo publica una ventaja neta en futuros que podamos copiar. Los efectos existen en bruto, son del orden del costo y casi todos ya se midieron acá. Quedan seis ideas sin ficha. **Empezar por la 1 (RSI de 5 días sobre la ruptura del Nasdaq y el módulo V)**: usa operaciones que ya tenemos y el estudio da un signo claro.

**Qué se miró:** 20 trabajos: unos 10 leídos en parte y el resto sólo en resumen o reseña. No se corrió ninguna prueba nueva. Sí se leyeron unas 60 celdas del mapa DESC de `miedo_busqueda_20261226` (7.680 celdas) para no proponer algo ya contestado. Unidad: ATR = rango medio de 20 sesiones. Hora de Nueva York.

## Las seis, en orden
| # | Idea | Mercado | Lo publicado | Neto publicado | ¿Medida acá? |
|---|---|---|---|---|---|
| 1 | La ruptura paga más tras caídas (RSI bajo) | NQ, ES | Cada punto de RSI(5) resta 3,25 pb diarios a la estrategia (p 0,001). SPY 2007 a inicios de 2024 | Estrategia base: 19,6 % anual, Sharpe 1,33, con costos de acciones. El corte por RSI no trae neto | No como filtro de RSI. VIX, GEX y 70 filtros web, sí |
| 2 | DEVUELVE sólo con gamma negativa | ES, NQ, YM, RTY | El empuje de cobertura tarda en deshacerse hasta las 15:30 del día siguiente; el de ETF apalancados, hasta las 10:00. Acciones, 2012-2019 | No hay | DEVUELVE sí, el cruce con GEX no lo encontré |
| 3 | DEVUELVE en la hora de cierre propia | ZN, ZB, CL, NG, GC, SI, HG | La última media hora se revierte en 1 a 3 días en acciones, bonos y materias primas. Más de 60 futuros, 1974-2020 | No hay: los autores no descuentan costos | Sólo con 15:30-15:55, que no es el cierre de estos mercados |
| 4 | Noche grande y volatilidad alta: seguirla | CL, NG | La noche predice la última media hora. USO 2006-2018 | No hay | **A medias: ya se ve en el mapa**, sin ficha ni vecinas |
| 5 | Inventarios: 10:30-11:00 anticipa 15:30-16:00 | CL | Sharpe «19,54» en días de informe contra 9,28 en los otros; parece estar en %, o sea 0,20. USO 2006-2019 | No hay | Sólo con salida 14:29, miércoles fijo y sin volatilidad |
| 6 | Inventarios: ir contra el exceso inicial | CL, NG | La reacción dura unos 25 minutos y el precio «revierte rápido» | No hay cifra en el resumen | No. Lo medido es seguir el movimiento |

## Reglas para la ficha
Todas: señal con velas cerradas, entrada en la apertura de la vela siguiente, planas antes de 16:40. «Volatilidad alta» = `VOLATILIDAD_PROPIA` (30 % más alto de 250 sesiones). **Las horas y umbrales que no están en la tabla de arriba son propuesta mía, no del estudio.**

**1. RSI sobre la ruptura.** RSI de 5 días con cierres de 15:59 hasta ayer. Mismas operaciones de la ruptura NQ con contexto y de V; comparar tercios fijados con el pasado. Predicción única: paga más con RSI bajo.
- Control: los RSI de otras fechas, y el mismo corte dentro de días con VIX parecido.
- Fracasa si: es el VIX disfrazado (ya se midió VIX y GEX como filtro y no sirvieron); el efecto es de SPY y no de NQ; deja muy pocas operaciones. Los autores usan RSI como sustituto de gamma, no miden gamma.

**2. DEVUELVE con gamma.** Ayer: movimiento de 15:30 a 15:50 mayor a 0,15 ATR, **en el mismo sentido que el día hasta las 15:30**, y GEX negativo del cierre **anterior** a ayer. Hoy: en contra, 09:31 a 15:29. Segunda lectura: salir 10:00 (parte de los ETF).
- Control: GEX positivo, igual VIX. Sin eso no se aprende nada: DEVUELVE ya paga con VIX > 22.
- Fracasa si: GEX y VIX marcan los mismos días; quedan menos de 100 días; el efecto es de acciones sueltas y en índices no está. Baltussen sólo encuentra el empuje con gamma negativa, pero no prueba nuestra devolución de día.

**3. Cierre propio.** Tramo de ayer: ZN y ZB 14:30-15:00; CL y NG 14:00-14:30; GC, SI y HG 13:00-13:30. Si supera 1 desvío de 60 sesiones, hoy en contra desde 09:31 hasta el inicio del mismo tramo. Correr con y sin volatilidad alta.
- Control: un tramo igual de largo una hora antes.
- Fracasa si: el costo lo tapa (en ZN y ZB es 0,12-0,13 ATR según `opus_tesoros_20261222`, casi descarta los bonos); la vuelta ocurre de noche, antes de entrar. En el mapa, energía con el tramo 15:30-15:55 **sigue** en vez de volver (−0,056 neto en contra, vol. alta).

**4. Seguir la noche en energía.** Movimiento de 18:05 a 09:30 mayor a 1 desvío de 60 sesiones y volatilidad alta: a favor, 09:31 a 14:00.
- Lo que ya muestra el mapa, DESC: 266 ops, bruto +0,079, **neto +0,060, t 1,8**; antes de 2020 +0,054, desde 2020 +0,068. Con volatilidad baja −0,039. Salida 15:30 +0,069; 15:55 +0,067; 12:00 +0,031.
- En contra: **con umbral de 0,5 desvíos da cero** (541 ops), y con VIX > 22 pierde (−0,029). Es una celda entre 7.680 y puede ser un pico. La auditoría de ENERGIA_AL_REVES bajó +0,047 a cerca de +0,01 por esta misma razón.
- Primero: umbrales 0,75, 0,9, 1,1 y 1,25, sin el 9-mar-2026 y sin los 10 mejores días. Si no hay meseta, se cierra.
- La versión contraria, **ir contra la noche en energía, queda descartada** por el mismo mapa: −0,098 neto.

**5. Inventarios, última media hora.** Fecha y hora reales de publicación (los feriados la corren). Movimiento 10:30-10:59 mayor a 0,2 ATR y volatilidad alta: a favor, 15:30 a 15:59.
- Control: misma regla en días sin informe.
- Fracasa si: el efecto es del cierre del ETF y no del futuro, que liquida 14:30; el costo se come media hora de recorrido (con salida 14:29 dio bruto −0,016 y neto −0,033); hay sólo unos 15 días de volatilidad alta por año antes del umbral.

**6. Contra el exceso del informe.** Movimiento de 10:29 a 10:34 mayor a 0,3 ATR: en contra a las 10:35, salida 10:55 (la reacción dura 25 minutos) y, aparte, 11:30.
- Control: movimiento igual de grande a la misma hora sin informe.
- Fracasa si: el rebote termina en segundos; el spread se abre justo ahí (hay que medirlo); no hay ventaja en NG, donde seguir los movimientos grandes dio bruto +0,034 R, o sea al revés. Es la más floja.

## Lo que ya está cerrado o no se puede
| Idea y fuente | Qué dice | Situación acá |
|---|---|---|
| Momentum de última media hora (Baltussen) | Sharpe bruto 0,87 a 1,73 por clase | `F-EOD-MOM-M1-FRICCION`: pierde neto |
| Cuándo falla (Rosa 2022) | **Desaparece fuera de muestra**; sólo mejora con umbral en señales fuertes | Última hora en días extremos: `F-IDEAS-MASIVAS-LOTE1-NO` |
| Deriva de madrugada tras cierre vendedor (Boyarchenko) | Neto Sharpe 1,1, 2004-2020, 01:30-03:30. El único neto en futuros | `F-DERIVA-APERTURA-EUROPEA-APAGADA`: neto −0,096 R |
| Contra la noche en futuros (Kosowski y otros) | 0,17 % diario en materias primas, 0,25 % en índices, 1982-2014, cartera de compras y ventas, sin costos. En acciones cae de 0,36 % a 0,11 % con un minuto de demora | El mapa no lo muestra en energía ni en metales |
| Petróleo de China contra la noche (Wen 2021) | Más fuerte con volatilidad alta y poca liquidez | Es por su horario partido; en CL y NG, al revés |
| ETF apalancados (Todorov, Lenkey, Moerke) | Empujan la base; efecto **decreciente** y chico según la revisión de 2024 | Energía e índices: cerrados |
| Rebalanceo 60/40 (Harvey) | 16-17 pb al día siguiente, Sharpe neto cerca de 1, 1997-2023 | `F-IDEAS-MASIVAS-LOTE1-NO`, `F-REZAGO-FIN-MES-INDICES-REP-NO` |
| Gamma de vencimiento diario (Fontaine y otros) | 1 a 3 pb entre extremos; los autores dicen que **no es operable** | No vale la ficha |
| ETP de VIX, 16:05-16:15 (Bangsgaard) | Explica 4,6 % de esos diez minutos | Faltan patrimonio y flujos por fondo |
| Presión en la liquidación (Ready) | Vuelve en los 5 minutos siguientes | Flujos de hora fija: cerrados |
| Vuelta tras la Fed (Boguth) | Se devuelve a lo largo del ciclo entre reuniones | Es de semanas, no sirve intradía |

## En contra de esta nota
- De varios trabajos sólo se pudo abrir el resumen: Rosa, Wen 2020, Wen 2021, Geman y Li, Lenkey, Todorov (parcial). Bangsgaard y los cortes de demora de Kosowski salen de una reseña.
- La unión de cada resultado con una regla M1 es interpretación mía.
- «No medida» significa que no apareció en `FACTORES.jsonl` ni en las notas de diciembre revisadas con grep.

## Qué sigue
1 y 2 primero: son cortes sobre operaciones existentes. Después 4, sólo la prueba de vecinas. La 3 sin bonos si el costo no da. 5 y 6 comparten calendario; hacerlas juntas o dejarlas.

Factores propuestos (sin escribir): `F-LIT-CONTRA-NOCHE-ENERGIA-NO` (NO_REPETIR, −0,098 neto con vol. alta) y `F-LIT-SEGUIR-NOCHE-ENERGIA-VOL-ALTA` (EN_SEGUIMIENTO, +0,060, t 1,8, sin meseta en el umbral).

## Fuentes abiertas
- Zarattini, Aziz y Barbon 2024: https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content
- Baltussen, Da, Lammers y Martens 2021: https://doi.org/10.1016/j.jfineco.2021.04.029
- Moerke, tesis: https://plexusinvestments.com/site/wp-content/uploads/2024/04/Moerke_Dissertation.pdf
- Wen y otros 2020: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3553682 · Wen, Indriawan, Lien y Xu 2023: https://law-journals-books.vlex.com/vid/intraday-return-predictability-in-947273500
- Xu, Bouri, Saeed y Wen 2020: https://pmc.ncbi.nlm.nih.gov/articles/PMC7480318/ · Wen, Wang y Zhang 2021: https://ideas.repec.org/a/eee/ecmode/v96y2021icp209-219.html
- Geman y Li 2018: https://ideas.repec.org/a/rsk/journ2/5728636.html · Ye y Karali 2016: https://ideas.repec.org/a/eee/eneeco/v59y2016icp349-364.html
- Rosa 2022: https://onlinelibrary.wiley.com/doi/10.1002/fut.22375 · Boyarchenko, Larsen y Whelan: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf
- Kosowski y otros: https://www.cicfconf.org/sites/default/files/paper_357.pdf · reseña: https://paperswithbacktest.com/strategies/market-closure-and-short-term-reversal
- Todorov 2024: https://doi.org/10.1093/rof/rfad038 · Lenkey 2024: https://doi.org/10.3934/qfe.2024031 · Ready y Ready 2021: https://robertready.github.io/files/ready_ready_order_flows.pdf
- Harvey, Mazzoleni y Melone: https://www.nber.org/system/files/working_papers/w33554/w33554.pdf · Fontaine y otros: https://www.jean-sebastienfontaine.com/papers/0dte-options-volatility.pdf
- Bangsgaard y Kokholm 2025: https://paperswithbacktest.com/strategies/the-stock-market-impact-of-volatility-hedging-evidence-from-end-of-day-trading-by-vix-etps · Boguth y otros: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4131740
