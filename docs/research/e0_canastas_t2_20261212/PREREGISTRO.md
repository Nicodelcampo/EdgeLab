# E0 por clase de activo sobre las 29 canastas multi-día de la tanda 2 — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 29 pruebas, contadas en la familia `IDEAS_BARATAS_T2` (campaña `E0_CANASTAS_T2_20261212`). Etapa EF2 (sólo DESC).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/banco-tenencia-20261212` (PR 218). Escrito y committeado antes de correr nada sobre datos reales.
Pedido: Nico, 2026-12-12 («Si e Iterá en eso»), con la nota del coordinador: aplicar E0 por clase de activo a las canastas multi-día de
la tanda 2 (metales, energía, yen y cruces, Europa; 29 canastas), con la calibración de falsos positivos del banco de tenencia, sólo DESC;
si una canasta pasa en DESC, dejarla pre-registrada para REP sin leerla. Las decisiones de método son mías según el North Star.
Definición congelada: `edgelab/discovery/e0_canastas.py` (reglas, ops, medición) y `tools/kaggle_e0_canastas_t2_20261212.py` (lectura
y cuaderno), committeados junto con este pre-registro (tests: `tests/test_e0_canastas.py`, incluida la causalidad por prefijo de las 7
reglas). La lista de canastas y su puerta de costo son las de `docs/research/ideas_baratas_20261212/ENMIENDA_T2_CLASES.md` (PR 224).

## Justificación económica
Las 7 reglas son reversión de un precio estirado o de un día de shock (Nagel 2012; Jegadeesh 1990; Campbell, Grossman y Wang 1993) y
tendencia corta por flujos lentos (Moskowitz, Ooi y Pedersen 2012), con tenencias de 3 a 10 sesiones, la escala del mecanismo en la
literatura. El banco de tenencia de este PR mostró que para tenencias multi-día fuera de índices la cadena vigente no confirma nada y que
sólo E0 (una hipótesis prespecificada, contra placebo y neto) tiene potencia, y sólo como canasta de clase (0,12–0,24 desvíos, 0–4 % de
falsos; F-BANCO-TENENCIA-PRESPECIFICAR). Esta corrida aplica ese protocolo, tal como quedó calibrado, a las canastas que la tanda 2 ya
había declarado. Si alguna pasa, es una pata nueva y ortogonal a Carril 2 para la cartera, con tenencia de días y costo bajo en desvíos.

## Cómo podría refutarse
- Una canasta queda refutada en DESC si su R neto por operación tiene IC 95 % por debajo de +0,02 desvíos (como en la tanda 2).
- El protocolo queda en duda (no se usa su resultado) si en estas canastas el placebo de momento rechaza más que en el banco: si más de
  3 de las 29 tienen p_info ≤ 0,05 con neto ≤ 0, el placebo no está calibrado para estas reglas y se reporta así.
- La tanda entera es nula si ninguna canasta pasa la decisión de abajo; con la potencia previa de abajo eso no mata ninguna regla (nulo
  sin potencia) pero sí cierra la idea de que estas reglas tienen el tamaño que la literatura reporta en estos mercados.

## Regla (congelada en `edgelab/discovery/e0_canastas.py`)
- Condiciones del catálogo v1 (PR 216, `catalogo_condiciones.condiciones_mercado`), todas causales por prefijo y conocidas a la apertura
  de la sesión d: ESTIRADO_REV (contra cierre − media 10), RACHA_REV (contra la racha de 3), EXTREMO10_TEND (máximo de 10 → compra,
  mínimo de 10 → vende), SHOCK_REV (rango de d−1 > 2 × ATR20, contra el signo de c − o de d−1), CIERRE_EXTREMO_CONT (con el lado del
  cierre extremo), GAP_CONT y FUERA_RANGO_CONT (con el gap o la salida del rango, entrada 09:30 NY).
