# Lanzar el meta-simulador V2 fuera de esta máquina (Kaggle u otra)

- **Fecha:** 2026-11-28 · **Rama:** `audit/claude-20261127-sin-forward`
- **Pre-registro:** `PREREGISTRO.md` (18 pruebas contadas en `docs/research/TRIAL_REGISTRY_GLOBAL.jsonl`). **No se toca.**
- **Estado:** código subido, **corrida NO cerrada**. En la máquina local quedó corriendo (PID 14668, desde 15:09) y se juzgó demasiado lenta; se relanza en la nube.

## Qué corre el script

`tools/auditoria_y_metasimu_v2_unificado_20261128.py` hace **cuatro corridas en serie**, no sólo V2:

1. M5 `--completo` (V1, 39 series) → `docs/research/metasimu_beta_timing_20261128/completo/`
2. **Meta-simulador V2** (56 series, 100 desplazamientos) → `docs/research/metasimu_v2_20261128/V2_RESULTADOS_UNIFICADOS.json`
3. Auditoría cripto spot 2018-2020 → `docs/research/cripto_ofi_pre_2017_2020_20261128/AUDITORIA_LONG_ONLY_Y_MARGEN.json`
4. `CARRIL2_VOL_LOCAL` ASX200 → `docs/research/carril2_vol_local_20261127/`

Cierre final: `docs/research/auditoria_claude_20261128/AUDITORIA_ANTIGRAVITY_NUMEROS.json`.

Cada corrida exige que su pre-registro esté contado (`exigir_contada`).

## Datos que NO están en git y hay que subir

| ruta | tamaño | qué es |
|---|---:|---|
| `data/m1dk/` | ~2,4 GB | CSV M1 de origen |
| `data/m1nt8/` | ~456 MB | M1 de NT8 + `cboe_volatility_daily.parquet` |
| `data/metasimu_cache/` | ~254 MB | cache (`barras_v1/`, `barras_v2/`, `universo_v2.npz`) |
| `data/macro_risk_premia/` | ~3 MB | series macro |
| `data/crypto_binance_spot_ofi_2017_2020/` | ~3,5 MB | parquets spot OFI (corrida 3). Sin ellos `load_spot_ofi_universe` los **descarga de Binance** con 32 hilos: subilos para no depender de la red |

## Qué pasó en la corrida local (2026-11-28)

El proceso local (PID 14668) **terminó a las ~18:51 sin completar**: escribió `V2_RESULTADOS_UNIFICADOS.json` (corrida 2) y murió antes de escribir algo de la corrida 3 (cripto), de los gráficos o de `AUDITORIA_ANTIGRAVITY_NUMEROS.json`. Sin log no se sabe la causa. Ese JSON local de V2 **no se commiteó**: no tiene `RESULTADO.md` ni cierre. Si en Kaggle se repite el corte en la etapa 3, el log de `tee` va a mostrar el error.

**Si subís `data/metasimu_cache/` completo, `data/m1dk/` puede no hacer falta**: `datos_v2.load_or_build_bars_v2` reusa las barras cacheadas (`barras_v2/` o `barras_v1/`) antes de ir a los CSV. Verificalo: si falta alguna serie del cache, va a buscar el CSV y falla sin él.

## Paso previo que faltaba (agregado por Claude, 2026-11-29)
La etapa 2 lee `data/metasimu_cache/catalogo_v2.parquet` y `universo_v2.npz`. Si no existen, antes hay que correr:
```bash
python -u tools/metasimu_v2_m1_universo.py
```
Sin ese paso, la corrida unificada falla al empezar la etapa 2 (pasó en la nube el 2026-11-29).

## Cómo lanzarlo

```bash
git checkout audit/claude-20261127-sin-forward
pip install -r requirements.txt          # o el entorno del repo
# copiar data/ con la misma estructura de carpetas, relativa a la raiz del repo
python -u tools/auditoria_y_metasimu_v2_unificado_20261128.py 2>&1 | tee corrida_v2.log
```

**Guardá el log con `tee`.** En la corrida local no hubo log en disco y fue imposible saber en qué etapa estaba.

## Único cambio de código respecto de lo que corría localmente

`ART_DIR` (copia de gráficos al panel de Antigravity) apuntaba a una ruta de Windows fija. Fuera de esa máquina, `savefig` **reventaba al final, después de horas de cálculo**. Ahora se saltea si la carpeta no existe, y se puede redirigir con la variable `EDGELAB_ART_DIR`. No afecta números.

## Cierre, cuando termine (sin cambiar el diseño)

1. `RESULTADO.md` de cada corrida con «Estado:», «Diagnóstico de grilla:» y «Episodios:».
2. Ningún número de meses HOLDOUT/EMBARGO de A5 ni de fechas ≥ 2026-10-01.
3. Por corrida: `python tools/factores.py agregar <archivo.json>` y entrada al final de `docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md`.
4. Regenerar: `tools/familias.py --write`, `docs_index.py --write`, `contexto_vivo.py --write`, `remediciones.py --write`, `existente.py catalogo --write`, `check_modules.py`.
5. Tests: `pytest -q tests/research/test_factores.py tests/foundation/test_product_registry.py tests/test_persistencia_contexto.py tests/test_diagnostico_obligatorio.py tests/research/test_metasimu*.py`.
6. Commit con rutas explícitas (nada de `data/`), push. Si el remoto avanzó: merge, nunca rebase ni force-push.
7. Reportar: timing/alpha fuera de muestra de la Top-10 con t e intervalo, comparación contra `GEN_NULO_DIR`, si el netting mejora a la ejecución separada. IC y MDE en todo nulo (K65).
