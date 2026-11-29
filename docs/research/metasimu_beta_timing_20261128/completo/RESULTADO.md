# METASIMU_BETA_TIMING — corrida `--completo` en la máquina de Antigravity (2026-11-28)

Estado: RESULTADO — mismas 3 pruebas pre-registradas en [../PREREGISTRO.md](../PREREGISTRO.md) (sin pruebas nuevas en el contador), sobre el
universo completo que el entorno de Claude no tenía: 27 series (CME D1/H1, FX H1, 16 ETFs) + 12 estrategias multi-activo = **685
estrategias**, 7 orígenes de 24 meses (2012–2024), **100 desplazamientos** (`edgelab/metasimu/nulo_timing.py`), HOLDOUT A5 y TERMINAL fuera.

Implementación: `tools/auditoria_y_metasimu_v2_unificado_20261128.py::run_m5_completo`. Para que corra en minutos, el nulo de una serie
está vectorizado (`_vectorized_v1_timing`: media de los 100 desplazados a nivel barra, que es lineal, y un solo `groupby` diario). Usa los
mismos desfases (`NT.desfases`, semilla 20261128) y el mismo motor que `backtest_single_series`; las multi-activo usan
`NT.descomponer_pesos` sin cambios. **Pedido a Claude:** verificar la paridad contra `tools/metasimu_m5_beta_timing.py --completo` en una
muestra de estrategias.

## Resultado (meses DESC+REP fuera de muestra, 126 meses)
| Cartera | Total Sh (t) | **Timing Sh (t)** | Exposición Sh (t) | IC 95 % del timing | t por origen (timing) |
|---|---|---|---|---|---|
| Top1 | 0,15 (0,49) | 0,23 (0,74) | −0,15 (−0,49) | [−0,38; 0,84] | 0,79 |
| Top5 | 0,50 (1,62) | 0,52 (1,69) | 0,03 (0,09) | [−0,09; 1,13] | 2,77 |
| **Top10 (P1, primaria)** | 0,74 (2,38) | **0,49 (1,59)** | 0,47 (1,53) | [−0,12; 1,10] | 2,29 |
| Top25 | 0,51 (1,64) | 0,23 (0,75) | 0,43 (1,38) | [−0,37; 0,84] | 1,46 |
| No validadas 0,8 ≤ t < 2 (P2) | 0,60 (1,95) | 0,19 (0,60) | 0,50 (1,63) | [−0,42; 0,79] | 0,69 |
| Top10 fechado | 0,70 (2,27) | 0,51 (1,64) | 0,36 (1,17) | [−0,10; 1,12] | 2,45 |
| P5 fechado decorrelacionado (descriptivo, no pre-registrado) | 0,51 (1,66) | 0,29 (0,94) | 0,52 (1,70) | [−0,32; 0,90] | 0,70 |

- Efecto mínimo detectable (α 0,05, potencia 0,8) ≈ 0,77 de Sharpe en todas las filas (K65): con 126 meses, un timing real de 0,3–0,5
  queda por debajo del umbral la mayor parte de las veces.
- Veredictos pre-registrados: P1, P2 y P3 **NO_CONCLUYENTE** (ninguna llega a t 1,645 mensual). BH q = 0,10 sobre las tres: **P1 (timing
  de la Top-10) y P3 (exposición) pasan**; P2 no.
- Universo DR: el 58,7 % de las estrategias tiene timing positivo; el sesgo comprado explica el total (corr 0,42) pero no el timing
  (corr −0,09).

## Lectura
1. **Con 3 veces más series, el timing de la Top-10 pasó de 0,29 (t 0,95, 9 series) a 0,49 (t 1,59)**, y la Top-10 fechada a 0,51
   (t 1,64). Quedó en la zona gris del criterio de `DECISIONES_COMO_SEGUIR_20261128.md` (1 ≤ t < 1,645), pegado al umbral, y no en la
   zona «< 1 → es exposición». Es lo que se espera si hay un timing real de ≈ 0,4–0,5 que la muestra chica no alcanzaba a ver.
2. Ahora la ventaja del motor es **mitad timing y mitad exposición** también en el universo completo (0,49 + 0,47 en la Top-10).
3. Más K no sube el timing (Top25 0,23; no validadas 0,19): concentrar en las mejores por t sí lo sube. Esto contradice «promediar muchas
   no validadas rescata timing» y confirma la observación de Claude: lo que suma K es exposición.
4. El P5 decorrelacionado de V1 da menos timing (0,29) que la Top-10 cruda: la decorrelación greedy deja afuera reglas con timing y entra
   exposición diversificada. Es descriptivo (no pre-registrado) y hay que repetirlo en V2.

Diagnóstico de grilla: no aplica — mismas 3 pruebas pre-registradas, sin parámetros nuevos; las filas Top1/5/25 y P5 son descriptivas.
Episodios: 7 orígenes 2012–2024 de 24 meses en DESC+REP; series auditables en `RESULTADO.json` y `UNIVERSO_DR.csv.gz`.

Aporte al referente: con el universo completo, el timing del motor deja de ser «indistinguible de cero» y queda en t ≈ 1,6, justo debajo
del umbral pre-registrado. Lo que decide ahora es más N independiente (V2: 56 series y 16 orígenes), no descartar el motor.
