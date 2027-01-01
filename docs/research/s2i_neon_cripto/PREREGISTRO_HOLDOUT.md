# Pre-registro HOLDOUT: `s2i_neon_cripto` (`B_BYB_COMBO_FCARRY_42_K4H10_8H` + `B_BYB_COMBO_TRIPLE_42_K4H10_8H`)

Estado: `PREREGISTRO_HOLDOUT` (**lectura ÚNICA congelada de `HOLDOUT` A5**, `< 2026-09-30T22:00:00Z`; autorizada explícitamente por Nico el `2026-12-31`; **CERO `HOLDOUT_SELLADO`** `>= 2026-10-01`).
Fecha: `2026-12-31`
Encaje: cuenta=intradia_prop; ops_mes=120.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20
Mecanismo: Flujo transversal y carry en perpetuos cripto líquidos (Bybit PIT): combinación congelada `CM4 + XSMOM + OFI` (`TRIPLE`) y `+ 0,25*z(-F_lag)` (`FCARRY`) con histéresis de ranking `K=4 / Hold=10` cada `8H` (`+0,5 / -0,5` neutral).
Placebo: `100` desplazamientos circulares de tiempo (`[180, T-180]` barras 4H) sobre la matriz de scores elegibles, evaluando `Sh_10` exclusivamente en días `HOLDOUT` A5.
Presupuesto_friccion: `10 bps` RT (`0,0005 * dw`) y `20 bps` RT (`0,0010 * dw`), más penalidad `-30 %` sobre `|w|` ante cualquier barra sin dato (`delist_hits`).
E0_previo: `DESC` (`Sh_10 = 1,557 / 1,367`, `docs/research/s2i_neon_cripto/INFORME_S2I.md`) y `REP` (`Sh_10 = 0,822 / 0,740`, `3/4` criterios, `APTA = True` en HyroTrader, `docs/research/s2i_neon_cripto/RESULTADO_REP.md`). Aquí se lee por única vez `HOLDOUT` A5 (`~450` días `2022–2026-09`, `0` parámetros ajustados).

## 1. Candidatos congelados (`0` cambios vs `DESC` y `REP`)
- **Primario:** `B_BYB_COMBO_FCARRY_42_K4H10_8H`
- **Secundario:** `B_BYB_COMBO_TRIPLE_42_K4H10_8H`

## 2. Criterios congelados de confirmación `HOLDOUT` A5 (`2022–2026-09`)
1. `Sh_10 > 0,60` y `Sh_20 > 0,40` (con penalidad delist `-30 %`).
2. `p_plac <= 0,05` contra `100` desplazamientos circulares de tiempo en `HOLDOUT`.
3. Al menos `3/5` años (`2022–2026`) positivos a `10 bps`.
4. `APTA = True` en `edgelab.propfirm.cuenta` (HyroTrader `10` y `20 bps`, `f = 0,50`, `6.000` caminos).
