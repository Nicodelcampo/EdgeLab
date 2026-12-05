# Arquitectura Modular — `META_SIMULADOR_EDGELAB` (Máquina del Tiempo EdgeLab)

Estado: VIGENTE — mapa vivo del proyecto modular con persistencia (`commit` + `git push` tras cada módulo).

## Objetivo
Convertir la incertidumbre temporal y muestral de EdgeLab en una variable medida y calibrada sobre `20` años de historia (`2006–2026-09`, con `HOLDOUT A5` y `TERMINAL >= 2026-10-01` estrictamente sellados en `NaN`), respondiendo con evidencia cuantitativa en qué medida el tamaño `N` (`N_strats × N_trades × N_assets × N_time`), la arquitectura del generador (`GEN_EDGELAB_PRIOR` vs `GEN_NEUTRO` vs `GEN_NULO`), los protocolos de validación (`P1..P5`) y la regeneración adaptativa determinan el rendimiento futuro `OOS`.

## Estado por Módulos

| Módulo | Entregables principales | Estado |
| :--- | :--- | :--- |
| **M0 — Empuje pendiente + Pre-registro** | Push de commits pendientes (`ff141dd4..76de4f76`), `LINAJES.jsonl`, `PREREGISTRO.md`, `TRIAL_REGISTRY_GLOBAL.jsonl` (`K32/K51`), este documento | Completado |
| **M1 — Universo 20y + Generador + Motor Causal** | `edgelab/metasimu/{datos,generador,motor}.py`, `tools/metasimu_m1_construir_universo.py`, `tests/research/test_metasimu.py` (`27` series, `1.370` estrategias, guarda A5 verificada) | Completado |
| **M2 — Máquina del Tiempo: 4 Ejes de `N` y Protocolos** | `edgelab/metasimu/maquina_tiempo.py`, `tools/metasimu_m2_n_y_protocolos.py`, `M2_LEYES_N_Y_PROTOCOLOS.md`, `M2_RESULTADOS.json`, `m2_leyes_n_y_protocolos.png` | Completado |
| **M3 — Predictores, Half-Life, Regeneración y Régimen** | `tools/metasimu_m3_predictores_y_decaimiento.py`, `M3_PREDICTORES_DECAIMIENTO_REGIMEN.md`, `M3_RESULTADOS.json`, `m3_predictores_decaimiento.png` | Completado |
| **M4 — Calibración Actual + `FACTORES` + Cierre** | `tools/metasimu_m4_benchmark_actual.py`, `RESULTADO.md`, `m4_benchmark_edgelab_actual.png`, `FACTORES.jsonl`, `CONTEXTO_VIVO`, `INDEX`, `pytest` global | Completado |
| **M5 — Timing contra exposición** (auditoría Claude) | `edgelab/metasimu/nulo_timing.py` (nulo de desplazamiento circular, también multi-activo), `tools/metasimu_m5_beta_timing.py`, `docs/research/metasimu_beta_timing_20261128/` | Completado en CME D1+H1; falta `--completo` |
| **M6 — M2/M3 con timing como medida principal** | Curvas de K, activos, ventana y cadencia con timing, error estándar por origen y regla pre-registrada para K* | Planeado |
| **M7 — Más series independientes** | Tasas, FX, materias primas y cripto en el mismo marco | Planeado |
| **M8 — Generador fechado y prior simétrico por defecto** | `edgelab/metasimu/fechas_publicacion.py` ya existe; falta usarlo en M2/M3 | Planeado |

Aporte al referente: fija la arquitectura modular ciegamente causal del simulador histórico de EdgeLab con guardado y push por etapas.

Decisiones y criterios para seguir: `docs/research/DECISIONES_COMO_SEGUIR_20261128.md`.
