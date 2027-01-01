# Pre-registro REP: `e0_cripto_hl_binance_altcoins_desc_20270101` (`58` altcoins + módulo de picos `DECAY2`)

Estado: `PREREGISTRO_REP` (**lectura ÚNICA congelada de `REP` A5 `2025–2026-09`**, autorizada explícitamente por Nico el `2027-01-01`; **CERO `HOLDOUT`, CERO `HOLDOUT_SELLADO`, CERO `POST_20260930`**).
Fecha: `2027-01-01`
Encaje: cuenta=capital_propio; ops_mes=12.0; ops_rep=30; potencia_rep=0.70
Mecanismo: Arbitraje delta-neutral entre el *funding* horario de `Hyperliquid` y el *funding* cada `8 h` de `Binance USDT-M` sobre las `58` altcoins líquidas no-mayores validadas en `E0` `DESC` A5, con pata real de precio (`mark_HL - mark_BN`). Se congelan `K = 2` mecanismos complementarios: (1) carry selectivo `7 d` (`ALL_THR3_7D`) y (2) módulo oportunista de picos con salida dinámica por convergencia (`S1_THR12_DECAY2_C7D`, cierre cuando `side * diff < 2 bp`, cap `7 d`).
Placebo: Retorno `0` con errores estándar clusterizados por día UTC (`t_day_m12`, `ex3_day_m12`) y evaluación contra costo realista de altcoins `M12 = 12 bp RT`.
Presupuesto_friccion: 4 patas (abrir y cerrar en 2 *venues*): `M12 = 12 bp RT` como costo primario realista para altcoins (`M7 = 7 bp` referencia *maker* mayores, `T24 = 24 bp` estrés *taker*).
E0_previo: En [EXPLORACION.md](EXPLORACION.md) (`58` altcoins, `11` meses `DESC` A5 `2025–2026-09`, `45 622` bloques `8 h`): `ALL_THR3_7D` rindió **`M12 = +19,88 bp` (`t = +3,24`, `ex3 = +16,85`, `T24 = +7,88`, `25/26 = +11,74/+33,32`)**; `S1_THR12_DECAY2_C7D` rindió **`M12 = +26,42 bp` (`t = +2,54`, `ex3 = +13,10`, `px = +8,83`, `T24 = +14,42`, `25/26 = +3,97/+63,83`)**.

## 1. Dos endpoints primarios congelados (`K = 2`, `0` parámetros ajustados)
1. **`ALL_THR3_7D`:** `|diff_24h_prev| >= 3,0 bp/8h`, `H = 7 d` (`21` bloques `8 h` contiguos dentro del mismo mes `REP`).
2. **`S1_THR12_DECAY2_C7D`:** `|diff_slot_prev| >= 12,0 bp/8h`, salida cuando `side * diff < 2,0 bp` (cap `7 d` = `21` bloques `8 h` dentro del mismo mes `REP`).

## 2. Compuerta de paridad y criterios de confirmación `REP`
- **Paso A (obligatorio antes de leer `REP`):** en `DESC` A5 (`scratch/hl_binance_alt_cache/`) debe reproducir exacto `ALL_THR3_7D` (`n_ops = 387`, `M12 = +19,88 bp`) y `S1_THR12_DECAY2_C7D` (`n_ops = 128`, `M12 = +26,42 bp`). Si falla, abortar sin leer `REP`.
- **Paso B (`CONFIRMA_REP` por celda si cumple los 4):**
  1. `net_m12_bps > 0`
  2. `t_day_m12 >= 1,65`
  3. `ex3_day_m12 > 0` (si `n_days > 5`)
  4. Positivo en `2025` y `2026` (para cada año con `>= 5` ops).
- **Decisión posterior:** si confirma, pedir nuevo OK explícito de Nico antes de descargar/abrir `HOLDOUT` A5 o `POST_20260930`; si no confirma, cerrar sin gastar `HOLDOUT`.
