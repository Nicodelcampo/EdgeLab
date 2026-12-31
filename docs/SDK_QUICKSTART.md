# EdgeLab SDK Quickstart — Guía de 1 Página para Agentes

Estado: VIGENTE (`2026-12-31`).

**Regla de oro:** antes de reescribir cualquier lector M1, bootstrap, cálculo de costos o pre-registro en un script ad hoc, importa `edgelab.sdk` o usa el CLI `python -m edgelab`. `tests/test_existente.py` falla si duplicas funciones de `>= 6` sentencias.

## 1. Los módulos de `edgelab.sdk`
| Módulo | Qué provee | Funciones principales |
|---|---|---|
| `edgelab.sdk.datos` | Carga segura `< 2026-10-01` (`TERMINAL` sellado), husos locales y lag K61 / roll K68 | `inventario_datos()`, `cargar_vix_dtb3_causal()`, `vix_dtb3_previo_para_fechas()`, `cargar_calendario_eventos()`, `cargar_sesiones_nt8()`, `cargar_sesiones_dukascopy_m1()` |
| `edgelab.sdk.ticks` | Ticks crudos saneados: contrato del catálogo decidido la víspera, sin la sesión de roll ni la siguiente, sellado por metadatos | `sesiones(sym)`, `leer(sym, ("DESC",))`, `limpiar(d, contrato)` |
| `edgelab.sdk.indicadores` | Indicadores causales y perfil de volumen RTH / RVOL | `calcular_tod_rvol()`, `perfil_rth_diario()`, `calcular_lat_mapa_compuesto()`, `detectar_failed_auction_va()`, `condiciones_perfil_y_rvol()` |
| `edgelab.sdk.costos_swap` | Costos canónicos K33 + financiamiento overnight CFD y carry T-Bills | `friccion_rt_puntos()`, `estimados_permitidos()`, `swap_overnight_r()`, `carry_anual_venue()` |
| `edgelab.sdk.stats` | Estadística uniforme de research | `bh_fdr()`, `bootstrap_p_mensual()`, `sharpe_ic90_bloques()`, `mdd_acumulado()`, `neff_correlacion()`, `bloques_contiguos()` |
| `edgelab.sdk.cartera` | Combinación causal ex-ante (`1/SD` en `DESC+REP`) y colas | `combinar_ex_ante_1sd()`, `correlacion_cola_izquierda()`, `estres_episodios_mensual()` |
| `edgelab.sdk.gobernanza` | Pre-registros válidos, shards sin conflictos git y aperturas A6 | `plantilla_preregistro()`, `verificar_preregistro()`, `bloquear_campana()`, `registrar_apertura_segura()` |
| `edgelab.sdk.cloud_kit` | Utilidades A5/DESC, BH-FDR y meseta para jobs en Colab/Kaggle | `is_desc_ymd()`, `assert_only_desc()`, `bh_fdr_desde_t()`, `chequear_meseta()` |
| `edgelab.sdk.forex_props` | Swaps asimétricos K33 y órdenes límite con `fill-through` estricto | `costo_fx_prop()`, `simular_limite_ticks()`, `resumir_seleccion_adversa()` |

