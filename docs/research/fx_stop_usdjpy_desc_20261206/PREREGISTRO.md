# FX_STOP_USDJPY_DESC: Validación estructural STOP en USDJPY DESC virgen frente a drift pasivo y timing (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO — EF2/EF3. Evalúa estrictamente el bloque **DESC** virgen de A5 en `USDJPY` (`2012-01-01 → 2026-09-29`, `~2.190` días hábiles); el bloque `REP` de `USDJPY` ya fue leído en `MOTOR_BUILDER` (por eso queda separado como diagnóstico cruzado / serie `DESC+REP`), y `HOLDOUT A5` junto con sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS. Familia nueva `FX_STOP_USDJPY_DESC` (padres `MOTOR_BUILDER`, `MINI_BUILDER_STOP_V4`). **Pruebas:** `4` (`CANASTA_REAL_170`, `FAM_BREAKOUT_HL_RANGE_EXP`, `FAM_BB_BAND_MACD`, `FAM_ATR_MA_TREND`), BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-06): analizar con rigurosidad metodológica y estadística las estructuras `STOP` de `USDJPY` (tras `MOTOR_BUILDER`) para extraer conclusiones reales y medir su aporte a la cartera multi-frente (`Cripto 1D+4H + Carril 2`).

Cambio respecto a falla previa: corrige las dos limitaciones que provocaron `NO_CONFIRMA` en `MOTOR_BUILDER` (`p_Fisher = 0,54959`) y evita el error de `MINI_BUILDER_STOP_V4` (`F-MINI-BUILDER-STOP-V4-NO-LANZAR`, no lanzar SQX nuevo):
- (1) `MOTOR_BUILDER` comparó las `200` reglas reales de `USDJPY` contra `20` corridas nulas que usaban **exactamente la misma plantilla estructural `STOP`** (los propios nulos lograron Sharpe neto mediano `0,6492` y canasta `1,439` en `REP`, anulando la diferencia `real - nulo`). Aquí cambiamos la pregunta nula: medimos si las familias estructurales `STOP` reales (`BUILDERV2_REAL`, ya generadas con techo `2011-12-30`) vencen tanto al **drift pasivo de `USDJPY`** (regresión lineal `alpha = ret_canasta - beta * ret_USDJPY`) como a un **nulo estricto direccional/timing por operación** (`200` placebos de flip aleatorio de signo `+-1` por operación conservando marcas temporales exactas y fricción `K69`, plus descomposición `Buy` vs `Sell`), sobre **`~2.190` días hábiles de `DESC` virgen (`~3,45x` más muestra que `REP`)**.
- (2) No usa ninguna regla de `F-SQX-CATALOGO-NO`, `F-ORB-EMA20-NQ-STOP-OPUESTO` ni `F-EXTERNAS-ESTRUCTURALES-REFUTADA`.

Antecedentes:
- `python tools/antecedentes.py "USDJPY STOP breakout drift timing" --familia FX_STOP_USDJPY_DESC`
- `docs/research/motor_builder_20261204/RESULTADO.md` (`MOTOR_BUILDER`: `USDJPY` canasta real `REP` Sharpe `1,436`, firmas enriquecidas `BREAKOUT_HL+RANGE_EXP`, `BB_BAND+MACD`, `ATR+MA_TREND`).
- `docs/research/metasimu_beta_timing_20261128/RESULTADO.md` (`F-METASIMU-EDGE-DEL-MOTOR-ES-EXPOSICION`: obligación de separar timing de exposición pasiva).
- `docs/research/cartera_multifrente_20261205/RESULTADO.md` (`Cripto 1D+4H + Carril 2` confirmado `HOLDOUT A5` Sharpe `1,850`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K69/K34: fricción canónica `edgelab/costos.py` por operación: `6J * openPrice^2 / 0,01` (aprox. `2,31` pips a `110` y `4,30` pips a `150` en `USDJPY`), reportando bruto (`0` pips) junto al neto (`CM-BRUTO-ADEMAS-DE-NETO`).
- K58: datos SQX en `EST+07 → NY = -7h`; verificación obligatoria de `0` aperturas en sábado NY antes de computar métricas.
- K28: no hay simulador nuevo; agregación exacta de operaciones SQX exportadas en `sqx/fabrica/motor_builder/trades/USDJPY/`.
- K51/K32: pre-registro committeado antes de contar `4` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`EURUSD` y `USDJPY`) y `>= 2026-10-01` estrictamente sellados.

