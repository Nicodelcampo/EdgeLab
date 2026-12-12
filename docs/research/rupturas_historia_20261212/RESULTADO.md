# Rupturas de USDJPY con más historia y Donchian del oro en XAUUSD: resultado (2026-12-12)

Estado: RESULTADO. Sólo DESC de A5. No promueve nada. No se leyó REP (nada pasó).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `docs/research/rupturas_historia_20261212/PREREGISTRO.md` (commit 525e8a28, antes de correr), contado en el registro
global (`RUPTURAS_HISTORIA_20261212`, 3 pruebas, familia `RUPTURAS_HISTORIA`, commit 6442344e).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — las mismas secciones del pre-registro.
Corrida: cuaderno privado de Kaggle `nicolasbuttaro/edgelab-rupturas-historia` (versión 1, sin internet, sin GPU), script generado por
`tools/kaggle_rupturas_historia_20261212.py` en el commit ec2265b2 (sólo compacta el texto: misma salida en datos sintéticos; sha256 del
script `766cf5305c48eed92a7b4b6068129d0f2462bc0e0ff36e6825699cb7d0636f42`), sobre `nicolasbuttaro/edgelab-sqx-m1`. Tardó 141 s. Los
números salen del registro del cuaderno (bloques `===H …===` y `===RESULTADO===`), copiados sin cambios a `RESULTADO_DESC.json`.

## En una línea
Nada pasa. La ruptura de 3 horas de USDJPY pierde antes de 2016 (−0,028 R neto por operación, 2003–2015) y en EURUSD pierde siempre
(−0,073): es un efecto de USDJPY 2018+, no un mecanismo estable de FX. El Donchian del oro gana en bruto en el CFD (+0,18 R) y le gana
al placebo de fechas (p 0,006), pero el neto mensual no llega (p 0,067) y con costo adverso queda en −0,016: SIN_POTENCIA, con el costo
del CFD comiéndose la mitad.

## Control de lectura (CTRL, USDJPY 2016–2026, bid M1 + spread declarado)
+0,033 R neto por operación (15.441 operaciones, 74 meses DESC) contra +0,035 medido con bid/ask real: diferencia 0,002 R, dentro de la
tolerancia pre-registrada de 0,05. La lectura con spread constante reproduce el original, así que C1 y C2 se leen.

## Resultado por hipótesis

| | período DESC | ops | ops/mes | bruto sin spread | bruto | neto base | neto adverso | costo | p fechas (p_info) | p neto | E0 | BH q 0,10 | decisión |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CTRL USDJPY | 2016-01 a 2026-07 | 15.441 | 209 | +0,119 | +0,091 | +0,033 | −0,028 | 0,058 | 0,004 | 0,085 | no | fuera | control |
| C1 USDJPY | 2003-05 a 2015-11 | 18.544 | 211 | +0,072 | +0,025 | **−0,028** | −0,107 | 0,053 | 0,008 | 0,914 | no | no | NO_CONFIRMA |
| C2 EURUSD | 2003-05 a 2026-07 | 34.246 | 211 | +0,013 | −0,023 | **−0,073** | −0,130 | 0,050 | 0,346 | 1,000 | no | no | NO_CONFIRMA |
| C3 XAUUSD Donchian | 2003-05 a 2026-07 | 379 | 2,3 | — | +0,182 | **+0,083** | −0,016 | 0,099 | 0,006 | 0,067 | no | no | SIN_POTENCIA |

Unidades: R = ancho del rango (ruptura) o 0,5 % del precio de entrada (Donchian). BH sobre 3: el menor p_e0 es 0,067 contra un umbral
de 0,033 para el primero; ninguna sobrevive. MDE mensual (potencia 0,8): C1 10,6 R/mes (≈ 0,05 R/op), C2 10,2 R/mes (≈ 0,05 R/op),
C3 0,32 R/mes (≈ 0,14 R/op); el observado de C3 es 0,19 R/mes.

Por período (R neto base por operación):
- C1 USDJPY: 2003–05 −0,134 (3.812), 2006–11 −0,058 (8.847), 2012–15 +0,085 (5.885). CTRL: 2016–17 −0,033, 2018+ +0,048.
- C2 EURUSD: negativo en 4 de 5 períodos (2016–17 +0,051; 2018+ −0,124).
- C3 XAUUSD: 2003–05 −0,394 (40), 2006–11 +0,210 (104), 2012–15 +0,247 (69), 2016–17 +0,144 (31), 2018+ +0,029 (135).

