# Instrucciones para Minería de Bloques del Mini-Builder Kaggle

Este archivo guía a la sesión encargada de poblar `config/mini_builder/catalogo_bloques.json` a partir del historial de EdgeLab y la literatura del repositorio.

## 1. Fuentes permitidas
1. **Historial cuantitativo de EdgeLab (solo `DESC`):**
   - `E:\EdgeLab-audit\docs\TRIAL_REGISTRY_GLOBAL.jsonl`
   - `E:\EdgeLab-audit\docs\research\TABLERO_SISTEMA_EDGELAB.md`
   - `E:\EdgeLab-fabrica\docs\research\fabrica_sqx_20261130\SELECCION_V3.json` y `VIABILIDAD.csv`
   - Reportes `C1–C4` en `E:\EdgeLab-audit\docs\research\`
2. **Literatura académica:**
   - `E:\EdgeLab-audit\docs\referencias\` (~400 papers)

## 2. Prohibiciones duras (NO negociables)
- **Jamás** leer ni usar datos de `REP` o `HOLDOUT` (`>= 2025-08-01` / `>= 2026-10-01`).
- **Jamás** leer `gen_indices1` ni `t-gen-i-*`.
- **Jamás** mezclar direcciones opuestas (`cont` y `rev`, `fade` y `go`) en el mismo bloque: todo bloque debe tener `"monodireccional": true`.
- Descartar cualquier idea de paper que requiera orderbook L2, noticias no disponibles o datos fundamentales fuera de `ohlcv`, `calendario`, `cross_asset` o `m1`.

## 3. Objetivo de destilación
Poblar `config/mini_builder/catalogo_bloques.json` cumpliendo `config/mini_builder/schema_bloques.json`:
- **8–10 `contextos`** (régimen de volatilidad, compresión ATR, cross-asset `ZB`/`GC`, calendario/estacionalidad, Markov/HMM liviano).
- **8–10 `gatillos`** monodireccionales con fundamento económico claro (ruptura de rango/canal, reversión post-extremo, momentum multi-horizonte, *lead-lag* / fuerza relativa).
- **4–5 `salidas`** (`horizonte_fijo` / `eod` para `gpu_matricial`, y `trailing` / `sl_tp` en ATR para `cpu_numba`).
- **`lista_negra`**: documentar bloques empíricamente muertos en EdgeLab (p. ej. micro-reversiones con `|mov|/fric < 3`, filtros con `< 2 ops/mes`, reglas bidireccionales mezcladas) para no gastar cómputo.
- Deduplicar familias redundantes (si 4 osciladores miden lo mismo con `rho > 0.85`, dejar el más simple).

## 4. Verificación obligatoria al terminar
```powershell
E:\EdgeLab\.venv\Scripts\python.exe E:\EdgeLab-audit\tools\kaggle_mini_builder\orquestar_builder.py validar
E:\EdgeLab\.venv\Scripts\python.exe E:\EdgeLab-audit\tools\kaggle_mini_builder\orquestar_builder.py planear
```
Cambiar `"estado": "PENDIENTE_MINERIA"` a `"LISTO"` únicamente cuando `validar` devuelva código `0`.
