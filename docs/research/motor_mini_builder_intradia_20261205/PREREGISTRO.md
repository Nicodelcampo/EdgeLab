# MOTOR_MINI_BUILDER_INTRADIA: ¿un builder intradía alimentado con mecanismos con señal elige mejor que el azar? (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF4 (confirmación de un proceso). Elige en los meses **DESC** de A5 y lee una sola vez los meses **REP** de A5, en NQ,
ES, YM y RTY (M1NT8 a 5 min, 2008-01 → 2025-07). Para este builder (bloques y salidas nuevos) REP no se leyó. HOLDOUT A5, EMBARGO y
TERMINAL nunca se cargan.
- Familia nueva `MOTOR_MINI_BUILDER_INTRADIA` (padre `MOTOR_MINI_BUILDER`). **Pruebas: 1** (Fisher sobre los 4 índices).
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «probablemente los builders le ganan al azar, pero si están mal hechos no lo sabremos; implantá en los
  builders los bloques de mecanismos que ya se sabe que tienen señal».
- Módulo: `tools/kaggle_mini_builder/motor_intradia.py`. Catálogo: `config/mini_builder/catalogo_intradia.json`. Tests:
  `tests/research/test_motor_intradia.py` (causalidad por prefijo, salidas dentro de la sesión, nulo). Todo commiteado antes de correr.

Cambio respecto a falla previa:
- `docs/research/motor_prop_20261205/REVISION_SALIDAS_ENTRADAS.md` mostró que el Mini-Builder H1 (p_Fisher 0,029 en REP) elegía 87/90 reglas
  compradas de varios días (salida el viernes o a 24 h). No es operable en una prop de futuros, y su «frecuencia» eran posiciones
  superpuestas.
- Además, la lectura de REP reemplazaba la salida de cada regla por una única salida de 48 h.
- Cambios de este builder:
  - los gatillos son los mecanismos intradía con evidencia;
  - las salidas cierran dentro de la sesión;
  - cada regla se evalúa con su propia salida;
  - el nulo destruye justamente lo que esos mecanismos explotan;
  - hay un comparador de exposición.

Antecedentes:
- Mecanismos: F-SOM-QUANTLAB-NQ, F-FRANKLIN-NY-LONDRES-VWAP, F-RQ5-REGIMEN-ROBUSTO, NYO_RUPTURA (`nyo_ruptura_20261203/RESULTADO.md`),
  F-MINI-BUILDER-BLOQUES-NATIVOS-IBS-CALIBRA.
- Salidas: F-SALIDA-TECNICA-REGALA-LA-GANANCIA, F-STOP-GRANDE-FRENTE-A-FRICCION, F-STOP-CORTO-ES-FRICCION, F-LUCID-SIN-OVERNIGHT,
  F-AJUSTE-FINO-NO-PAGA; `motor_prop_20261205/FASE0.md`.
- Motor: `motor_mini_builder_20261204/RESULTADO.md`, F-MOTOR-MINI-BUILDER-MEJORAS-DESC (la selección es frágil), calibrador V3 (óptimo en
  N_eff ≈ 3–6: de ahí K = 6).
- **Excluidos a propósito:**
  - T, R, Z y A20, porque son lógica de un producto con licencia;
  - C2VZ intradía (F-C2VZ-VENTAJA-NOCTURNA: su ventaja es de noche);
  - Pre-FOMC, porque tiene menos de 2 operaciones por mes;
  - ORB, que está en NO_REPETIR.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K69:
- **K58 (hora):** el M1 de NT8 viene sellado en la apertura de la vela. Lo verifiqué: el volumen máximo cae en 09:30 y en 15:59 (ES
  2024-03). Las velas de 5 min se arman en hora de Nueva York.
- **K34 (costos):** fricción canónica (`a5_campana._fric`, `edgelab/costos.py`). Los cuatro índices tienen costo medido.
- **K28:** el simulador intradía nuevo (`_simular`) da exactamente lo mismo que el kernel calibrado de la Fase 2
  (`fase2_cpu_numba.resultado_por_entrada`) con velas continuas (`test_K28_paridad_contra_fase2_calibrada`). Está registrado en
  `config/simuladores_baseline.json`. Agrega dos cosas: el tope horario de la sesión y el llenado a la apertura si hay gap; las dos tienen
  test propio. (Enmienda del 2026-12-05, antes de correr: la versión committeada decía que no se registraba; la guarda K28 lo exige.)
- **K55/K56:** el diagnóstico va abajo.
- **K69:** las cifras salen de la misma corrida; no se reutiliza nada en caché.
- **Causalidad:** el test por prefijo verifica que los gatillos y los contextos de una sesión no cambien al cortar los datos después.

Potencia previa:
- Herramienta, sobre la regla base SOM compra con salida al cierre en DESC:
  `pot_som_NQ.csv: 6.4 ops/mes, R/op +0.039, sd 0.92 … NO: tarda 544.8 meses en decidir` → una regla sola no tiene potencia (K27).
- **La prueba es del proceso:** la mediana del R/op en REP de las 6 reglas elegidas, contra 99 corridas nulas por índice, con Fisher
  sobre 4 índices.
  - Cada regla tiene ≈ 150–380 operaciones en REP: error ≈ 0,92/√250 ≈ 0,06 por regla, y ≈ 0,04 para la mediana de 6 correlacionadas.
  - Con un exceso real de +0,04 R/op por índice, cada p ronda 0,18 y Fisher da ≈ 0,09: potencia ≈ 0,45.
  - Con +0,06 R/op, la potencia es ≈ 0,8.
  - Un nulo no cierra la familia (sin potencia para efectos menores a ≈ 0,05 R).

