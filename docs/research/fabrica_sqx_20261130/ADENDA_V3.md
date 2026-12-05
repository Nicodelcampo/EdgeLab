# FABRICA_SQX — adenda v3: filtros de viabilidad estadística y confirmación sin forward (2026-11-30)

Estado: PRE-REGISTRO (adenda) — EF3. Modifica [PREREGISTRO.md](PREREGISTRO.md) y [ADENDA_V2.md](ADENDA_V2.md) ANTES de seleccionar y antes de
leer REP u HOLDOUT. **Pruebas:** +1, total 424. La lectura decisiva deja de ser «REP sola» y pasa a ser UNA lectura de REP + HOLDOUT A5.
REP no se leyó nunca. Las 422 estrategias generadas no cambian.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): filtros para que las estrategias tengan las características que estadísticamente nos convienen, por lo que
  aprendimos simulando EdgeLab y por las veces que faltó n. Muy importante: **no necesitar forward**. Los controles tienen que dar confianza
  en la estrategia ahora.
- Código: `tools/fabrica_sqx.py` (`seleccionar` y `confirmar`); test: `tests/test_fabrica_sqx_v3.py`.

Cambio respecto a falla previa:
- **El pre-registro violaba K49** («no gastar REP en una prueba sin potencia»). Su propia línea de potencia decía ≈ 0,3, y la decisión
  quedaba para el HOLDOUT más el forward. Es la falla de GEX (K49): una lectura gastada sin poder decidir.
- **SIN_POTENCIA repetido.** EXPZ, LuxImb, ORB y GEX terminaron «vivas sin potencia» porque la frecuencia y la potencia se miraron después
  de gastar la lectura. Acá los dos son compuertas ANTES de elegir y ANTES de leer.
- **Un solo placebo no es un nulo.** El piloto usó una semilla. El proceso de selección se juzga contra la distribución de ≥ 10.

Antecedentes:
- `python tools/antecedentes.py "potencia lectura REP holdout canasta frecuencia" --familia FABRICA_SQX`.
- K27, K29, K42 y K49 (LEER_ANTES_DE_CADA_CORRIDA §4).
- `edgelab/research/a5.py::plan_lectura` y `exigir_potencia`: potencia en DÍAS al nivel LORD++.
- DECISIONES_VALIDACION_20261024: un nulo sin potencia no mata.
- El árbol de confirmación de §4: réplica → HOLDOUT A5 → instrumentos nuevos → forward al final y sólo para vigilar.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8; aplican K27, K29, K42, K49 (potencia), K30 (stops en M1, abajo), K33/K34 (costos
estimados), K51 (contado antes) y K58 (horas de NY).

Potencia previa: calculada con la maquinaria del proyecto, no a mano.
- **Lectura:** REP + HOLDOUT A5, 2012-02-01 → 2026-09-29: 635 + 974 = 1.609 días hábiles.
- **Nivel:** el LORD++ reservado de `FABRICA_SQX`, α ≈ 0,011 (no 0,05: K42).
- **Efecto esperado:** la mitad del de DESC (encogimiento por selección, K49).
- **Lo que hace falta:** potencia 0,8 exige un Sharpe diario del efecto recortado ≥ 3,13 / √1.609 ≈ 0,078. Es decir, un **Sharpe anual de
  la canasta en DESC ≈ 2,5**.
- **De dónde sale:** ninguna regla simple da eso sola. Lo da una canasta de muchas estrategias poco correlacionadas: el Sharpe de K
  componentes independientes crece como √K. Por eso la diversificación es una compuerta, no un adorno.
- **Medición con lo ya corrido** (F01, F02, G01, F05; sólo DESC): 3 viables en la canasta, Sharpe 0,56, potencia 0,06 → hoy no se leería
  nada. Con eso se dimensiona; no se elige nada.

Diagnóstico de mecanismo:
- **Qué mueve cada filtro:** V1 cuántas operaciones habrá para confirmar; V2 si el costo deja lugar a una ventaja; V3 cuánto suma cada
  estrategia al Sharpe de la canasta; V4 si el proceso distingue señal de azar; K cuánta potencia tiene la lectura.
- **Cómo se lee:** `SELECCION_V3.json` publica, por estrategia, la viabilidad (`VIABILIDAD.csv`); por familia-instrumento, la meseta; y
  además las saltadas con su motivo (tope o correlación), la potencia por K y los t de cada semilla de placebo.
- **Número efectivo:** ≈ 61 mecanismos (ADENDA_V2); los filtros sólo achican el pool.