- Entrada: apertura de la sesión d (CME; apertura local en DAX y CAC), salvo las dos reglas de apertura (09:30 NY). Salida: 16:00 NY de
  la sesión d + k − 1 (17:30 CET en DAX y CAC). Una posición por mercado, regla y tenencia, sin superponer. Peso igual en los contratos
  de la clase: la canasta suma sus operaciones por día.
- Unidad: desvíos del horizonte (movimiento dividido por la raíz de la suma de las varianzas causales de los tramos), costo canónico
  de `edgelab/costos.py` escenario base dividido por el mismo desvío (los estimados quedan declarados con
  `costos.estimados_permitidos`, igual que en el banco). Medir en R: además se reporta el R neto (R = ATR20 conocido a la apertura) por
  operación y por mes, descriptivo; la decisión va en desvíos porque así está calibrada.

## Decisión (antes de mirar)
- E0 por canasta: `banco_tenencia.e0` en el mundo realista con todos los meses DESC, 2000 placebos de corrimiento circular de las
  fechas de las operaciones (`Ops.desplazar`, semilla fija 20261212 + orden de la canasta). Gana si p_info ≤ 0,05 y p_neto ≤ 0,05
  (prueba t de una cola sobre la serie mensual neta). Valor p de la canasta: p_e0 = máx(p_info, p_neto).
- Multiplicidad: BH q 0,10 sobre las canastas con n ≥ 30 operaciones; las de n < 30 no entran a la familia y quedan SIN_POTENCIA_PREVIA.
  Una canasta del lote B sin datos al cerrar la tanda entra con p = 1.
- Pasa en DESC: gana en E0 y sobrevive a BH. Una canasta que pasa queda pre-registrada para REP sin leer la REP (un archivo
  `PREREGISTRO_REP.md` con la regla y la decisión idénticas, N fijo y potencia calculada desde el banco, no desde su DESC).
- Lote A (ahora): las 5 canastas con datos de NT8 (ESTIRADO_REV_K10__METALES, EXTREMO10_TEND_K10__METALES, SHOCK_REV_K5__METALES,
  SHOCK_REV_K10__METALES, SHOCK_REV_K10__ENERGIA). Lote B: las 24 de yen y Europa cuando existan los datos de los cruces del yen y del
  CAC 40 (PR 214); USDJPY y DAX salen de los datasets de Dukascopy. El BH definitivo se hace con las 29; un resultado del lote A con
  BH parcial es provisional y se reporta así.

## Datos
Cuaderno privado de Kaggle sobre `nicolasbuttaro/edgelab-nt8-m1-futuros` (`*_M1_nonadj_utc.parquet`), sin internet, script generado por
`tools/kaggle_e0_canastas_t2_20261212.py` (rechaza las palabras que el puente bloquea). Filtra por tramos DESC de A5 en pyarrow antes de
pandas y verifica cada sesión con `assert`; el módulo de partición del cuaderno sólo reconoce sesiones DESC y `armar_panel` levanta un
error si llega otra. Nunca se lee nada desde la sesión 2026-10-01, ni REP, ni EMBARGO.
K68: excluye — el roll se detecta y se ajusta dentro de cada tramo DESC contiguo (`roll_nt8`, como el banco) y además una ventana de
tenencia que contiene una fecha de empalme no se opera (`ops_mercado`, argumento `roll`); nunca se mantiene una posición entre dos tramos.

