# ¿Cuáles de las cuatro pistas aguantan en datos que no las eligieron?

Estado: EXPLORACION, sólo DESC, 2026-12-25. Nada confirmado. Reglas, dato principal y vara escritos antes en `LECTURA.md`. Ningún parámetro nuevo; 43 cortes medidos (6 controles, 34 previstos y 3 agregados después).

**Respuesta: ninguna se sostiene. Tres quedan débiles y una cae.** En los cuatro datos principales la ganancia bruta fue de cero a chica y ninguna pagó su costo con claridad.

| Pista | Publicado, neto (t) | No visto: ops | Bruto (placebo, p) | Neto de hoy (t) | Sin 10 mejores días | Veredicto | Esperar |
|---|---:|---:|---:|---:|---:|---|---:|
| 1 Reversión de día | +0,151 ATR (2,7) | 273 | +0,049 (−0,009; 0,12) | +0,020 (0,4) | −0,085 | **Débil** | 40 %: +0,06 |
| 2 Devolución del cierre | +0,071 ATR (2,5) | 450 | −0,007 (−0,002; 0,57) | −0,041 (−1,2) | −0,088 | **Cae fuera de EE. UU.** | 0 a 10 % |
| 3 TEMPORADA tras caída | +0,065 ATR (1,4) | 229 | +0,023 (−0,002; 0,33) | −0,022 (−0,4) | −0,098 | **Débil, al borde de caer** | 0 |
| 4 RUPTURA_NY BTC y ETH | +36,0 pb (2,5) | 371 | +9,5 (4,4; 0,34) | −3,0 (−0,2) | −39 | **Débil** | 17 a 31 %: 6 a 11 pb |

t sobre la suma por día (la del publicado también está rehecha así). «Esperar» junta lo publicado, ya corregido por haber sido elegido, con lo no visto. Sirve para planear, no es una medición.

**Control.** El código reproduce lo publicado: reversión 481 operaciones, +0,1515 y t 2,74; TEMPORADA 369, bruto +0,092 y neto +0,065; RUPTURA 370, bruto 48,5 y neto 36,0; con funding, 137 a +69,4 y 125 a +1,7. DEVUELVE da los cuatro netos por índice.

## 1. Reversión de día
- **El encargo no se podía cumplir con velas diarias.** La mitad que decide es la caída de 15:30 a 15:50, y eso pide minutos. No encontré minutos de índices de EE. UU. anteriores a 2006. Por eso la regla entera se midió en DAX, CAC, SMI, FTSE, Nikkei y ASX (2013/2016 en adelante), cada uno en su rueda.
- Afuera el orden es el mismo pero mucho más chico: con las dos condiciones +0,020; sobreventa sola −0,008; caída al cierre sola −0,054. Ganan FTSE y Nikkei; ASX, DAX y SMI pierden.
- La ventaja entera (+0,151) queda excluida afuera: el techo de 95 % es +0,112. La mitad no queda excluida.
- **Media regla en diario** (sobreventa, apertura a cierre): en SPY, DIA, QQQ, IWM y MDY hasta 2005, 1.206 operaciones, bruto −0,034, igual que cualquier día (−0,038). En nueve sectores, −0,013. La sobreventa sola no pagaba de día. No dice nada sobre la caída del cierre.

## 2. Devolución del cierre
- DAX y SMI, los únicos sin mirar, dan bruto cero. Los otros cuatro, que ya habían fallado en la tanda original, repiten: bruto +0,023, neto −0,005. Compras y ventas, las dos en cero.
- El techo de afuera (+0,016) queda debajo de la mitad de lo publicado. No es un efecto general de los cierres.
- En NQ, ES, YM y RTY no hay dato nuevo permitido. Puede existir sólo ahí, por flujos propios de EE. UU., pero esa explicación es posterior.

## 3. TEMPORADA tras caída
- FTSE y SMI desde 2016: bruto +0,036, neto −0,006, y son las mismas fechas que la eligieron. Japón 2011–15: −0,178 con 21 operaciones (horquilla supuesta de 10 pb).
- Diario 1990–2005, siete índices de afuera, 1.575 operaciones: bruto +0,001. En los mismos cuatro mercados que la eligieron, −0,014. En EE. UU., igual que el placebo.
- La condición de caída no agrega en lo viejo: temporada sin caída da +0,035 bruto y con caída cero. Es lo contrario de lo publicado.
- Por la letra de la vara no cae: el techo con todo junto (+0,033) roza la mitad de lo publicado (+0,032). En la práctica no hay nada que operar.