## Filtros (sólo DESC; todos fijados antes de seleccionar)
- **V1 — Frecuencia (conteo, sin P&L).** ≥ 30 operaciones en DESC (K29) Y ≥ 30 operaciones ESPERADAS en REP y en HOLDOUT: la tasa de DESC
  por los días hábiles de cada bloque desde que hay datos del instrumento. Una estrategia que no puede juntar n con los datos que ya
  existen no entra a la canasta confirmatoria. Queda **SIN_POTENCIA (viva)**, no refutada.
- **V2 — Movimiento contra fricción (sin signo).** |P&L bruto| medio por operación ≥ 3 × la fricción canónica (`edgelab/costos.py`), el mismo
  umbral de `embudo.DEFECTOS`. Debajo de eso el costo se come cualquier ventaja realista.
- **Meseta y representante:** sin cambios respecto de v2, salvo que el t ahora es diario.
  - Meseta: t mediano > 0 y ≥ 2/3 de celdas positivas.
  - Representante: la celda de t mediano, nunca la mejor.
- **V3 — Diversificación.** En orden de t, con topes de 4 por instrumento y 5 por arquetipo, se salta toda candidata con correlación
  diaria en DESC > 0,5 con alguna ya elegida.
- **K por potencia.** Se agregan estrategias hasta la menor K ≥ 12 que dé potencia ≥ 0,8 en la lectura, con un máximo de 24. Si con 24 no
  alcanza: **SIN_POTENCIA_PREVIA**. No se lee nada, y lo que falta se informa en Sharpe y en K.
- **Pesos:** 1 / desvío diario de DESC.
- **V4 — Placebo del proceso.** Viabilidad, meseta, orden, topes y correlación, todo idéntico, sobre ≥ 10 semillas de placebo (modo
  `barras`, `tools/sqx_placebo_local.py`).
  - **PASA:** el t de la canasta real en DESC supera el percentil 90 de las canastas placebo.
  - **NO_PASA o < 10 semillas:** bloquea la lectura.

## Confirmación (una sola lectura, sin forward)
- **Requisitos:**
  - `SELECCION_V3.json` committeada;
  - estado LISTA_PARA_LEER (potencia ≥ 0,8 y V4 PASA);
  - apertura registrada ANTES de leer (`holdout_ventanas.registrar_apertura`, una por familia, con el plan de potencia).
- **Qué se lee:** la canasta congelada, por día, en REP + HOLDOUT A5. Bootstrap por sesiones (`escalera.resumen_sesiones`, 5.000).
- **Veredicto:**
  - **CONFIRMADA:** p unilateral ≤ nivel LORD++ y media > 0.
  - **REFUTADA:** el IC90 entero < 0 (con potencia ≥ 0,8, garantizada por la compuerta).
  - **SIN_RECHAZO:** lo demás.
- **Descriptivo, no decide:**
  - REP y HOLDOUT por separado;
  - fracción de años positivos;
  - Sharpe anual.
- **El forward ya no decide.** Vigila y da tamaño (§4, paso 4).
- `rep` queda anulado en el código.

## Riesgos y datos faltantes
- **Dukascopy:**
  - CFD con minutos faltantes (12 % de los días con huecos en la sesión regular);
  - sin sesión nocturna en 2012 y de mediados de 2015 a 2017;
  - RTY desde 2019-03, YM desde 2013-09.

  Todo esto achica n; V1 lo cuenta desde que hay datos.
- **K30:** M1 no ve el orden dentro de la vela. Las familias con stop y objetivo dentro de la misma vela se calibran contra ticks antes de
  entrar a la canasta (las nocturnas casi no lo sufren: el stop de 1 ATR rara vez se toca).
- **Ya vistos en DESC:** F01, F02, G01 y F05. Los filtros no usan esos resultados: V1 son conteos, V2 magnitudes sin signo, el umbral de
  potencia es el del proyecto y la regla de K es mecánica. El sesgo posible favorece incluir esas familias, y lo controla V4.
- **Si el catálogo entero no llega a potencia 0,8,** la respuesta honesta es SIN_POTENCIA_PREVIA. No se baja el umbral después de mirar.
  Las salidas son ampliar el catálogo antes de leer o sumar instrumentos que la familia nunca usó (§4, paso 3), las dos pre-registradas.

## Justificación económica
La misma del pre-registro: muchas primas chicas e independientes suman Sharpe como √K. La confirmación sin forward es posible porque los
meses REP y HOLDOUT de A5 están intercalados en 14 años. Eso cubre más regímenes que cualquier forward de meses.

## Cómo podría refutarse
- **REFUTADA:** la canasta con IC90 < 0 en REP + HOLDOUT, con potencia ≥ 0,8 garantizada.
- **V4 NO_PASA:** el proceso no distingue la señal del azar y no se lee.
- **SIN_POTENCIA_PREVIA con el catálogo completo:** no hay materia prima para una canasta confirmable sin forward. Se informa sin leer.