## 2. CLI Transaccional (`python -m edgelab`) y Herramientas Troncales
Reparto: **EdgeLab** hace antecedentes, conteo, compuertas, cuentas, documentos e índices; **el agente** pone la hipótesis, el criterio y la lectura.
- `python -m edgelab inicio` — primer comando de la sesión: qué requiere atención, campañas contadas sin cerrar y pistas vivas.
- `python -m edgelab buscar "<idea>"` — antecedentes (incluidas ramas abiertas) y código del repo que ya lo hace.
- `python -m edgelab puerta <id>` — puerta previa a la corrida.
- `python -m edgelab potencia --t 1.0 --meses 39 --desde 2021-01` (antes de abrir REP u HOLDOUT: t esperado y potencia con los meses que quedan; si es baja, no se gasta la lectura)
- `python -m edgelab movimiento SI:GC --ventana 10:00-15:55` (antes de pre-registrar una idea intradía: movimiento contra costo, de un mercado o un par, sin mirar ganancias ni gastar pruebas)
- `edgelab.sdk.regla_fija.correr(carpeta, operaciones)` — reglas fijas: el agente escribe `operaciones()` (una fila por operación) y EdgeLab mide, aplica BH, placebo, costo, REP, época y episodios. `cerrar` precarga tablas y frecuencia desde ahí.
- `python -m edgelab cuenta <serie.csv.gz> --col <neto> --minimo <min_dia> --plan FTMO_DOS_PASOS` — cuentas prop por saldo (`config/propfirms/cuentas_saldo_fijo.json`, incl. `THE5ERS_HIGH_STAKES_100K` y `FUNDEDNEXT_STELLAR_2STEP_100K`). Su bloque `guia_prop` es **consultivo**: `RENTABLE_NO_DESCARTAR` nunca descarta estrategias con ventaja neta propia. No usar simuladores viejos de `tools/`.
- `python -m edgelab colab-run` / `sync-kaggle-catalog --write` / `cerrar-desc <carpeta>` / `radar` / `techo-fx --simbolo <SYM>` — ejecución Colab segura, catálogo Kaggle vivo (`config/kaggle_catalog.json`), cierre automático `DESC` (fugas/BH-FDR/meseta), radar de pistas y techo de costos FX/binarias.
- `python -m edgelab cerrar <id> --commit` — la primera vez crea `LECTURA.json`; completada, arma `RESULTADO.md` con los números citados (`{{prueba/sharpe}}`), el factor, MEDIDO/NO MEDIDO, índices, tests y commit.
- `python -m edgelab doctor-datos` — audita disponibilidad de los 13 datasets de [datasets_locales.json](../config/datasets_locales.json) sin tocar rutas selladas.
- `python -m edgelab recursos` — lista en una pantalla SDK, datasets, condiciones y rutas (directorio vivo en [RECURSOS_EDGELAB.md](RECURSOS_EDGELAB.md)).
- `python -m edgelab nueva-campana <id> --familia <FAM> --idea "..."` — consulta antecedentes y genera `PREREGISTRO.md` validado.
- `python -m edgelab bloquear <id> --familia <FAM> --n-pruebas <k> [--shard]` — commitea `PREREGISTRO.md` y registra pruebas (global o `trial_shard.json` en ramas paralelas).
- `python -m edgelab auditar <archivo.csv.gz|json>` — reporta `Sharpe`, `IC90`, `MDD` y estrés de episodios.
- `python tools/cierre.py` — regenera todos los índices, sincroniza `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`/skills y corre la suite completa de gobernanza.
- `python tools/boleta_diaria_nucleo3p.py --capital 25000 --modo etf --fecha 2026-09-30` — emite boleta diaria del **Núcleo 3P Confirmado** (`IBS_US2 + TEMPORADA_INTL4 + CRIPTO_COMBO`).

## 2 bis. Armar una corrida sin escribir código
```bash
python -m edgelab piezas ibs                 # qué hay, desde qué hora se conoce y con qué parámetros
python -m edgelab armar mi_lote --senal IBS10:tope=0.15 PANICO --mercados NQ ES --ventana 18:05-15:55 09:31-15:55 --stop no 1.5 --correr
python -m edgelab armar mi_orb --senal SIEMPRE --mercados NQ --ventana 09:30-15:55 --unidad sesion20 --entrada ruptura_rango --disparos 2 --stop 0.4 --correr
python -m edgelab revisar                    # ninguna pieza mira el futuro y los datos están sanos
python -m edgelab estrategias ORB_NQ --write # audita una estrategia y deja su regla y sus operaciones de referencia
python -m edgelab paridad ORB_NQ nt8.csv     # columnas: mercado, sesion, lado, entra_ny, precio_entrada, precio_salida
```
Lo que `armar` no combina se escribe en `FICHAS.json` (formato en `edgelab/sdk/fichas.py`).

## 3. Reglas de CI (Evitar los 5 Errores Clásicos)
1. **Cero `matplotlib`, `scipy` o `requests` dentro de `edgelab/` o `tools/`**: todo gráfico va en `viz/` (`test_dependencias_lock.py`).
2. **Cero constantes en mayúsculas como defaults** (`def fn(x=MI_CONSTANTE):` falla en `test_parametros_por_defecto.py`; usar literales o `None`).
3. **Cero funciones llamadas `simular*` / `_sim*`** en `edgelab/` o `tools/` sin test de calibración K28 (`test_guardas_principiante_20261117.py`).
4. **No leer jamás `TERMINAL >= 2026-10-01`**: siempre recortar `cboe_volatility_daily.parquet` y usar `edgelab.holdout`.
5. **Todo `RESULTADO*.md` nuevo** debe incluir `Frecuencia:`, `Lectura en dos preguntas:` y registrarse en `docs/research/FACTORES.jsonl` + `config/modules.json` si se crean paquetes en `edgelab/`.
