# Evaluación M1 Real Dukascopy (spread `ask - bid`, sólo `DESC + REP` de A5)

Estado: RESULTADO PARCIAL EF3 (`< 2026-10-01`, `HOLDOUT` y `TERMINAL` sellados). Tiempo: `20.5s`. Pendientes de descarga: `['FRAIDXEUR']`.

| Instrumento | Sesiones `DR` (`rango`) | Spread med (`pts` / `bps`) | Regla | `DESC R` (`n`) | `REP R` (`n`) | `DR n` (`m`) | Neto `R` | Adv 2x `R` | `Sharpe` (`IC90`) | `p_boot` |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|
| **JPNIDXJPY** | 1938 (`20160104..20260828`) | 7.11 (`2.56 bps`) | **IBS** | +0.081 (111) | -0.130 (32) | 143 (96) | **+0.034** | +0.014 | 0.17 (`[-0.36, +0.75]`) | 0.3136 |
| **JPNIDXJPY** | 1938 (`20160104..20260828`) | 7.11 (`2.56 bps`) | **TEMPORADA** | +0.127 (110) | +0.264 (39) | 149 (96) | **+0.163** | +0.142 | 0.46 (`[-0.03, +1.03]`) | 0.0919 |
| **AUSIDXAUD** | 1710 (`20160104..20250318`) | 1.54 (`2.20 bps`) | **IBS** | +0.056 (101) | +0.301 (28) | 129 (84) | **+0.109** | +0.087 | 0.44 (`[-0.16, +1.16]`) | 0.1142 |
| **AUSIDXAUD** | 1710 (`20160104..20250318`) | 1.54 (`2.20 bps`) | **TEMPORADA** | +0.074 (101) | +0.093 (34) | 135 (84) | **+0.079** | +0.057 | 0.22 (`[-0.36, +0.85]`) | 0.2791 |
| **HKGIDXHKD** | 1182 (`20160104..20220715`) | 11.00 (`3.97 bps`) | **IBS** | -0.139 (61) | -0.127 (16) | 77 (60) | **-0.136** | -0.161 | -0.58 (`[-1.20, +0.05]`) | 0.9062 |
| **HKGIDXHKD** | 1182 (`20160104..20220715`) | 11.00 (`3.97 bps`) | **TEMPORADA** | -0.045 (66) | +0.065 (21) | 87 (60) | **-0.018** | -0.046 | -0.04 (`[-0.67, +0.49]`) | 0.5337 |
| **GBRIDXGBP** | 53 (`20160104..20160420`) | 1.00 (`1.62 bps`) | **IBS** | +nan (1) | +nan (1) | 2 (3) | **+nan** | +nan | 0.00 (`[+0.00, +0.00]`) | 1.0000 |
| **GBRIDXGBP** | 53 (`20160104..20160420`) | 1.00 (`1.62 bps`) | **TEMPORADA** | +nan (1) | +nan (1) | 2 (3) | **+nan** | +nan | 0.00 (`[+0.00, +0.00]`) | 1.0000 |

Frecuencia: 724 operaciones acumuladas en `4` índices Dukascopy M1 disponibles (7.5 ops/mes).
Lectura en dos preguntas: ver tabla de arriba para `IBS` (cierre local `ask - bid` real) y `TEMPORADA_RESULTADOS`; re-correr `python tools/dukascopy_m1_indices_eval.py` al completar `AUS`/`HKG`/`FRA`/`GBR`.