Potencia previa: sobre `~2.190` días hábiles vírgenes de `DESC` (`2012-01 → 2026-09`, `~8,7` años efectivos), el error estándar anualizado del Sharpe es `SE = sqrt(252 / 2190) ≈ 0,339`, lo que otorga un MDE (`80%` potencia, `alpha = 0,025` unilateral) de `≈ 0,85` de Sharpe (y tras corrección BH sobre `4` pruebas, `≈ 1,00`). Con los `200` placebos de flip de signo por operación, la resolución mínima de `p_timing` es `1 / 201 ≈ 0,005`.

Diagnóstico de mecanismo: evaluación sin grilla ni re-optimización de `4` canastas congeladas en `IS (2003-2011)` (`RHO = 0,60` diario en `IS`, representante mediano de Sharpe IS por clúster, escalado por `std_IS`) leídas una sola vez en `USDJPY DESC` (`2012-2026`):
1. `CANASTA_REAL_170`: canasta completa de clústeres de `USDJPY/BUILDER_V2_REAL` (`200` estrategias).
2. `FAM_BREAKOUT_HL_RANGE_EXP`: sub-canasta de estrategias reales cuya firma contiene `BREAKOUT_HL` y `RANGE_EXP` (`36` estrategias en `.sqx`).
3. `FAM_BB_BAND_MACD`: sub-canasta de estrategias reales cuya firma contiene `BB_BAND` y `MACD` (`25` estrategias en `.sqx`).
4. `FAM_ATR_MA_TREND`: sub-canasta de estrategias reales cuya firma contiene `ATR` y `MA_TREND` (`11` estrategias en `.sqx`).

Diagnósticos secundarios (no alteran el veredicto BH):
- Descomposición `Buy` vs `Sell` neta en `DESC`.
- Comparación frente a las `20` canastas `BUILDER_V2_NULO_s01..s20` en `DESC`.
- Correlación mensual y efecto en Sharpe / MDD / Calmar al agregar `FX STOP (USDJPY DESC+REP)` y `EURUSD+USDJPY (REP)` a la cartera confirmada `Cripto 1D+4H + Carril 2` (`2021-01 → 2026-09`, `HOLDOUT A5` FX intacto).

Criterio de confirmación (`CONFIRMA`):
- Al menos `1` de las `4` hipótesis obtiene `q_BH <= 0,10` con `Sharpe_neto_DESC >= 0,70`, **Y**
- El alfa neto tras remover el drift pasivo de `USDJPY` (`b_desc = alpha + beta * ret_USDJPY`) obtiene `t_nw(alpha) >= 1,96` (`p_alpha <= 0,025`) y vence al nulo direccional/timing de `200` flips (`p_timing_flip <= 0,05`).

## Justificación económica
Las entradas `STOP` sobre ruptura de rangos (`BREAKOUT_HL+RANGE_EXP`) o expansiones de volatilidad (`BB_BAND+MACD`, `ATR+MA_TREND`) capturan asimetría de colas direccionales cuando el flujo institucional barre órdenes `stop` concentradas. Sin embargo, dado que `USDJPY` tuvo una fuerte tendencia alcista secular en `2012–2026` (`77 → 155`), es indispensable verificar empíricamente en `DESC` virgen si el rendimiento neto observado en `REP` (`Sharpe 1,436`) proviene de timing genuino en ambos lados o simplemente de exposición larga pasiva al yen depreciándose.

## Cómo podría refutarse
- Ninguna de las `4` canastas supera `q_BH <= 0,10` con `Sharpe_neto_DESC >= 0,70`.
- El rendimiento de `USDJPY STOP` en `DESC` desaparece al restar `beta * ret_USDJPY` (`t_nw(alpha) < 1,96`) o cae dentro del nulo de `200` flips de signo por operación (`p_timing_flip > 0,05`), o depende exclusivamente de operaciones `Buy` con `Sell <= 0` bruto.
- La inclusión de `FX STOP` en `Cripto 1D+4H + Carril 2` reduce o deja estancado el Sharpe/Calmar respecto a `Cripto 1D+4H + Carril 2`.
