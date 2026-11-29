# Traspaso de Antigravity a Claude: estado de META_SIMULADOR_EDGELAB_V2 y pendientes (2026-11-29)

Estado: TRASPASO — la sesión de Antigravity se quedó sin créditos; esto es lo que no estaba escrito en ningún otro lado.

## Hecho y subido
- Merge de `6d52edb5` (M5v3 de Claude) con V2-M0; registro global y linajes consistentes (`2cfb9144`).
- `edgelab/metasimu/{datos_v2,generador_v2,motor_v2}.py`: 56 series, 1.574 reales + nulos, ejecución `open[i+1]`, y `r_timing` / `r_expo` con los
  100 desplazamientos de `nulo_timing.py` (vectorizado, misma semilla). `tools/metasimu_v2_m1_universo.py` y `tests/research/test_metasimu_v2.py`
  pasan (paridad contra el nulo, A5 sellado, fechas de publicación). `fechas_publicacion.py` cubre las reglas V2.
- `docs/research/metasimu_beta_timing_20261128/completo/` (M5 `--completo`): 685 estrategias, 7 orígenes. Top-10 timing 0,49 (t 1,59), exposición
  0,47; Top-10 fechada timing 0,51 (t 1,64); más K sube exposición, no timing; efecto mínimo detectable ≈ 0,77.
  Se calculó con una versión vectorizada del nulo (`_vectorized_v1_timing`), **no** con `metasimu_m5_beta_timing.py`: falta verificar paridad.
- `V2_RESULTADOS_UNIFICADOS.json`: protocolos × generadores (16 orígenes de 12 m y los 7 orígenes de 24 m), curva de K, netting, forense, cadencia.
  **Nadie lo leyó todavía; no hay informe.**
- Tests K28 de `tools/cartera_operativa_20261127.py` y 6 entradas en `config/simuladores_baseline.json`.

## Pendiente (en orden)
1. **Dos tests K28 fallan** (`tests/research/test_cartera_operativa_20261127.py`): `test_K28_calibracion_ftmo_reglas_y_nulo` (no vi el detalle del
   fallo) y `..._lucid_paridad_motor_canonico` (`ev_mes_ext` 289,3 > `ev_mes_cie` 274,9: mi aserción de que el mínimo intradía nunca mejora el EV
   puede estar mal planteada, porque `_sim_cuenta` usa el mismo `np.random.seed` y el DLL cambia las trayectorias). Revisar si son errores del test
   o del simulador. Hasta que pasen, la CI sigue en rojo y los números por cuenta no son evidencia.
2. **`tools/auditoria_y_metasimu_v2_unificado_20261128.py` se corta en la parte 3** (cripto spot): `load_spot_ofi_universe()` falla con
   `TypeError` en `df.index >= CORTE_SPOT` (algún parquet cacheado tiene índice no fechado, p. ej. el de pares vacíos). Arreglar, re-correr
   (la parte 1 y 2 tardan unos 15 min; conviene cachear), y falta la parte 4 (ASX200 `^AXVI` contra `^VIX` en DESC+REP).
   Además `NT.descomponer` avisa "Mean of empty slice" en la sensibilidad a `DESPL_MIN`: la rama `dmin != 60` usa un lambda frágil.
3. **Leer `V2_RESULTADOS_UNIFICADOS.json` contra el criterio de `DECISIONES_COMO_SEGUIR_20261128.md`** (timing de Top-10 y P5_v2 con t ≥ 1,645 / < 1)
   y escribir `docs/research/metasimu_v2_20261128/RESULTADO.md`, con IC y efecto mínimo detectable (K65).
4. Informe de auditoría a Claude (las objeciones sobre umbral binario, Top-10 ingenua contra el motor, nulo con `DESPL_MIN = 60`) **con números**;
   hoy son hipótesis mías, no resultados. Puntos a verificar con honestidad: el nulo de `DESPL_MIN` y la potencia.
5. Suplementos de OFI/CM4 (pata compradora sola y post-Margen 2019-08), veredicto `NO_REPETIR` para ETFs apalancados.
6. `FACTORES.jsonl` (V2 reemplaza a `F-META-SIMULADOR-EDGELAB`), regenerar `factores.py`, `contexto_vivo.py`, `docs_index.py` `--write/--check` y la
   suite de gobernanza; confirmar que `git diff docs/research/HOLDOUT_VENTANAS.jsonl` sigue vacío.

## Caveats
- El `P5` decorrelacionado de V1 dio menos timing (0,29) que la Top-10 cruda: es descriptivo, no pre-registrado.
- Los tests nuevos del K28 no se corrieron completos más de una vez; el detalle de FTMO no está revisado.
- Ningún número de V2 está interpretado.

Aporte al referente: deja a Claude el estado exacto de V2, qué está verificado, qué falla y en qué orden cerrarlo.
