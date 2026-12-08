# Resultado Apertura Única `HOLDOUT A5` — `SEGUNDO_INTENTO_NQ`

Fecha: `2026-12-08` | `cid`: `SEGUNDO_INTENTO_NQ::holdout_a5_20261208` | Tiempo: `188.9s` | **Veredicto Final: RECHAZADA_EN_HOLDOUT_A5**
Gobernanza: cortes calculados SOLO en `DESC`; `HOLDOUT_VENTANAS.jsonl` registrado antes de leer `HOLDOUT A5`; **`TERMINAL >= 2026-10-01` 100% SELLADO**.

## Resultados congelados por partición (`DESC` -> `REP` -> `HOLDOUT A5`)

### `N2_r1_ah0_d0_CONF_Z1` (PRIMARIA, celda=`[2, 1, 0, 0, 0]`)
| Partición | `n` (`ses`) | Bruto `R` | Neto `R` | Adv `R` | `p_ses` | `p_null (B=500)` | `PF_R / PF_pts` | `%yr+` | `sesgo_pts_ok` |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| `DESC_18_26` | 40 (38) | +0.099 | **+0.054** | +0.040 | **0.1670** | 0.172 | 1.68 / 2.91 | 89% | True |
| `DESC_22_26` | 26 (24) | +0.138 | **+0.097** | +0.084 | **0.0425** | 0.042 | 3.39 / 6.05 | 100% | True |
| `REP_18_26` | 20 (17) | +0.225 | **+0.180** | +0.165 | **0.0000** | 0.000 | 10.96 / 20.75 | 86% | True |
| `REP_22_26` | 16 (13) | +0.255 | **+0.212** | +0.197 | **0.0000** | 0.000 | 10.44 / 20.08 | 75% | True |
| `HOLDOUT_A5_18_26` | 40 (37) | -0.063 | **-0.107** | -0.121 | **0.9329** | 0.938 | 0.43 / 0.56 | 38% | False |
| `HOLDOUT_A5_22_26` | 24 (23) | -0.141 | **-0.180** | -0.192 | **0.9557** | 0.950 | 0.32 / 0.44 | 20% | False |

- Sizing en `HOLDOUT A5 (18-26)` (`MNQ $2/pt`): `1 MNQ fijo` = **$-235** (`MDD $321`, `Ret/MDD=-0.73`) vs `inv_stop_floor (1R=$200)` = **$-783** (`MDD $917`, `Ret/MDD=-0.85`).
- E-Process (`DESC+REP+HO`): base `Ret/MDD=0.64` (`MDD=2.35R`) -> gestionado **`0.64`** (`MDD=2.35R`), estado `ACTIVO`.

### `N0_r2_ah2_d0_CONF_2R` (PAR_DECORR, celda=`[0, 2, 2, 0, 3]`)
| Partición | `n` (`ses`) | Bruto `R` | Neto `R` | Adv `R` | `p_ses` | `p_null (B=500)` | `PF_R / PF_pts` | `%yr+` | `sesgo_pts_ok` |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| `DESC_18_26` | 207 (169) | +0.205 | **+0.163** | +0.150 | **0.0420** | 0.052 | 1.32 / 1.55 | 67% | True |
| `DESC_22_26` | 126 (110) | +0.154 | **+0.115** | +0.103 | **0.1544** | 0.188 | 1.22 / 1.42 | 80% | True |
| `REP_18_26` | 72 (60) | -0.088 | **-0.134** | -0.149 | **0.8095** | 0.786 | 0.79 / 0.62 | 56% | False |
| `REP_22_26` | 45 (38) | -0.192 | **-0.233** | -0.246 | **0.8900** | 0.878 | 0.66 / 0.51 | 40% | False |
| `HOLDOUT_A5_18_26` | 105 (85) | +0.250 | **+0.206** | +0.192 | **0.0389** | 0.028 | 1.44 / 1.45 | 89% | True |
| `HOLDOUT_A5_22_26` | 66 (57) | +0.321 | **+0.280** | +0.267 | **0.0391** | 0.038 | 1.62 / 1.54 | 100% | True |

- Sizing en `HOLDOUT A5 (18-26)` (`MNQ $2/pt`): `1 MNQ fijo` = **$+1,858** (`MDD $939`, `Ret/MDD=1.98`) vs `inv_stop_floor (1R=$200)` = **$+4,392** (`MDD $933`, `Ret/MDD=4.71`).
- E-Process (`DESC+REP+HO`): base `Ret/MDD=3.16` (`MDD=14.51R`) -> gestionado **`3.89`** (`MDD=11.03R`), estado `ACTIVO`.

## Verificación del Par Decorrelacionado en `HOLDOUT A5` (`N2_r1_ah0_d0_CONF_Z1 + N0_r2_ah2_d0_CONF_2R`)

- Sesiones activas en `HOLDOUT A5`: `103` | `corr_HOLDOUT` = **`+0.073`**
- Suma `R` primaria = `-4.27 R` | Suma `R` secundaria = `+21.65 R` | Combo 50/50 = **`+8.69 R`** (`MDD=2.82 R`, **`Ret/MDD=3.08`**).
