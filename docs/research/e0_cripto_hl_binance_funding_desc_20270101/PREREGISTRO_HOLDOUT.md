# Pre-registro HOLDOUT: `e0_cripto_hl_binance_funding_desc_20270101` (`HL vs Binance` delta-neutral funding arb)

Estado: `PREREGISTRO_HOLDOUT` (**lectura ÚNICA congelada de `HOLDOUT` A5 + tramo reciente `>= 2026-09-30T22:00:00Z .. 2027-01-01`**, autorizada explícitamente por Nico el `2027-01-01`).
Fecha: `2027-01-01`
Encaje: cuenta=capital_propio; ops_mes=15.0; ops_rep=90; potencia_rep=0.80
Mecanismo: Arbitraje delta-neutral entre el *funding* horario de `Hyperliquid` (DEX on-chain) y el *funding* cada `8 h` de `Binance USDT-M` (CEX). Cuando el promedio causal de las últimas `24 h` (`3` bloques de `8 h`) cumple `|hl_8h - bn_8h| >= 3 bp/8h`, se entra largo en el *venue* de *funding* más bajo y corto en el más alto durante `H ∈ {72 h, 7 d}` (sin solape por moneda), cobrando el diferencial de *funding* más la pata real de precio (`mark_HL - mark_BN`).
Placebo: Retorno `0` con errores estándar clusterizados por día UTC (`t_day_m7`, `ex3_day_bps`) y comparación del retorno anualizado sobre capital total (`ROE` con colchón de margen **`3×`**) contra tasa libre de riesgo USD (`4,5 %`).
Presupuesto_friccion: 4 patas (abrir y cerrar en 2 *venues*): `MAKER_MAKER = 7 bp RT` (`Binance 2 bp + HL 1,5 bp × 2`) como costo primario, más estrés `TAKER_TAKER = 19 bp RT` y referencia `ZERO_MAKER = 2 bp RT`.
E0_previo: En [RESULTADO_REP.md](RESULTADO_REP.md) (paridad `DESC` exacta `diff = 0,000`), ambas celdas primarias confirmaron `REP` A5 **`5/5`**: `HL_BN_THR3_H72H` `M7 = +26,61 bp` (`t_day = +7,22`, `ROE 2×/3× = +16,2 % / +10,8 %`, `24/25 = +32,40 / +12,74 bp`) y `HL_BN_THR3_H7D` `M7 = +51,33 bp` (`t_day = +6,13`, `ROE 2×/3× = +13,4 % / +8,9 %`, `24/25 = +74,39 / +21,99 bp`). Réplica secundaria `HL vs Bybit` `5/5` (`t_day = +6,74 / +5,29`).

## 1. Dos endpoints primarios congelados (`K = 2`, `0` parámetros ajustados)
1. **`HL_BN_THR3_H72H`:** `|diff_24h_prev| >= 3,0 bp/8h`, `H = 72 h` (`9` bloques `8 h`), `HL vs Binance` con pata real `mark_HL - mark_BN`.
2. **`HL_BN_THR3_H7D`:** `|diff_24h_prev| >= 3,0 bp/8h`, `H = 7 d` (`21` bloques `8 h`), `HL vs Binance` con pata real `mark_HL - mark_BN`.

*(Secundario informativo: `HL vs Bybit` funding-only en los mismos `2` parámetros.)*

## 2. Bloques evaluados en la lectura única (reportados por separado)
1. **`HOLDOUT_A5` (`2024-01-01 .. 2026-09-30T22:00:00Z`):** meses `HOLDOUT` de `a5_meses(anio)` (`3` meses por año, entrada **y** salida estrictas dentro de `HOLDOUT` A5).
2. **`POST_20260930` (`2026-09-30T22:00:00Z .. 2027-01-01`):** tramo más reciente priorizado por Nico (descargado incrementalmente desde APIs públicas sin alterar el cache congelado `< 2026-10-01`; entrada **y** salida dentro de `POST_20260930`).
3. **`COMBINED_HO` (`HOLDOUT_A5 ∪ POST_20260930`):** resumen conjunto informativo.

## 3. Compuerta de paridad y criterios de confirmación `HOLDOUT`
- **Paso A (obligatorio antes de leer `HOLDOUT`):** en `DESC` A5 debe reproducir exacto `HL_BN_THR3_H72H` (`n_ops = 528`, `M7 = +18,60 bp`) y `HL_BN_THR3_H7D` (`n_ops = 326`, `M7 = +36,90 bp`).
- **Paso B (`CONFIRMA_HOLDOUT` si cumple los 5 en `HOLDOUT_A5` y `M7 > 0` en `POST_20260930` cuando `n >= 5`):**
  1. `net_m7_bps > 0`
  2. `t_day_m7 >= 1,65`
  3. `ex3_day_bps > 0`
  4. `ann_roe_3x_m7_pct > 4,5 %`
  5. Positivo en `2024`, `2025–2026-09` y `POST_20260930` (para cada tramo con `>= 5` ops).
- **Regla de cierre:** `HOLDOUT` se lee **una sola vez**. No re-optimizar umbral ni horizonte según este resultado.
