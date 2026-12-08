# Pre-registro Apertura Única `HOLDOUT A5` — `SEGUNDO_INTENTO_NQ`

Fecha de congelado: `2026-12-08` (autorización explícita de Nico: «las dos cosas», manteniendo **`TERMINAL >= 2026-10-01` 100% SELLADO**).
`cid`: `SEGUNDO_INTENTO_NQ::holdout_a5_20261208`
Módulo: `edgelab.research.segundo_intento` (`NQ -> NQ`, M1 NT8 `2018-01 .. 2026-09`, `K40 m1_sintetico=True`).

## Reglas congeladas ANTES de leer `HOLDOUT A5`
1. **Regla primaria (`N2_r1_ah0_d0_CONF_Z1`):** celda `[2, 1, 0, 0, 0]` sobre cortes `GG.cortes_e0` calculados exclusivamente en `DESC` (`EJECUCIONES[0] = ('CONF', 'Z1')`).
   - Compuerta operable: `fric_base / risk_pts <= 0,08 R` (`fric_base = 1,5455`, `fric_adv = 2,0455`).
   - Evidencia previa de promoción (`DESC 22-26 -> REP`): `DESC n=26, +0,097 R (lat +0,160 / +0,154)` → `REP n=16, +0,212 R, adv +0,197 R, p_ses=0,0000, q_BH=0,000, p_Simes=0,0001, p_null=0,005`.
   - Ventana primaria de decisión en `HOLDOUT A5`: `2022-01 .. 2026-09` (reportando también el conjunto completo `2018-01 .. 2026-09`).
2. **Par decorrelacionado secundario (`N0_r2_ah2_d0_CONF_2R`):** celda `[0, 2, 2, 0, 3]` (`EJECUCIONES[3] = ('CONF', '2R')`).
   - Se congela para comprobar si conserva `corr <= 0,45` frente a la regla primaria y eleva `Ret/MDD` en `HOLDOUT A5`.

## Criterios estrictos de veredicto en `HOLDOUT A5`
- **APROBADA_HOLDOUT_A5:** en `HOLDOUT A5` (`2022-01..2026-09` o `2018-01..2026-09` si alcanza `n >= 15`), `neto_R > 0`, `adv_R > 0`, `PF_R > 1,0`, `sesgo_puntos_ok == True` y `p_ses <= 0,05` (reportando también `p_null` por volteo de sesión y desempeño con sizing `1R = $200` y E-process).
- **RECHAZADA_EN_HOLDOUT_A5:** si falla alguno de los criterios netos/adversos/`p_ses`.
- En cualquier escenario, los datos `TERMINAL >= 2026-10-01` quedan completamente sellados.