Por lado: C1 compras +0,010, ventas −0,068; C3 compras +0,137, ventas +0,027. Por hora de C1, las 04:00–06:00 del servidor dan
+0,03 a +0,09 y las 08:00–12:00 entre −0,04 y −0,11: no se elige ninguna (sería buscar en la historia que debía confirmar).

## Lectura en dos preguntas
Lectura en dos preguntas: C1 = NO_GANA + ACIERTO → DESCARTAR; C2 = NO_GANA + EXPOSICION → DESCARTAR; C3 = NO_CONCLUYENTE + ACIERTO
→ FORWARD_REGLA. Salida de `edgelab.research.lectura_dos_preguntas.decidir`, con el estado de la pregunta 1 puesto desde los números
de arriba (BH sobre 3; NO_GANA cuando el extremo superior del IC 90 % del Sharpe anual, aproximado con la t mensual, queda debajo de
0,30: C1 ≈ 0,12, C2 ≈ −0,8) y la fuente desde el placebo de fechas (p_info ≤ 0,10 = ACIERTO), con prior económico. C3 en FORWARD_REGLA no
cambia la decisión pre-registrada: no va a REP y su forward depende del costo del venue.
Pregunta 1 (¿gana?): no, ninguna de las 3. C1 y C2 tienen neto negativo con potencia (MDE ≈ 0,05 R/op, menor que el +0,035 que se
buscaba confirmar): la ruptura de 3 h no es un mecanismo de FX que viva fuera de USDJPY 2018+. C3 tiene el signo correcto sin llegar.
Pregunta 2 (¿de dónde?): en C1 el bruto existe (+0,025 R, +0,072 sin spread) y le gana al placebo de fechas (p 0,008), pero no paga
el costo; el placebo de fechas también da muy negativo porque carga el costo, así que ganarle no alcanza. En C3 el bruto es el doble
del costo y le gana a las fechas corridas (p 0,006) y a la dirección invertida (−0,28): hay momento del oro, pero el CFD cuesta 0,10 R
por operación (el doble que en GC) y 2018+ casi no deja nada (+0,029).

Diagnóstico de grilla: cero grilla paramétrica (3 reglas congeladas de antes, sin perillas); por hora y por lado se publican como
diagnóstico, no para elegir.
Episodios: C1 88 meses, C2 162, C3 162 meses DESC (91 tramos contiguos); el oro con 2,3 operaciones por mes es el que menos episodios
independientes tiene.
Frecuencia: ruptura ≈ 210 operaciones por mes (10 horas por día, muy correlacionadas dentro del día); Donchian 2,3 por mes.

## Decisión pre-registrada
- C1 NO_CONFIRMA: el factor F-USDJPY-RUPTURA-3H pasa a «sólo 2018+, posible régimen» y su forward pierde prioridad.
- C2 NO_CONFIRMA: no transfiere dentro de FX, igual que el Donchian no transfirió fuera del oro.
- C3 SIN_POTENCIA: no queda pre-registrada para REP. El factor del oro sigue como pista, con la advertencia del costo del CFD.
- Ninguna pasa en DESC, así que no se abre REP ni se pregunta nada a Nico sobre REP. El HOLDOUT A5 sigue cerrado.

MEDIDO: ruptura de 3 h en USDJPY 2003–2015 y EURUSD 2003–2026 con spread constante declarado; Donchian 175 del oro en XAUUSD CFD
2003–2026 con fricción declarada; E0 con placebo de fechas corridas y BH sobre 3; control de lectura en USDJPY 2016+.
NO MEDIDO: REP de nada (no hacía falta); spread real histórico (la CSV trae sólo bid: el spread de 2003–2015 es un supuesto declarado,
y con 2,0 pip igual da negativo); paridad operación por operación del Donchian entre GC y XAUUSD; otras estrategias de AlgoTradingHub
(todas sus plantillas ya estaban medidas en DESC y REP; la cuenta está en prueba gratis y no se corrió nada ahí).

Aporte al referente: descarta extender la ruptura de USDJPY a más historia o a EURUSD (no hay que buscarle otra fuente previa a 2016),
y deja el Donchian del oro como pista que depende del costo del venue: en el CFD la ventaja bruta existe pero el neto no alcanza.
