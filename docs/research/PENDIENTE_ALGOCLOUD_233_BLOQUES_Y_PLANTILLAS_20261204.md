# Pendiente — `AlgoCloud Building Blocks` (`233` Custom Blocks + `43` Random Groups) y `MNQ_RTH_Gap_ATR_Template` (2026-12-04)

Estado: PENDIENTE — insumo instalado localmente en SQX (`C:\StrategyQuantX145\user\`), reservado para una **nueva campaña futura** una vez cerrada la validación congelada de `MOTOR_BUILDER`.

## 1. Qué se instaló localmente
1. **`AlgoCloud Building Blocks` (Marketplace SQX):**
   - `extend/AlgoCloud Building Blocks/CustomBlocksImport.xml` (`233` bloques personalizados).
   - `extend/AlgoCloud Building Blocks/RandomGroupsImport.xml` (`43` grupos aleatorios).
2. **`Algo Lab 2026 Course Files: MNQ Futures, NinjaTrader 8`:**
   - `settings/StrategyTemplates/MNQ_RTH_Gap_ATR_Template.sqx`
   - `projects/MNQ NT8 Gap ATR Builder/project.cfx`
   - `settings/Configs/MNQ NT8 Gap ATR Build.cfx`

## 2. Por qué importa para EdgeLab
En `BUILDER_V2_VALIDACION` (`docs/research/builder_v2_validacion_20261203/RESULTADO.md`), el Builder con sus bloques estándar produjo volumen (`226` estrategias en `EURUSD H1` con ventaja mediana sobre nulos de `+0.27` Sharpe), pero **baja diversidad**: en `2012–2026 DESC` casi todas cargaron al mismo factor (ruptura/momentum intradía). Incorporar `233` bloques y `43` grupos nuevos —más el arquetipo específico `MNQ RTH Gap + ATR`— aporta materia prima estructural distinta para ampliar diversidad de mecanismos y señales.

## 3. Cuidados estructurales obligatorios antes de aplicarlos
1. **Aislamiento de la corrida vigente (`MOTOR_BUILDER`):**
   - **No** presionar `Import to AlgoWizard` ni activar estos bloques mientras corre `MOTOR_BUILDER` (`EURUSD s6..s20`, `USDJPY`, `XAUUSD`), para no contaminar ni reiniciar la configuración congelada pre-registrada en `docs/research/motor_builder_20261204/PREREGISTRO.md`.
2. **Auditoría causal obligatoria (look-ahead y `Shift=0`):**
   - Antes de usar cualquier bloque de `CustomBlocksImport.xml` o `MNQ_RTH_Gap_ATR_Template.sqx`, auditar su XML para descartar lecturas de vela en formación (`Shift=0` en marcos superiores `D1`/`H4`/`W1`) o filtros fijos de fechas/calendario (K48 / `F-FUNDEDSYNC-FECHAS-FIJAS`).
3. **Huso horario y costos canónicos:**
   - Verificar reloj de sesión (`EST+07` en Dukascopy/NT8 vs `America/New_York` en `K58`), correr en SQX con costos `0` y aplicar fricción canónica de `edgelab/costos.py` (`K34`) en el análisis.
4. **Techo temporal, nulos y gobernanza:**
   - Todo diseño/búsqueda en SQX queda estrictamente con techo `<= 2011-12-30` (o `DESC` de A5), validado contra **>= 19–20 corridas nulas** (`sqx_nulo.py --modo semanas`), con `PREREGISTRO.md` validado y contado en `TRIAL_REGISTRY_GLOBAL.jsonl` (`K32`/`K51`) **antes** de leer cualquier desenlace en `2012+` / `REP`.
   - Si se minan estos bloques hacia el Mini-Builder, respetar el tope `MAX_HIPOTESIS = 30` por hipótesis económica o evaluarlo como proceso completo (`MOTOR_MINI_BUILDER`).