Diagnóstico de mecanismo:
- **Sin grilla masiva.** La grilla es fija: 5 contextos × 10 gatillos × 7 salidas = 350 reglas.
- **Qué guarda cada corrida:** las 6 reglas elegidas, sus operaciones y su R/op en REP, y el comparador de exposición.
- **Lectura del RESULTADO:**
  - qué mecanismos y salidas elige la corrida real y cuáles las nulas;
  - número efectivo de variantes elegidas (≤ 2 por mecanismo);
  - operaciones por regla;
  - R por índice y por año de REP (episodios).

## Bloques (catálogo `config/mini_builder/catalogo_intradia.json`)
- **Gatillos.** Un disparo por sesión como mucho, separados en compra (_L) y venta (_S). La señal se toma al cierre de la vela y la
  entrada a la apertura de la siguiente.
  - SOM: cierre de la vela 09:30–09:35 contra la EMA12.
  - FRANKLIN: a las 10:00, contra el máximo y el mínimo de Londres (03:00–09:30) y el VWAP de la sesión.
  - RQ5: banda de ruido de fábrica, L60 · m1,0 · corte 11:30, del lado del VWAP.
  - NYO: entre 09:30 y 12:00, ruptura del máximo (o del mínimo) de las 276 velas previas.
  - IBS: con la vela 09:25, IBS de la sesión CME previa < 0,2 compra y > 0,8 vende.
- **Contextos:** sin filtro; cierre previo > SMA 50; cierre previo > SMA 200; ATR5/ATR50 < 0,8; sin gap (|cierre 09:25 − cierre RTH previo|
  < 0,25 ATR14).
- **Salidas** (escala x = 0,5 × ATR14 diario previo):
  - al cierre de las 16:00, con stop 1x o 2x;
  - stop 1x con objetivo 1x o 2x, como mucho hasta las 16:00;
  - 60 o 120 min con stop 2x, como mucho hasta las 16:00;
  - stop 1x hasta las 16:40.
- **R neto** = (lado × (salida − entrada) − fricción) / x.

## Motor (congelado)
1. En DESC, sobre el índice real: se descartan las reglas con menos de 2 operaciones por mes; el resto se ordena por t del R neto por
   operación. Se eligen 6, con como mucho 2 por mecanismo.
2. **Nulos:** 99 series sintéticas por índice (semillas 20261206…20261304), con permutación por franja de las velas de las sesiones DESC.
   Cada vela toma el retorno y la forma de la vela de la misma franja de otra sesión. Eso conserva la deriva y la volatilidad de cada
   franja, y destruye toda dependencia dentro del día y entre días. En cada serie el mismo motor elige 6 reglas.
3. **Lectura única en REP real:** las reglas elegidas por la real y por cada nula se simulan en las sesiones REP del índice real.
   - Estadístico: mediana del R/op neto de las 6 reglas.
   - p del índice = (1 + #{nulas ≥ real}) / 100.

## Prueba y lectura
- **Prueba única:** Fisher sobre los p de NQ, ES, YM y RTY. Hay señal del motor si **p_Fisher ≤ 0,05**.
- **Condición económica:** mediana real > 0 R/op en al menos 3 de 4 índices.
- **Comparador de exposición (descriptivo; decide el uso):**
  - cada operación se compara contra la media del R de la misma franja de entrada, lado y salida en todas las sesiones REP;
  - si el exceso mediano no es positivo en al menos 3 de 4 índices, el motor sólo cobra exposición (SOLO_EXPOSICION), aunque pase Fisher.
- **Veredictos:**
  - CONFIRMA: Fisher ≤ 0,05, económico y exceso.
  - SOLO_EXPOSICION.
  - NO_CONCLUYENTE: Fisher > 0,05 con la mediana real por encima de la nula en ≥ 3/4.
  - REFUTA: real ≤ mediana nula en ≥ 3/4.

## Justificación económica
- Los cinco mecanismos tienen evidencia propia como reglas sueltas, cada una con poco N.
- Un builder que los combina con filtros de estado y salidas amplias debería quedarse con las combinaciones que cobran un flujo real:
  - la continuación de la apertura;
  - el desequilibrio entre Londres y Nueva York;
  - la ruptura de la banda de ruido;
  - la reversión diaria.
- El nulo por franja conserva todo lo que no es mecanismo (deriva, volatilidad horaria). Si el builder no le gana, la ventaja no está
  en las combinaciones sino, a lo sumo, en las reglas sueltas.

## Cómo podría refutarse
- (a) p_Fisher > 0,05 con la real por debajo de la mediana nula en ≥ 3/4 índices: un builder con buenos bloques no elige mejor que uno
  sobre ruido con la misma estructura horaria.
- (b) Pasa Fisher pero el exceso sobre la exposición no es positivo: lo elegido es deriva de franja, no mecanismo.
- (c) R/op real ≤ 0 en ≥ 2 índices: elige mejor que el azar pero no paga la fricción.

## Riesgos declarados
- Los mecanismos se eligieron porque ya mostraron señal, en parte sobre datos que incluyen REP (SOM y Franklin se midieron en 2012–2026).
  Si la prueba sale positiva, eso lo hace optimista. Por eso el estadístico es contra nulos del mismo builder, no contra cero, y la
  confirmación final queda para el HOLDOUT A5 de la familia (con pre-registro propio) y para el forward.
- Los rasgos de las sesiones DESC usan precios de las sesiones REP vecinas para promedios móviles (ATR, SMA, la banda de ruido). Son
  precios, no desenlaces, y la selección sólo suma operaciones DESC.
