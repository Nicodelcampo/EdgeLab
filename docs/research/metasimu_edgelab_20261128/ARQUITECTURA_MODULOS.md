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
| **M3 — Predictores, Half-Life, Regeneración y Régimen** | `tools/metasimu_m3_predictores_y_decaimiento.py`, `M3_PREDICTORES_DECAIMIENTO_REGIMEN.md`, `M3_RESULTADOS.json`, `m3_predictores_decaimiento.png` | En progreso |
| **M4 — Calibración Actual + `FACTORES` + Cierre** | `tools/metasimu_m4_benchmark_actual.py`, `RESULTADO.md`, `m4_benchmark_edgelab_actual.png`, `FACTORES.jsonl`, `CONTEXTO_VIVO`, `INDEX`, `pytest` global | Pendiente |

Aporte al referente: fija la arquitectura modular ciegamente causal del simulador histórico de EdgeLab con guardado y push por etapas.
