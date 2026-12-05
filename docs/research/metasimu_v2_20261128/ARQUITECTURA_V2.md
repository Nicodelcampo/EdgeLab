# Arquitectura Modular `V2` — `META_SIMULADOR_EDGELAB_V2`

Estado: VIGENTE — desarrollo paralelo aislado en rama `audit/claude-20261127-sin-forward` (push modular continuo).

## Objetivo
Revalidar, auditar en profundidad y mejorar tanto el motor como los supuestos de `META_SIMULADOR_EDGELAB` (`V1`), corrigiendo 6 puntos críticos detectados en auto-auditoría (`Alpha` vs `Beta`, ejecución `open[i+1]` y slippage vol-dinámico, `Signed_R2`, deriva `sqrt(T)`, **`Signal_Netting`** por activo y expansión a **`56` series 20y + `16` orígenes anuales + Cripto PIT `226` perps**).

## Estado por Módulos

| Módulo | Entregables principales | Estado |
| :--- | :--- | :--- |
| **V2-M0 — Pre-registro K32/K51 + Arquitectura** | `LINAJES.jsonl`, `PREREGISTRO.md`, `TRIAL_REGISTRY_GLOBAL.jsonl` (`18` pruebas), este documento | Completado |
| **V2-M1 — Motor Realista `v2` + Universo `56` Series** | `edgelab/metasimu/{datos_v2,motor_v2,generador_v2}.py`, `tools/metasimu_v2_m1_universo.py`, `tests/research/test_metasimu_v2.py` | Pendiente |
| **V2-M2 — Revalidación `Alpha`, `Signal Netting`, `16` Orígenes y Bootstrap** | `tools/metasimu_v2_m2_revalidacion_y_netting.py`, `V2_M2_REVALIDACION_Y_NETTING.md`, `V2_M2_RESULTADOS.json`, `SERIES_OOS_V2_M2.csv.gz`, `v2_m2_alpha_y_netting.png` | Pendiente |
| **V2-M3 — Forense `R²`, Regeneración sin `sqrt(T)`, Régimen Macro y Cripto PIT** | `tools/metasimu_v2_m3_forense_curvas_regimen_cripto.py`, `V2_M3_FORENSE_CURVAS_Y_CRIPTO.md`, `V2_M3_RESULTADOS.json`, `SERIES_WF_V2_M3.csv.gz`, `v2_m3_forense_curvas_y_cripto.png` | Pendiente |
| **V2-M4 — Matriz `V1 → V2`, Motor Unificado, `FACTORES` y Cierre** | `edgelab/metasimu/motor_cartera_v2.py`, `tools/metasimu_v2_m4_sintesis_y_motor.py`, `RESULTADO.md`, `v2_m4_v1_vs_v2_sintesis.png`, `FACTORES`, `CONTEXTO_VIVO`, `INDEX`, `pytest` | Pendiente |

Aporte al referente: traza la hoja de ruta modular de auto-auditoría y mejora estructural de `META_SIMULADOR_EDGELAB_V2` en rama paralela aislada.
