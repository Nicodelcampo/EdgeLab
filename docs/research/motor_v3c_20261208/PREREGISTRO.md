# MOTOR_V3C: el motor V3-T con los errores ya reconocidos corregidos, leído en dos preguntas (pre-registro, 2026-12-08)

Estado: PRE-REGISTRO — EF2 (DESC+REP de A5, orígenes 2010–2025; el HOLDOUT A5 de la línea del motor ya se usó el 29-nov; TERMINAL sin
leer). Familia nueva `MOTOR_V3C` (padre `MOTOR_V3`). **Pruebas:** 1 (más 2 de la pregunta 2, que clasifican y no deciden).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/motor_v3c_20261208.py`.
Cambio respecto a falla previa: el pozo del motor deja de incluir series con saltos de roll (K68) y H1 sin costo canónico, y la lectura pasa
a dos preguntas con placebos hermanos y selección al azar del mismo pozo (no es una campaña de picos ni de zonas).
Pedido de Nico (2026-12-08): «como el motor está confirmado, vamos a transferir todo lo investigado y trabajado recién para mejorarlo
[…] probablemente el motor tenga unos cuantos errores que recién ya hemos reconocido y solucionado».

## Auditoría: qué errores conocidos le tocan al motor V3-T
| Error | ¿Le toca? | Evidencia | Corrección |
|---|---|---|---|
| K68 (roll sin ajustar en M1 NT8) | **Sí** | `datos_v2.load_or_build_bars_v2` arma ES, NQ, YM, RTY, EMD y GC (D1 y H1) desde `*_M1_nonadj_utc.parquet` sin ajustar; la cartera 2026 de V3-T tiene IBS en NQ y ES | Fuera del pozo (la versión ajustada ya se midió aparte en `METASIMU_FUTUROS_D1_CONECTADO`) |
| H1 ruidoso y sin costo canónico (DAX 3 pb supuestos) | **Sí** | En futuros ajustados, quitar H1 llevó el motor de 0,15 a 0,39 | Fuera todo H1 (incluye EURUSD, USDJPY, WTI, NIKKEI, DAX H1) |
| K66 (exceso de caja) | Ya corregido | `cobra_rf` | — |
| K69 (fricción USDJPY) | Ya corregido | `_friccion_pct_series` | — |
| K61 (VIX exógeno) | No | `load_macro_state_daily` no lo usa el selector ni el generador | — |
| Lectura por placebo único (LECTURA-A1) | **Sí** | El motor se leía sólo contra cero | Se lee en dos preguntas |

## Qué se corre
- **Prueba (V3-C):** el selector de V3-T idéntico (K = 10, t del retorno total sobre DESC+REP anteriores al origen, generador fechado
  simétrico, ≤ 2 por activo, ≤ 4 por arquetipo, regenera cada año) sobre el pozo sin CME sin ajustar y sin H1. Medida: exceso de caja.
- **Referencia:** V3-T tal como estaba (0,452).

Pregunta 1: Sharpe anual en exceso de caja de la serie mensual de V3-C, DESC+REP de los orígenes 2010–2025 (cada año se evalúa con la
cartera elegida antes). Esos meses se usaron para diseñar el motor (V2 → V3-T), así que el estado es **TRIAJE** por construcción
(`no_usados_para_elegir=False`): no confirma ni promueve. Familia BH: 1 prueba.
Pregunta 2: sobre las mismas piezas elegidas, (a) su hermano NULO_SIM del generador (dirección al azar en las mismas ventanas) y (b) su
hermano NULO_DIR (mismo lado, momento al azar, mismo ciclo de actividad = exposición equivalente), con prueba pareada de la diferencia
mensual (una cola, p ≤ 0,10); y (c) selección al azar de 10 piezas del mismo pozo con los mismos topes (200 sorteos): ¿el selector agrega?

## Cómo se lee (decidido antes)
- **Regla operativa:** se adopta V3-C **sea cual sea el resultado**: es una corrección de integridad (integridad precede a
  interpretación). El número sólo informa el tamaño en el forward.
- Si V3-C cae más de 0,15 debajo de V3-T, se documenta que parte de la ventaja medida venía de series con saltos de roll o de H1 sin
  costo canónico, y el forward del motor se reduce a la mitad del tamaño hasta 12 meses de forward.
- Pregunta 2: ACIERTO si le gana a NULO_DIR; LADO si sólo a NULO_SIM; EXPOSICION si a ninguno. No mata.

## Antecedentes, lectura previa, potencia, diagnóstico y frecuencia
Antecedentes: «motor V3» — `motor_v3_20261130/RESULTADO.md` (V3-T 0,452 corregido K69), `metasimu_v2_holdout_20261129` (holdout A5
0,84), `metasimu_futuros_d1_conectado_20261205` (sin H1 0,39), `motor_v4_primas_20261205` (primas +0,05, p 0,19).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v7 — §0, §2 (K60 sólo DESC+REP), §3 (K66 exceso, K68 roll), §8, §10 frecuencia.
Potencia previa: 144 meses de DESC+REP; MDE de Sharpe con potencia 0,8 y α 0,10 = 0,61 (`lectura_dos_preguntas.mde_sharpe`). La
diferencia contra V3-T (≈ 0,1–0,2 esperada) no se distingue con este N: por eso la adopción es por integridad, no por el número.
Diagnóstico de mecanismo: sin grilla; una sola configuración. Se publica el número de activos distintos por origen y la cartera 2025.
Frecuencia: 10 piezas D1 con rotación anual (≈ 9–10 entradas por mes en V3-T); no hay variante más frecuente que compita: la H1 que se
saca es la más frecuente y se saca por integridad, y su efecto se publica como diferencia contra V3-T en R/mes y % de meses positivos.

## Justificación económica
El motor asigna entre reglas conocidas según dónde rinden hoy. Si parte de lo que «rendía» era un salto de roll (precio no ajustado) o un
H1 con costo supuesto, el selector estaba premiando artefactos; sacarlos deja sólo ventaja económica posible.

## Cómo podría refutarse
Si V3-C en exceso de caja es ≤ 0 en DESC+REP, el motor sin artefactos no tiene ventaja propia ni en triaje, y el forward del motor queda
sin tamaño. Si V3-C no le gana a la selección al azar del mismo pozo (p > 0,10), el selector no agrega y lo que queda es la prima del pozo.
