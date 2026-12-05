# META_SIMULADOR_CONFIANZA_V3: Calibración Histórica de Canastas por Nivel de Confianza (`C1..C4`)

Estado: RESULTADO — EF2 sobre `2010-01-04..2026-09-30 (DESC+REP A5; HOLDOUT/TERMINAL sellados)`.

## 1. Competencia de Canastas por Nivel de Confianza (16 orígenes anuales 2010–2025, `10% vol` causal)
| Política / Banda | `N sel` | `N_eff` | `Sh IS` | `Sh OOS (1x)` | **`Sh Timing`** | `Sh Alpha` | `Sh 2x` | `P(OOS>0)` | `p10 Sh` | `MDD@10%` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Solo_C1` | 1.5 | 1.25 | +0.985 | +0.929 | **+0.792** | +0.516 | +0.846 | 0.733 | -0.432 | -20.39% |
| `Solo_C2` | 28.1 | 10.81 | +3.284 | +0.456 | **+0.386** | -0.020 | +0.087 | 0.562 | -1.265 | -23.83% |
| `C1_C2_Igual` | 26.2 | 10.10 | +3.262 | +0.533 | **+0.379** | -0.049 | +0.175 | 0.625 | -1.438 | -25.11% |
| `C1_C2_Escalonada` | 26.2 | 10.17 | +3.208 | +0.591 | **+0.438** | -0.007 | +0.247 | 0.625 | -1.237 | -23.38% |
| `C1_C2_C3_Escalonada` | 39.1 | 13.21 | +3.413 | +0.486 | **+0.392** | -0.106 | +0.082 | 0.625 | -1.312 | -25.80% |
| `Control_C4` | 20.0 | 4.39 | +1.581 | +0.047 | **+0.629** | -0.386 | -0.864 | 0.500 | -1.071 | -33.83% |
| `NULO_SIM_P2` | 20.0 | 11.58 | +3.166 | -0.414 | **+0.000** | -0.440 | -0.713 | 0.312 | -1.959 | -80.20% |

## 2. Escalado por `N_eff` sobre Canasta Escalonada (`C1 + 0,6·C2 + 0,25·C3`)
| `N_eff` objetivo | `N sel` | `N_eff` real | `Sh OOS (1x)` | **`Sh Timing`** | `Sh 2x` | `P(OOS>0)` | `p10 Sh` | `MDD@10%` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `3` | 4.7 | 3.20 | +1.135 | **+1.021** | +1.024 | 0.812 | -0.248 | -20.41% |
| `6` | 9.1 | 5.61 | +0.965 | **+0.869** | +0.801 | 0.688 | -0.710 | -26.80% |
| `10` | 15.2 | 7.78 | +0.856 | **+0.739** | +0.606 | 0.750 | -0.732 | -26.01% |
| `15` | 22.8 | 9.18 | +0.631 | **+0.514** | +0.309 | 0.625 | -0.624 | -24.37% |
| `20` | 36.8 | 12.71 | +0.487 | **+0.357** | +0.094 | 0.625 | -1.282 | -26.81% |

## 3. Regla Operativa Derivada (Presente ↔ Pasado)
- **Política óptima:** `Solo_C1` con **`N_eff` objetivo = `3`** (rango `[3, 8]`), regeneración cada `12` meses.
- **Pesos por banda:** `{'C1': 1.0, 'C2': 0.6, 'C3': 0.25, 'C4': 0.0}`.

Diagnóstico de grilla: no aplica — evaluación walk-forward sobre 7 políticas anidadas y 5 niveles de `N_eff` pre-registrados, sin optimización sobre el OOS.
Episodios: evaluado sobre 16 orígenes anuales no solapados (`2010..2025`, OOS de 12 meses cada uno) estrictamente en `DESC+REP` A5.