Antecedentes: `python tools/antecedentes.py "E0 canasta por clase tenencia varios días metales energía reversión shock extremo"`.
Resultado: F-BANCO-TENENCIA-PRESPECIFICAR (PALANCA_DE_DISENO: prespecificar como canasta de clase con E0, que es lo que se hace acá);
F-MOTOR-ESTADOS-EXTREMO-EXPANSION-REFUTADA (NO_REPETIR: la expansión del rango como filtro del IBS en índices) y
F-MOTOR-ESTADOS-DOS-DIAS-SIN-NOMINADOS-REV (estados de dos días con tenencia de un día en índices); F-PRIMAS-CANASTA-HOLDOUT-A6 y
F-FABRICA-PRIMAS-PROP-V2 (estacionalidad de metales y energía como pata ortogonal); F-TENDENCIA-NO-EQUITY-MENSUAL (EN_SEGUIMIENTO: no
elegir energía y metales porque ganaron). Los antecedentes de la tanda 2 (PREREGISTRO_T2.md del PR 224) siguen valiendo.
Cambio respecto a falla previa: lo refutado usó la expansión del rango como filtro de otra regla (IBS) en índices con tenencia de un
día, o estados de dos días con salida fija de un día; acá el shock es la señal misma, fuera de índices (metales, energía, yen, Europa),
con tenencia de 5 a 10 sesiones fijada por la puerta de costo antes de medir, y la prueba es una sola hipótesis por canasta de clase
contra placebo y neto, no una búsqueda. Las clases no se eligieron por resultado: son todas las que la tanda 2 tiene con datos.
Potencia previa: desde la calibración del banco de tenencia (este PR, `RESULTADO.md` §2–3, familia reversión, variante clase, mundo
realista): E0 a α 0,05 confirma con potencia 0,5 desde 0,12 desvíos netos por operación (exacto) o 0,19 (un parámetro corrido), y tiene
0,43 de potencia con 0,10. Con BH sobre 29 el umbral de la mejor canasta baja a 0,0034 y la potencia baja más. El bruto achicado de la
puerta de costo es 0,013–0,025 desvíos por operación, de 5 a 10 veces menos que el mínimo detectable: con ese prior la potencia es casi
α. Sólo pasaría una canasta cuyo efecto fuera del tamaño que reporta la literatura (≥ 0,15 desvíos). Se corre igual porque es la única
prueba con potencia para estas reglas, es barata y el nulo acota el tamaño (MDE publicado por canasta); no se abre nada por esto.
Las canastas de SHOCK tienen pocos eventos (≈ 0,1–0,4 por mes por contrato); se espera que alguna quede con n < 30.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle, nada desde la sesión 2026-10-01), §3 (fricción
canónica de `costos.py`, estimados declarados, K68 empalmes), §6 (guardas K66 de unidades: todo en desvíos del horizonte o en R, nunca en
puntos mezclados), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no aplica como grilla — cada canasta es una sola regla con una sola tenencia fijada antes de medir (sin
perillas libres); se publican por canasta las operaciones por contrato, las señales por regla y mercado (bloque `===DATOS===`), los meses
con operaciones y el % de meses positivos, que es la lectura de episodios que pide K55/K56.
Frecuencia: ≈ 0,1–4 operaciones por mes por contrato según la regla (EXTREMO10 y ESTIRADO las más frecuentes, SHOCK la menos); la
canasta suma sus contratos. No más porque con una sesión de tenencia ninguna paga el costo (tanda 1); se compara en R neto por mes y en
% de meses positivos contra la misma regla con la tenencia más corta que pasó la puerta, cuando la tanda 2 la tenga medida.
Pregunta 1: ¿gana? E0 neto por canasta sobre la serie mensual de todos los meses DESC (la REP no se usa para elegir ni se lee), familia
de BH de las canastas con n ≥ 30 de las 29 de la campaña, q 0,10.
Pregunta 2: ¿de dónde? Placebo de momento: las mismas operaciones con el mismo lado corridas en el calendario (p_info); placebo de
dirección: la misma canasta con el signo invertido (−bruto − costo por operación); exposición equivalente: estar largo los mismos días
(`exposicion_larga_desv_op`). Reportados por canasta.

Superposición con otro hilo: el hilo de fuentes de datos (PR 211, ronda 2) lee en DESC las celdas por mercado de GC, SI y CL de la tanda
2. Esta corrida mide la canasta de clase con E0; las celdas por mercado quedan como componentes y no se cuentan acá. El contador global
cuenta estas 29 aparte en la misma familia (cota conservadora).
