# Doce agentes Opus: qué quedó en pie y qué da junto en una cuenta Lucid

Estado: EXPLORACION (sólo DESC; nada confirmado). `medir.py`, números en `MEDIDAS.json`. Detalle por tema en `docs/research/opus_*_20261222/`.

**Se miraron 29.851 variantes en 12 temas.** Tres verificadores rehicieron 12 candidatas con código propio: 5 se sostienen y 7 son débiles. Las 4 intradía que se sostienen están en el motor común (`edgelab/sdk/senales.py`), medidas ahí de nuevo:

| Pata | Señal del motor | Neto R | Sharpe | 2022-2026 neto R | Días por mes |
|---|---|---|---|---|---|
| Noche tras caída después del cierre (4 índices, 18:30-09:25) | `POSCIERRE` | 0,052 | 0,76 | 0,055 | 4,5 |
| Yen tras desinfle de un pico de volatilidad (18:30-15:55) | `DESINFLE_VOL` | 0,217 | 0,98 | 0,286 | 2,3 |
| Yen tras un choque de SPY de 2 desvíos | `CHOQUE_SPY` | 0,192 | 0,64 | 0,109 | 1,4 |
| Índices rezagados en los últimos 7 días del mes | `REZAGO_FIN_MES` | 0,238 | 0,99 | 0,308 | 0,7 |

El motor usa historia continua para los percentiles, como en vivo: las dos del yen dan algo menos que en los informes de los agentes (0,256 y 0,251).

**Juntas:** 7,0 días por mes, Sharpe 1,20 (1,32 desde 2022), caída máxima 7,2 R. Con IBS de una entrada, 8,3 días y 1,28. Correlaciones mensuales bajas, salvo las dos del yen (0,42).
**En LucidFlex 50K a 500 USD por R**, con la ventaja a la mitad: cobra el 18 % en unos 150 días, contra 6,5 % sin ventaja. IBS sola, 0,2 %. Con stop en todas, 17 %.

**Límites:** cada pata se eligió en DESC entre cientos o miles, así que estos Sharpe están inflados. `POSCIERRE` queda en el límite al descontar su búsqueda y con costo adverso baja a 0,037 R. `REZAGO_FIN_MES` tiene unos 30 meses activos. Las dos del yen comparten parte del mecanismo.

**Swing y capital propio:** `FC84` en cripto se sostiene (Sharpe 2,10; vecinos 1,61; con más liquidez 1,04), pero no se demuestra mejor que CRIPTO_COMBO y un pariente ya falló en REP.

**Correcciones a lo anterior**
- Cripto 4H/8H de Antigravity: sus 10 pb son ida y vuelta (5 por lado, menos que la comisión) y su reloj es 04/12/20 UTC, no 00/08/16. Con costo real, 1,04 y 1,18; en 00/08/16, 0,73 y 0,18.
- `vix9d_open` es igual al cierre del mismo día en 2011-2013, y `vix1d_open` en 2022 y parte de 2023: usarlos en la apertura mira el futuro. Ninguna señal del repo los usa.
- DAX en horario de EE. UU.: elegir los días de la semana era sobreajuste (p 0,14 al descontarlo).
- Minutas de la Fed: el Libro Beige, con la misma regla, pierde. Baja la confianza en esa pata.

**Resultado (2026-12-22):** la única lectura de REP dio neto -0,005 R por día y Sharpe -0,07: **no replica** (`docs/research/canasta_4p_rep_20261222/RESULTADO.md`). Los números de arriba quedan como registro de lo que se vio en DESC.
Aporte al referente: patas distintas suman donde afinar IBS no sumó.
