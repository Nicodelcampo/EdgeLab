# Pre-registro HOLDOUT: `e0_cripto_hl_binance_altcoins_desc_20270101` (`58` altcoins + módulo de picos `DECAY2`)

Estado: `PREREGISTRO_HOLDOUT` (**lectura ÚNICA congelada de `HOLDOUT` A5 + `POST_20260930` `2026-10-01..2027-01-01`**, autorizada explícitamente por Nico el `2027-01-01`).
Fecha: `2027-01-01`
Encaje: cuenta=capital_propio; ops_mes=12.0; ops_rep=30; potencia_rep=0.70
Mecanismo: Arbitraje delta-neutral entre el *funding* horario de `Hyperliquid` y el *funding* cada `8 h` de `Binance USDT-M` sobre las `58` altcoins líquidas no-mayores validadas en `DESC` y `REP`, con pata real de precio (`mark_HL - mark_BN`). Se congelan `K = 2` endpoints: (1) carry selectivo `7 d` (`ALL_THR3_7D`) y (2) módulo oportunista de picos con salida dinámica por convergencia (`S1_THR12_DECAY2_C7D`, cierre cuando `side * diff < 2 bp`, cap `7 d`).
Placebo: Retorno `0` con errores estándar clusterizados por día UTC (`t_day_m12`, `ex3_day_m12`), evaluación contra costo realista de altcoins `M12 = 12 bp RT` y estrés *taker* `T24 = 24 bp RT`.
Presupuesto_friccion: 4 patas: `M12 = 12 bp RT` como costo primario realista para altcoins (`M7 = 7 bp` referencia *maker*, `T24 = 24 bp` estrés *taker*).
E0_previo: En [RESULTADO_REP.md](RESULTADO_REP.md) (paridad `DESC` exacta `diff = 0,000`), ambas celdas confirmaron `REP` A5 **`2/2` (`4/4` criterios)**: `ALL_THR3_7D` `M12 = +33,19 bp` (`t = +2,826`, `ex3 = +17,19`, `T24 = +21,19`, `25/26 = +33,51/+32,89`) y `S1_THR12_DECAY2_C7D` `M12 = +49,75 bp` (`t = +2,055`, `ex3 = +8,08`, `px = +14,45`, `T24 = +37,75`, `25/26 = +14,05/+81,87`).

## 1. Dos endpoints primarios congelados (`K = 2`, `0` parámetros ajustados)
1. **`ALL_THR3_7D`:** `|diff_24h_prev| >= 3,0 bp/8h`, `H = 7 d` (`21` bloques `8 h` contiguos).
2. **`S1_THR12_DECAY2_C7D`:** `|diff_slot_prev| >= 12,0 bp/8h`, salida cuando `side * diff < 2,0 bp` (cap `7 d`).

## 2. Bloques evaluados por separado
1. **`HOLDOUT_A5`:** meses `HOLDOUT` de `2025` y `2026` (`< 2026-10-01`).
2. **`POST_20260930`:** tramo más reciente **`2026-10-01 .. 2027-01-01`** (con desglose mensual `2026-10`, `2026-11`, `2026-12`).
3. **`COMBINED_HO`:** unión informativa de ambos bloques.

## 3. Compuerta de paridad y criterios de confirmación `HOLDOUT`
- **Paso A (obligatorio antes de leer `HOLDOUT`):** en `DESC` A5 debe reproducir exacto `ALL_THR3_7D` (`387 / +19,88 bp`) y `S1_THR12_DECAY2_C7D` (`128 / +26,42 bp`).
- **Paso B (`CONFIRMA_HOLDOUT` por celda si cumple los 4 en `COMBINED_HO` y `POST_20260930 > 0` cuando `n >= 5`):**
  1. `m12_bps > 0`
  2. `t_day_m12 >= 1,65`
  3. `ex3_day_m12 > 0` (si `n_days > 5`)
  4. Positivo en `2025`, `2026 (<10)` y `POST_20260930` (para cada tramo con `>= 5` ops).
- **Regla de cierre:** `HOLDOUT` se lee **una sola vez**. No re-optimizar umbral ni salida según este resultado.