## 4. RUPTURA_NY
- BTC y ETH 2013–2019: tres de siete años a favor. BTC solo, −10 pb; ETH desde 2016, +14. Con las comisiones de entonces, −31 pb.
- **A favor:** en diez altcoins el bruto se parece al publicado. En 2018–2021 +46,0 pb (p 0,003), neto +25,5 (t 1,3). En 2022–2026 +47,7 (p 0,002), neto +27,2 (t 1,7); este último corte se agregó después y sus fechas son las que eligieron la regla.
- **Eso casi no es evidencia aparte:** la correlación por día con BTC y ETH es 0,88 y 0,74. Los días en que BTC o ETH también rompieron dan +85 y +66 pb brutos; sin ellos, −45 y +3. No sirve de filtro: esa ruptura puede llegar después de la entrada.
- Pesando cada día igual, las altcoins dan bruto +4 y −2 pb. La ganancia sale de pocos días en que rompe todo el mercado, y para cobrarla hay que abrir muchas posiciones juntas.
- **La propia pista publicada depende de pocos días:** sin sus 10 mejores, +36,0 baja a +2,2 pb. Con funding bajo, +69,4 baja a −8,2.
- **El filtro de funding no se repite:** en altcoins 2020–21 el funding alto gana más (+89 contra +58 bruto, t −0,6). En 2022–26 va a favor (+61 contra +38), sin distinguirse del azar. No usarlo para decidir.
- No se pudo medir el funding antes de 2019: BitMEX rechaza la conexión desde acá.

## 5. Cuánto queda y cuánta evidencia hay de verdad
| Pista | Tras corregir la selección | No visto (± error) | Las dos juntas (± error) | Fracción |
|---|---:|---:|---:|---:|
| Reversión | +0,101 | +0,020 ± 0,056 | +0,061 ± 0,039 | 0,40 |
| Devolución | +0,030 | −0,041 ± 0,034 | +0,002 ± 0,022 | 0,02 (0,07 con los seis) |
| TEMPORADA | 0 | −0,022 ± 0,052 | −0,010 ± 0,035 | 0 |
| RUPTURA | +11,6 pb | −3,0 ± 18,8 | +6,2 ± 11,4 | 0,17 (0,31 con altcoins 2018–19) |

- La corrección supone que sólo se publicó lo que pasó t 2. Se buscó entre 120 y 436 variantes, así que es suave: la fracción real puede ser menor. Si se cree que lo de afuera no informa sobre EE. UU., la reversión quedaría en 0,67; es el techo, no el plan.
- **No son cuatro apuestas.** Las 273 operaciones de reversión de afuera están todas dentro de devolución: valen una sola vez. Contando tres apuestas distintas, la evidencia nueva junta da z −0,8.
- **Tampoco son tantas operaciones.** Por coincidir en el día, las 481 de reversión valen como 170 y las 1.546 de devolución como 583.

## Límites
- Otra bolsa u otra época no es lo mismo que el mismo mercado. Un cero afuera baja la confianza, no prueba que falle en NQ hoy. La prueba directa es REP o el papel, y acá no se tocó ninguno.
- Poca potencia: con el error medido en RUPTURA, media ventaja se habría visto con t cercano a 1.
- DAX M1 trae sólo precio de compra (horquilla supuesta). En diario, TEMPORADA se mide de cierre a cierre, que incluye la noche. Los índices diarios de contado no se pueden operar al precio del cierre.
- Las altcoins son sobrevivientes grandes, aunque la lista incluye perdedoras. Son precios de contado, no del perpetuo.
- Costos de época de ETF y cripto: supuestos míos, escritos antes de medir.

## Qué sigue
1. **Planes de HyroTrader:** calcular RUPTURA con un cuarto de la ventaja, no con la mitad, y decidir la cuenta con COMBO sola. El «casi doble» no tiene apoyo afuera. No recalculé ese plan.
2. **Reversión:** es la única que conviene seguir en papel, dentro de DEVUELVE, a 40 % de lo medido.
3. **Devolución fuera de los días de sobreventa, y TEMPORADA tras caída:** no ponerles riesgo.
4. No gastar REP en ninguna: a estos tamaños no tiene potencia.

Reproducir: `bajar_cripto.py` (binance, bitstamp, coinbase, reciente), `cripto.py`, `indices.py`, `temporada.py` y `resumen.py`; cada uno dice sus argumentos. Tablas `TABLA_*.csv`, `CONTRACCION.csv`; operaciones `OPS_*.csv`; `SERIE_DIARIA.csv` tiene la suma por día de los cuatro datos principales.
