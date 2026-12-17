# RUPTURAS-HISTORIA: ruptura de 3 h de USDJPY antes de 2016, la misma regla en EURUSD y el Donchian de oro en XAUUSD CFD — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas (C1, C2, C3) en la familia `RUPTURAS_HISTORIA` (campaña `RUPTURAS_HISTORIA_20261212`), más un control
de lectura (CTRL) que no es hipótesis. Etapa EF2 (sólo DESC).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/profundizar-rupturas-ath-20261212`. Escrito y committeado antes de correr nada sobre datos reales.
Pedido: Nico, 2026-12-12 («También fijate si se puede profundizar en las estrategias de rupturas del usdjpy y o las más prometedoras de
algotradinghub»), con la nota del coordinador: elegir 3–6 por bruto propio en DESC frente al costo, medir en Kaggle sólo DESC con puerta
de costo, E0 por clase y placebo de fechas corridas; no leer REP salvo que algo pase DESC con claridad, y avisar antes.
Definición congelada: `tools/rupturas_historia_motor.py` (reglas, llenados, E0) y `tools/kaggle_rupturas_historia_20261212.py` (lectura,
costos, cuaderno), tests `tests/research/test_rupturas_historia_motor.py`, todo en el mismo commit que este pre-registro.

## Qué se eligió y por qué (inventario)
Lo ya medido no se vuelve a medir: las 19 plantillas de AlgoTradingHub (cuenta de Nico, sólo lectura: plantillas sin backtests propios)
ya pasaron por DESC y REP en `ath_plantillas_20261209` (IBS-NQ y Donchian oro → FORWARD_REGLA; TT-NQ → FORWARD_LO_MAS_SIMPLE; Go Long,
RSI+EMA, TJR, FU Retest, viernes-lunes refutadas; RB-USDJPY 03–06 refutada por el placebo de hora; DRB-USDJPY refutada; RB-DE40 sin
potencia; TT-DE40 con ≈ 130 operaciones, fuera por la regla de Nico de no operar con pocas). La ruptura de 3 h de USDJPY
(`usdjpy_ruptura3h_20261211`) gastó su REP (+0,070 R, p 0,107, SIN_POTENCIA) y dejó escrito el siguiente paso: «más historia previa a
2016 en otra fuente». El IBS en Nikkei (plantilla JP225 sin medir por falta de datos) ya tiene antecedente: Carril 2 en 8 índices
extranjeros con Yahoo D1 (F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO-B: «IBS débil» afuera, nada supera al placebo desde 2009); no entra.
Quedan tres pruebas con datos que ninguna de estas reglas vio, en `nicolasbuttaro/edgelab-sqx-m1` (Dukascopy M1 desde 2003-05-05):
- **C1 RUPTURA3H-USDJPY 2003-05 → 2015-12, DESC.** La regla congelada del pre-registro de 2026-12-11, sin cambios, sobre 88 meses DESC
  que nunca miró. Es exactamente el siguiente paso del factor F-USDJPY-RUPTURA-3H.
- **C2 RUPTURA3H en EURUSD 2003-05 → 2026-09, DESC.** La misma regla, transferida dentro de la clase FX (162 meses DESC). Nunca medida.
- **C3 DONCH (AlgoTradingHub) en XAUUSD CFD 2003-05 → 2026-09, DESC.** La regla de `ath_lote2.regla_donch` congelada, en el venue que se
  opera (CFD), con 2003–2005 de historia previa a GC. Es el siguiente paso de F-ATH-DONCHIAN-ORO-ACIERTO-REV («paridad con XAUUSD CFD»);
  `donch_transfer_20261209/PARIDAD_XAUUSD.md` sólo verificó fechas y lados contra la plataforma en 4 meses, no el resultado.
- **CTRL RUPTURA3H-USDJPY 2016 → 2026-09, DESC** (ya leído con bid/ask real: canasta +0,035 R neto). Sólo mide cuánto se aparta la lectura
  con bid y spread constante; no cuenta en la familia ni decide nada.

## Justificación económica
Ruptura de rango en FX: el rango de las horas previas concentra órdenes stop y de límite de los participantes; al romperse, la ejecución
de stops y el reacomodo de posiciones empujan el precio (Osler 2003, «Currency orders and exchange rate dynamics»; Osler 2005, stop-loss
cascades). El efecto debería existir antes de 2016 y en EURUSD si es mecanismo y no un accidente de USDJPY 2016–2026. Donchian en oro:
seguimiento de tendencia por flujos lentos (Moskowitz, Ooi y Pedersen 2012); si la ventaja de GC es del oro y no del contrato, aparece
en el CFD y en los años previos a 2006.

## Cómo podría refutarse
- C1: R neto por operación ≤ 0 en 2003–2015 contradice que la ruptura de 3 h sea un mecanismo estable: el factor pasa a «solo
  2016+, posible régimen» y el forward pierde prioridad.
- C2: R neto ≤ 0 en EURUSD dice que no transfiere dentro de FX (como el Donchian no transfirió a otros futuros, F-DONCH-SOLO-ORO).
- C3: R neto ≤ 0 en XAUUSD CFD dice que la ventaja de GC no sobrevive al venue que se opera (o al costo del CFD).
- La lectura misma queda en duda si CTRL se aparta en más de 0,05 R por operación del +0,035 medido con bid/ask real; entonces C1 y C2
  se reportan como NO_CONCLUYENTE por lectura, sea cual sea su signo.

## Reglas (congeladas en `tools/rupturas_historia_motor.py`)
- RUPTURA3H (C1, C2, CTRL): idéntica a `docs/research/usdjpy_ruptura3h_20261211/PREREGISTRO.md` y a `tools/ath_rb_usdjpy.un_dia`: hora
  del servidor = Nueva York + 7 (la de la CSV de SQX, K58); para m0 de 03:00 a 12:00 (10 horas) el rango es máximo y mínimo bid de las
  180 velas previas (≥ 144 presentes); OCO compra stop si ask ≥ máximo, venta stop si bid ≤ mínimo; las dos en la misma vela cuenta
  perdedora; stop en el lado opuesto; sin objetivo; cierre a m0 + 12 h; huecos llenan en la apertura. R = ancho del rango. Canasta =
  promedio de todas las operaciones. Única diferencia de lectura: la CSV trae sólo bid, así que ask = bid + spread constante declarado.
- DONCH (C3): idéntica a `tools/ath_lote2.regla_donch` (canal de 175 velas H1 desplazado 2, cierre M1 fuera del canal, stop 0,5 %,
  objetivo 1 %, trailing 0,1 % desde +0,5 %, lado bloqueado hasta cruzar el medio, «sólo sin posición»). Diferencias declaradas: el canal
  se arma dentro de cada tramo DESC contiguo (no usa precios de meses que no son DESC) y una posición abierta al final de un tramo se
  cierra al último cierre del tramo (el original podía seguir en REP); días = día del servidor (Nueva York + 7, empieza a las 17:00 NY).
- Costos (K33, estimados declarados; `edgelab/costos.py` no tiene CFD de FX ni de oro): comisión FTMO 5 USD por lote ida y vuelta
  (ftmo.com/en/symbols, consultado 2026-12-11 en el pre-registro de RUPTURA3H) más desliz 0,2 pip por pata → USDJPY 1,2 pip base y
  1,95 adverso (los mismos del pre-registro original), EURUSD 0,9 y 1,4. Spread estimado (no viene en la CSV): USDJPY 2003–2015 1,0 pip
  base y 2,0 adverso; USDJPY 2016+ (CTRL) 0,5 y 1,0; EURUSD 0,6 y 1,2. Oro: fricción ida y vuelta (spread + comisión + desliz) =
  máx(0,03 % del precio, 0,50 USD por onza) base y máx(0,06 %, 1,00 USD) adverso; el piso pesa en 2003–2006 con el oro a 350–600 USD.
  Se reporta además el bruto sin spread (C1, C2) para la puerta de costo.

## Decisión (antes de mirar)
- E0 por hipótesis (cada una es la canasta de su clase: FX para C1 y C2, metales para C3): serie mensual del R neto base sumado por mes
  en todos los meses DESC del período; 2000 placebos de corrimiento circular de los días de las operaciones (como `banco_tenencia.e0`:
  corrimiento de 20 a n − 20 días DESC, misma hora de entrada y salida en el día corrido, o mismas velas de tenencia en el Donchian, mismo
  lado, misma unidad y costo); p_info = proporción de placebos con media mensual ≥ la de la regla; p_neto = t de una cola sobre la serie
  mensual neta. Gana si p_info ≤ 0,05 y p_neto ≤ 0,05; p_e0 = máx(p_info, p_neto). Semilla 20261212 + orden.
- Multiplicidad: BH q 0,10 sobre las 3 (C1, C2, C3); una con n < 30 entra con p = 1.
- Pasa en DESC: gana E0, sobrevive a BH y su R neto adverso por operación es > 0. Una que pasa queda pre-registrada para su REP sin leerla
  y se le avisa a Nico antes de abrir esa REP (pedido del coordinador). Ninguna otra cosa se abre: el HOLDOUT A5 sigue cerrado.
- Una que no pasa: NO_CONFIRMA si el R neto base es ≤ 0; SIN_POTENCIA si es > 0 pero no gana, con su MDE mensual publicado.

## Datos
Cuaderno privado de Kaggle de la cuenta principal (`nicolasbuttaro`), sin internet, sobre `nicolasbuttaro/edgelab-sqx-m1`
(USDJPY_M1_dukas, EURUSD_M1_dukas, XAUUSD_M1_dukas). El script lo genera `tools/kaggle_rupturas_historia_20261212.py` con la lista de
días DESC de A5 (`edgelab.holdout.a5_bloque`) embebida; filtra cada bloque de la CSV por esa lista antes de convertir precios y verifica
con `assert` que no quedó otro día. Nunca se lee REP, EMBARGO, el HOLDOUT ni nada desde la sesión 2026-10-01. A la nube de Duet sólo
vuelven los números agregados impresos en el registro. Nada corre en la PC de Nico.
K68: no aplica — CFD al contado de Dukascopy, sin contratos ni empalmes.

Antecedentes: `python tools/antecedentes.py "ruptura rango 3 horas USDJPY EURUSD historia previa 2016 Donchian oro XAUUSD CFD paridad"`.
Resultado: F-USDJPY-RUPTURA-3H (PISTA_VIVA; siguiente: «más historia previa a 2016 en otra fuente», que es C1);
F-ATH-DONCHIAN-ORO-ACIERTO-REV (PISTA_VIVA; siguiente: «paridad con XAUUSD CFD, con pre-registro propio», que es C3);
F-FX-STOP-USDJPY-DESC (NO_REPETIR: estructuras STOP de SQX en USDJPY contra drift y timing); F-MOTOR-BUILDER-REP-FX (NO_REPETIR: builder
genérico en FX mayores); F-SQX-CATALOGO-NO (ruptura de las 13:00 en 6E y CL); F-DONCH-SOLO-ORO (NO_REPETIR: Donchian en otros futuros);
F-BUILDER-V2-EURUSD-FUERA-DE-MUESTRA (PISTA_VIVA: rupturas stop H1 de EURUSD elegidas por el Builder); F-REELS-20261108 (ruptura de
Londres en oro, ORB directo: no reproponer tal cual).
Cambio respecto a falla previa: lo refutado en FX fueron estructuras STOP elegidas por búsqueda (Builder, catálogo SQX) y una sola hora
(13:00 en 6E, 03–06 en USDJPY con placebo de hora); acá es una sola regla ya fijada (canasta de 10 horas que salió del placebo de hora y
pasó la meseta 8/9), sin perillas nuevas, sobre historia que no la eligió. El Donchian no se transfiere a otro activo (lo prohibido por
F-DONCH-SOLO-ORO): es el mismo oro en otro venue, que es lo que pide su propio factor.
Potencia previa: ops_ruptura3h_rep.csv: 37.0 ops/mes, R/op +0.070, sd 1.64, n para decidir 3417, 92.2 meses → NO: tarda 92.2 meses en
decidir (> 60) (forward). Para esta lectura histórica, con la desviación mensual de la REP (55 R/mes, ≈ 210 operaciones por mes): C1
(88 meses) detecta con potencia 0,8 desde ≈ 0,07 R por operación; C2 (162 meses) desde ≈ 0,05. Con el efecto DESC de 2016+ (+0,035) la
potencia de C1 es ≈ 0,25: un nulo no mata la regla, la acota. Donchian: ops_donch_gc_desc.csv: 1.7 ops/mes, R/op +0.096, sd 1.00, n para
decidir 670, 399.9 meses → NO: tarda 399.9 meses en decidir (> 60) (forward). C3 (162 meses, sd mensual de GC 1,66 R): MDE ≈ 0,32 R por
mes ≈ 0,16 R por operación; con el efecto de GC (+0,096) la potencia es ≈ 0,35. Se corre igual: es barato, usa datos nunca leídos por
estas reglas y responde la pregunta que dejaron abierta sus propios factores; no abre nada.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle, nada desde la sesión 2026-10-01), §3 (costos:
estimados declarados K33; K68 no aplica a CFD), §6 (unidades: todo en R de cada operación), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no aplica como grilla — tres reglas ya congeladas, sin perillas libres; se publican por hora (C1, C2), por lado,
por período (2003–05, 2006–11, 2012–15, 2016–17, 2018+) y los códigos de salida del Donchian, que es la lectura de episodios (K55/K56).
Frecuencia: RUPTURA3H ≈ 210 operaciones por mes (10 horas por día, muy correlacionadas dentro del día); Donchian ≈ 1,7–2,6 por mes. No más
porque las reglas están congeladas; se compara en R neto por mes y % de meses positivos con su propia medición previa (USDJPY 2016+ DESC
+0,035 R por operación; GC DESC +0,096 R por operación, 57 % de meses positivos en REP).
Pregunta 1: ¿gana? E0 neto por hipótesis sobre la serie mensual de todos los meses DESC del período (meses que no se usaron para elegir
estas reglas), familia BH de 3, q 0,10.
Pregunta 2: ¿de dónde? Placebo de momento: las mismas operaciones corridas en el calendario (p_info, en E0); placebo de dirección: el
mismo lado invertido (−bruto − costo por operación); exposición equivalente: R por lado (largos contra cortos), para separar la ruptura
de la deriva del par o del oro.
