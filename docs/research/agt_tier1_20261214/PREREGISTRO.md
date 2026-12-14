# Pre-registro: agt_tier1_20261214 (`AGT_TIER1_LITE`, `4` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2 (`DESC` de A5 exclusivamente `< 2026-04-01`; `REP`, `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos y sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `memoria_activa`: NO_REPETIR=[F-DIA-TENDENCIA-NO-ANTICIPABLE, F-GAP-Y-RUPTURA-PREVIO-M1, F-SQX-CATALOGO-NO]; `PISTA_VIVA`=[F-IBS-INDICES-TRANSFIERE-DESC, F-DIV-ORT-M1-VIX-GC-20261213].
Cambio respecto a falla previa: Se evalúan exclusivamente 4 mecanismos no cubiertos por `NO_REPETIR`: (1) `#49 Profile Shape` (`P/b/D/I`) y `#25 Value Migration` 70% VA al cierre `15:55 NY` como régimen condicionante de `IBS < 0.10 -> > 0.50`; (2) rupturas del mapa compuesto de 5 sesiones `#26 LAT` con `#21 ToD RVOL >= 2.0x` y stop ancho `1.0 * ATR20_prev` (`F-STOP-GRANDE-FRENTE-A-FRICCION`); (3) barras de alta participación estacional `#21 ToD RVOL >= 2.0x` (`|delta%| >= 10%`) en `M15` con stop `1.0 * ATR20_prev`; (4) `#33 Failed Auction` en bordes del `Value Area` (`VAH/VAL` previos) en `M15` con stop mínimo `0.5 * ATR20_prev`.
Potencia previa: En ~130 meses de `DESC` de `ES/NQ/YM/RTY` (`leer_m1nt8`), se esperan `200–1.500+` operaciones por prueba en la canasta de 4 índices (`MDE ~ 0.25–0.35` en Sharpe mensual, B=2.000 bootstrap mensual).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** Los perfiles de volumen multi-sesión (`#25`, `#26`, `#33`, `#49`) y la normalización estacional exacta por hora de reloj (`#21`) capturan dónde acepta valor el mercado y cuándo la participación excede la actividad normal de esa hora del día sin contaminación de la curva en U intradía.
- **Cómo podría refutarse:** Si en `DESC` de `ES/NQ/YM/RTY` cualquiera de las 4 hipótesis rinde `<= 0 R` neto bajo costos canónicos `edgelab.costos`, cae a `<= 0` con costo adverso, no supera su placebo de momento (`B = 400`), o no mejora `Sharpe OOS` frente al nulo barajado en bloques (Trial 1).

K68: excluye — saltos de empalme `roll_nt8` ajustados con `ajustar_m1_k68` antes de perfilar sesiones consecutivas; fechas `TERMINAL >= 2026-10-01` excluidas en `leer_m1nt8`.
Diagnóstico de mecanismo: no aplica — 4 hipótesis prespecificadas sin búsqueda de grilla (parámetros por defecto congelados de los Pine Scripts AGT Lite).
Pregunta 1: Serie neta mensual en `DESC` (canasta `ES+NQ+YM+RTY`, pesos iguales / ex-ante) con corrección BH (`q = 0,10`) sobre las `4` pruebas (`IBS_COND_SHAPE_VM`, `LAT_LEDGE_IMBALANCE_M15`, `TOD_RVOL_CONTINUACION_M15`, `VA_FAILED_AUCTION_M15`).
Pregunta 2: Exceso neto frente a placebo de momento intradía (`B = 400`, entradas aleatorias en `M15` de las mismas sesiones `DESC` y salida equivalente) o nulo barajado en bloques (Trial 1).
Frecuencia: Esperada `2–15 ops/mes` en canasta (`ES/NQ/YM/RTY`); el reporte declarará operaciones totales, `ops/mes`, `R/op`, `R/mes`, Sharpe mensual (`IC90`) y episodios (`3` peores/mejores meses).
