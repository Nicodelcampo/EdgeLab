# Handoff para la sesión local de Claude (Windows de Nico): fábrica SQX y tareas de NT8 (2026-11-30)

Estado: VIGENTE — instrucciones para la sesión local. Rama: `claude/vibrant-clarke-s9z6e2` (PR Nicodelcampo/EdgeLab#203).
Lo prepara la sesión en la nube. Reparto: lo que necesita SQX, NinjaTrader o la PC de Nico va acá; la selección, la lectura REP y los
posteriores los hace la nube.

## 0. Antes de empezar
1. `git fetch origin claude/vibrant-clarke-s9z6e2 && git checkout claude/vibrant-clarke-s9z6e2 && git pull`.
2. Leer, en este orden:
   - `CLAUDE.md`;
   - `docs/research/fabrica_sqx_20261130/PLAN.md` y `PREREGISTRO.md`;
   - `config/fabrica_sqx/ideas.json`;
   - `docs/infra/SQX_MT5_EDGELAB_INFRA.md`;
   - `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md`.
3. `python tools/estado.py`: rama, sincronización y árbol limpio.

## 1. Guardas que no se negocian
- **SQX:**
  - nada de `execute_shell` ni `run_python` de SQX sin `--permitir-riesgo` y el OK de Nico;
  - los datos con licencia «@» de SQX no salen de la aplicación (sí los CSV de operaciones);
  - borrar datos de SQX necesita OK de Nico.
- **Sin búsqueda genética.** Cada estrategia es una regla fija del catálogo con su celda de la grilla. Nada de optimizar fuera de la grilla.
- **Fechas:** todo rango termina el **2026-09-29** como máximo (lo impone `tools/sqx_corrida.py`); el holdout TERMINAL no se toca. Inicio:
  lo más antiguo que tenga Dukascopy para el símbolo, idealmente 2008-01-01.
- **Los tests de robustez de SQX** (Monte Carlo, walk-forward, What-If) se pueden correr y guardar, pero **no eligen ni descartan
  estrategias**. Ven todo el rango, incluidos los meses REP y HOLDOUT de A5.
- **No correr** `python tools/fabrica_sqx.py seleccionar` ni `rep`: los corre la nube. Una sola lectura REP por proceso.
- **Un escritor por directorio:** la sesión local escribe sólo en `sqx/fabrica/**` y, si hace falta, en el diccionario `COLS` o
  `SIMBOLO_A_FUTURO` de `tools/fabrica_sqx.py`. Commits chicos, `git show --stat` después de cada uno y push a la misma rama.
- **Antes de cada push** (el CI falla si no): `python tools/contexto_vivo.py --write`, `python tools/remediciones.py --write`, `python tools/familias.py --write`, `python tools/docs_index.py --write`, `python tools/existente.py catalogo --write` y, si se
  agregó un resultado, `python tools/factores.py agregar …` y `python tools/remediciones.py --write`. Después,
  `python -m pytest tests/foundation/test_product_registry.py tests/test_existente.py tests/research/test_factores.py tests/test_current_md.py -q`.
- Ningún secreto en el repo ni en el chat (túnel ngrok incluido). Operar con dinero real es sólo de Nico.

## 2. Tarea A — generar las familias SQX de la fábrica (la principal)
**Qué:** las filas con `motor = SQX` de `docs/research/fabrica_sqx_20261130/PLAN_CORRIDAS.csv` (catálogo v2, ver `ADENDA_V2.md`):
**322 estrategias**:
- 208 nuevas;
- 62 variantes de algo ya medido;
- 52 ya refutadas (se generan igual, como pidió Nico; no cuentan para la prueba principal).

Familias:
- F01–F05 y F14–F19: catálogo EdgeLab;
- D01–D23: estrategias del documento «TODAS LAS ESTRATEGIAS DEL CHAT»;
- G01–G04, G06, G07, G09 y G15: ampliación.

Cada familia en `config/fabrica_sqx/ideas.json` trae `entrada`, `salida`, `grilla` (las opciones a probar donde la regla del creador es
ambigua) y `fijos` (los valores base que no se varían).

**Cómo, por cada fila:**
1. **Programar la regla en SQX** (AlgoWizard o plantilla fija del Builder con bloques fijos).
   - Entrada, salida, stop y horario exactamente como en `ideas.json`, con los valores de la celda (`celda` del CSV).
   - **El nombre de la estrategia en SQX debe ser exactamente `estrategia`** (p. ej. `F01__NQ__k0.5`): la ingesta une por nombre.
2. **Datos:** el símbolo Dukascopy del instrumento.

   | Instrumento | Símbolo Dukascopy |
   |---|---|
   | NQ | `NQ_M1_dukas` |
   | ES | `SP_M1_dukas` |
   | YM | `DJ_M1_dukas` |
   | RTY | `USSC2000IDXUSD` |
   | GC | `XAUUSD_M1_dukas` |
   | CL | `LIGHTCMDUSD` |
   | EURUSD | `EURUSD_M1_dukas` |
   | USDJPY | `USDJPY_M1_dukas` |
   | ZB | `USTBONDTRUSD` |
   | ZN | si no hay símbolo de 10 años, se omite y se anota en el manifiesto |

   - Si el nombre difiere, se agrega a `SIMBOLO_A_FUTURO` en `tools/fabrica_sqx.py`.
   - Costos de SQX en 0: EdgeLab resta la fricción canónica del futuro.
3. **Horas (K58, el error más caro del mes):** las reglas están en hora de Nueva York (ET), salvo F15, que usa hora de Tokio (JST).
   - Confirmar la zona de los datos Dukascopy en SQX y convertir.
   - Verificar en **una muestra de 10 operaciones por familia** que entrada y salida caen a la hora declarada (p. ej. F01 compra 15:59 ET).
   - Anotar la verificación en el manifiesto.
4. **Placebo:**
   - `python tools/sqx_nulo.py crear <SIMBOLO> <TF> 1` crea la serie sintética.
   - La misma estrategia corre sobre ella con el nombre `NULO_<estrategia>`.
5. **Exportar todas las operaciones de todas las estrategias, pasen o no:**
   - `python tools/sqx_corrida.py exportar <ID>`, o `get_strategy_trades` por el cliente MCP;
   - destino: `sqx/fabrica/<corrida>/trades/<estrategia>.csv` (y `NULO_<estrategia>.csv`);
   - manifiesto en `sqx/fabrica/<corrida>/manifest.json`: máquina, versión de SQX, símbolo, rango, zona horaria, verificación de horas y
     cantidad de estrategias.
6. **Ingesta (control de formato):** `python tools/fabrica_sqx.py ingerir sqx/fabrica`.
   - Si dice «columnas no reconocidas», agregar los nombres reales de las columnas del CSV de SQX a `COLS` en `tools/fabrica_sqx.py`.
     Hacen falta la hora de cierre, el sentido y los precios de apertura y de cierre.
   - Committear el cambio y `OPS.csv.gz`.
7. **Commit y push** por tandas: por ejemplo, una familia por commit.

**Prioridad si no da el tiempo:**
1. Las **nuevas** de índices: F01, F02, F05, F19, D01–D02 (variantes), D08, D09, D11, D13–D17, G01–G04.
2. Oro, monedas y materias primas: D03–D05, F14–F18, G06, G07, G09, G15.
3. Al final, las `medida_refutada` (D07, D12, D19, D21–D23).

**Grillas:** cada celda es una estrategia aparte con su propio nombre (`F01__NQ__k0.5`). Si SQX corre la grilla como optimización, hay que
exportar las operaciones de **cada** combinación, no sólo de la mejor.

**Sin costo canónico:** G15 (gas natural, NG). Se genera igual; EdgeLab no la usa hasta que Nico apruebe su costo. Si es posible, anotar en
el manifiesto el spread típico de NG en Dukascopy, como dato para esa decisión.

**Si SQX no puede expresar una regla tal cual** (por ejemplo, el día gotobi de F15 o la hora del dato EIA de F14): no inventar una
aproximación. Anotarla en el manifiesto como «no expresable en SQX» y la nube la corre en EdgeLab.

## 3. Tarea B — FundedSync original en hora de Chicago (riesgo operativo)
**Por qué:** en las grillas del 20-nov, con NT8 en hora de Argentina, Z, O y F del producto operaban a la hora de reloj de Chicago en el huso
equivocado (Z a las 06:32 ET). Ver `docs/research/paridad_imagen_vendedor_20261130/RESULTADO.md` §6.

**Pasos** (los de la interfaz de NinjaTrader los hace Nico si la sesión no tiene control de la PC):
1. NinjaTrader → Tools → Options → General → Time zone: **(UTC-06:00) Central Time** (o Windows en hora de Chicago).
2. Strategy Analyzer con FUNDEDSYNCSTACK de fábrica, **con T y Z activos**, NQ 12-26:
   - datos cargados desde 2023-01-01 (un año de calentamiento);
   - análisis 2024-01-01 → 2026-09-30.
3. Exportar la grilla de operaciones (CSV) a `docs/research/paridad_imagen_vendedor_20261130/grillas_nt8_ct/`.
4. Commit y push. La nube corre `python tools/paridad_imagen_vendedor_20261130.py grillas` con la grilla nueva y verifica que T entra a la
   apertura regular de Nueva York.

## 4. Tarea C — EdgeLabCartera en el Strategy Analyzer (verifica la corrección OCO del 26-nov)
1. Copiar a `Documents\NinjaTrader 8\bin\Custom\Strategies\` estos archivos de `nt8/strategies/`:
   - `EdgeLabCartera.cs`, `EdgeLabCarteraBook.cs`, `EdgeLabCarteraEngines.cs` y `EdgeLabFundedSyncCore.cs`;
   - `EdgeLabCanasta.cs`, si se usa.

   Antes de copiar: `python tools/nt8_compilar.py` debe decir COMPILA. Compilar en NinjaScript Editor (F5).
2. Archivos de datos en `Documents\NinjaTrader 8\EdgeLab\`:
   - `datos\cboe_vol_diario.csv` (`python tools/exportar_vix_nt8.py`);
   - `noticias\calendario_usd_tier1.csv` (copiar de `config/noticias/`).
3. Strategy Analyzer, MNQ 12-26, datos desde 2023-01-01, análisis 2024-01-01 → 2026-09-30:
   - **Instancia 1:** preset Personalizada con `Composicion = MNQ:T=1,R=1,Z=1`.
   - **Instancia 2** (opcional, cuenta con overnight): preset Interdía con `MNQ:C2VZ=1`.
4. Exportar las operaciones y el Output (líneas `DESTRABE`, `DESCUADRE` y `DIAG`) a `docs/research/cartera_nt8_20261125/sa_20261130/`.
5. La nube compara con el arnés (`tools/nt8_cartera_paridad.py`).

## 5. Tarea D — flujo semanal de datos (habilita el forward de T, R, Z y del motor)
- `docs/forward/FLUJO_SEMANAL.md`: exportar el M1 de NT8 (NQ, ES, YM, RTY y GC) de la última semana y subirlo como está documentado.
- Sin esto, la confirmación por forward no avanza.

## 5b. Tarea E — exportar el Builder V2 para validarlo en 2012–2026 (prioridad alta, 2026-12-03)
Pre-registro ya contado: `docs/research/builder_v2_validacion_20261203/PREREGISTRO.md` (14 mecanismos). **No mirar resultados de 2012 en
adelante en SQX** (ni curvas ni métricas): sólo exportar.
1. Re-correr el extractor con la corrección del 2026-12-03 (`python tools/sqx_extraer_mecanismos.py …`, misma línea que en
   `PROPUESTA_MECANISMOS_BUILDER_SQX.md`) y quedarse con los mecanismos PROMOVER (deberían ser 14; los de Sharpe OOS < 0 sin nulo ya no pasan).
2. Para cada mecanismo: **todas** las estrategias de `BUILDER_V2_REAL` con esa firma, y las de `BUILDER_V2_NULO_b1..b5` con la misma
   firma (control). Exportar su `.sqx` a `sqx/fabrica/builder_v2_valid/sqx/<corrida>/<estrategia>.sqx`.
3. Backtest de cada una **sin cambiar nada**: EURUSD H1 Dukascopy, 2003-06-01 → 2026-09-29, costos 0, 1 lote fijo. Sin optimizar, sin
   Monte Carlo que elija. Exportar las operaciones a `sqx/fabrica/builder_v2_valid/trades/<corrida>/<estrategia>.csv` (apertura, cierre,
   sentido, precios y stop inicial si SQX lo da).
4. Manifiesto `sqx/fabrica/builder_v2_valid/manifest.json`: versión de SQX, símbolo, zona horaria de los datos, rango, cantidad de
   estrategias por mecanismo y por corrida.
5. Commit y push (antes, los regeneradores de la sección 1). La nube corre el análisis pre-registrado y la única lectura de REP.

## 5c. Tarea F — corridas del motor del Builder (validación del motor, 2026-12-04)
Pre-registro: `docs/research/motor_builder_20261204/PREREGISTRO.md`. **No mirar ningún resultado de 2012 en adelante.**
1. Mismo Builder congelado que `tools/sqx_builder_v2.py` (IS 2003-06-01 → 2008-12-31, OOS 2009-01-01 → 2011-12-30), sin cambiar bloques ni filtros.
2. EURUSD H1: re-exportar el **top-200 por Sharpe OOS 2009–2011** COMPLETO (no sólo las firmas promovidas) de `BUILDER_V2_REAL` y
   `BUILDER_V2_NULO_b1..b5`; correr 15 nulos nuevos (`python tools/sqx_nulo.py crear EURUSD H1 <semilla 6..20> --modo semanas`).
3. USDJPY, XAUUSD y NQ_M1_dukas H1: 1 corrida real + 20 nulas cada uno (semillas 1..20).
4. Cada estrategia del top-200 de cada corrida (real o nula) se corre en el símbolo **real** 2003-06-01 → 2026-09-29, costos 0, 1 lote.
   Exportar `.sqx` y CSV de operaciones (mismas columnas que la tarea E) en `sqx/fabrica/motor_builder/{sqx,trades}/<SIMBOLO>/<corrida>/`,
   con `manifest.json` (corridas completas, semillas, estrategias por corrida). Si no da el tiempo, priorizar: EURUSD completo, luego un símbolo
   por vez con sus 20 nulos (un símbolo con < 19 nulos no entra).

## 6. Al terminar cada tarea
- Commit con mensaje claro, `git show --stat` y push a `claude/vibrant-clarke-s9z6e2`.
- Avisar en la conversación de la nube (o dejar una nota en `sqx/fabrica/ESTADO.md`): qué se generó, qué no y por qué.
