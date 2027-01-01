# Pre-registro REP: `e0_cripto_hl_binance_funding_desc_20270101` (`HL vs Binance` delta-neutral funding arb)

Estado: `PREREGISTRO_REP` (**lectura ÚNICA congelada de `REP` A5**, `2024-01-01 .. 2026-09-30T22:00:00Z`; autorizada explícitamente por Nico el `2027-01-01`; **CERO `HOLDOUT`, CERO `HOLDOUT_SELLADO`**).
Fecha: `2027-01-01`
Encaje: cuenta=capital_propio; ops_mes=15.0; ops_rep=90; potencia_rep=0.80
Mecanismo: Arbitraje delta-neutral entre el *funding* horario de `Hyperliquid` (DEX on-chain) y el *funding* cada `8 h` de `Binance USDT-M` (CEX). Cuando el promedio causal de las últimas `24 h` (`3` bloques de `8 h`) cumple `|hl_8h - bn_8h| >= 3 bp/8h`, se entra largo en el *venue* de *funding* más bajo y corto en el más alto durante `H ∈ {72 h, 7 d}` (sin solape por moneda), cobrando el diferencial de *funding* más la pata real de precio (`mark_HL - mark_BN`).
Placebo: Retorno `0` con errores estándar clusterizados por día UTC (`t_day_m7`, `ex3_day_bps`) y comparación del retorno anualizado sobre capital total (`ROE` con colchón de margen **`3×`**) contra tasa libre de riesgo USD (`4,5 %`).
Presupuesto_friccion: 4 patas (abrir y cerrar en 2 *venues*): `MAKER_MAKER = 7 bp RT` (`Binance 2 bp + HL 1,5 bp × 2`) como costo primario, más estrés `TAKER_TAKER = 19 bp RT` y referencia `ZERO_MAKER = 2 bp RT`.
E0_previo: Exploración completa `DESC` A5 estricto en [EXPLORACION.md](EXPLORACION.md) (`23` perps, entrada **y** salida dentro de `DESC`): `thr >= 3 bp / H = 72 h` rindió **`M7 = +18,60 bp` (`t_day = +10,75`, `ROE 2×/3× = +11,3 % / +7,5 %`)** y `thr >= 3 bp / H = 7 d` rindió **`M7 = +36,90 bp` (`t_day = +9,82`, `T19 = +24,90 bp`, `ROE 2×/3× = +9,6 % / +6,4 %`)**. Réplica independiente en `HL vs Bybit` (`t_day = +10,3..+11,3`).

## 1. Dos endpoints primarios congelados (`K = 2`, `0` parámetros ajustados)
1. **`HL_BN_THR3_H72H`:** `|diff_24h_prev| >= 3,0 bp/8h`, `H = 72 h` (`9` bloques `8 h`), `HL vs Binance` con pata real `mark_HL - mark_BN`.
2. **`HL_BN_THR3_H7D`:** `|diff_24h_prev| >= 3,0 bp/8h`, `H = 7 d` (`21` bloques `8 h`), `HL vs Binance` con pata real `mark_HL - mark_BN`.

*(Secundario informativo: `HL vs Bybit` funding-only en los mismos `2` parámetros. Entrada **y** salida estrictamente en meses `REP` A5, `< 2026-10-01`.)*

## 2. Compuerta de paridad y criterios de confirmación `REP`
- **Paso A (obligatorio antes de leer `REP`):** en `DESC` A5 debe reproducir exacto `HL_BN_THR3_H72H` (`n_ops = 528`, `M7 = +18,60 bp`) y `HL_BN_THR3_H7D` (`n_ops = 326`, `M7 = +36,90 bp`). Si falla, abortar sin leer `REP`.
- **Paso B (`CONFIRMA_REP` si cumple los 5):**
  1. `net_m7_bps > 0`
  2. `t_day_m7 >= 1,65`
  3. `ex3_day_bps > 0`
  4. `ann_roe_3x_m7_pct > 4,5 %`
  5. Positivo tanto en `2024` como en `2025–2026-09` (si ambos tramos tienen `>= 5` ops).
- **Decisión posterior:** si confirma, evaluar `HOLDOUT` A5 sólo con nuevo OK de Nico; si no confirma, no gastar `HOLDOUT`.
