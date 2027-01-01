# E0 `DESC` A5 — Cripto multi-*venue* (`Hyperliquid` vs `Binance`): arbitraje de *funding* y señal *cross-sectional* (`DEX vs CEX`)

Estado: EXPLORACION (**sólo `DESC` A5 `2024-01-01 .. 2026-09-30T22:00:00Z`**; cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`).
Fecha: `2027-01-01`
Encaje: cuenta=cripto_prop_y_propio; ops_mes=20.0; ops_rep=120; potencia_rep=0.75
Mecanismo: Los perpetuos de `Hyperliquid` (DEX on-chain, *funding* horario, flujo retail/on-chain) y `Binance USDT-M` (CEX, *funding* cada `8 h`, flujo institucional) pueden divergir temporalmente en *funding rate* y *premium/basis*. Se miden dos mecanismos físicos distintos:
1. **Arbitraje delta-neutral de *funding* (`2A-1`):** largo en el *venue* con *funding* más bajo y corto en el más alto cuando el promedio causal de las últimas `24 h` (`3` bloques de `8 h`) cumple `|hl_8h - bin_8h| >= thr` (`thr ∈ {2, 3, 5} bp/8h`), manteniendo `H ∈ {24h, 72h, 7d}` (sin solape por moneda). Se mide además el **riesgo de base (`basis risk`)** con el `premium` de `Hyperliquid`.
2. **Señal direccional *cross-sectional* `DEX vs CEX` (`2A-2`):** cada `24 h` (`00:00 UTC`), ordenar las `25` monedas líquidas comunes por `diff_24h = mean(hl_8h - bin_8h)` (crowding DEX vs CEX) y por `hl_premium_24h`; cartera long-short `top 5` vs `bottom 5` evaluada sobre el retorno `24 h` de `markPrice` en Binance (`contrarian` y `momentum`).
Placebo: Retorno `0` y control clusterizado por día UTC (`t_day`, `ex3_days`) + estabilidad temporal (`2024` vs `2025–2026-09`).
Presupuesto_friccion: En `2A-1` (4 patas: abrir y cerrar en 2 *venues*), tres regímenes explícitos: `TAKER_TAKER = 19 bp RT` (`Binance 5 bp + HL 4,5 bp × 2`), `MAKER_MAKER = 7 bp RT` (`Binance 2 bp + HL 1,5 bp × 2`), y `ZERO_MAKER = 2 bp RT` (referencia rebates / Lighter). En `2A-2` (2 patas por moneda rebalanceada), `0 bp`, `7 bp` y `19 bp`.
E0_previo: En `FACTORES.jsonl`, `F-CRIPTO-FUNDING-CARRY-PIT` y `F-CRIPTO-COBRO-FUNDING-ES-DIVIDENDO` cerraron como `NO_REPETIR` el *funding* **single-venue** de Binance; **cambio de sensor/venue:** aquí no se predice precio con *funding* de un solo exchange, sino el **diferencial multi-*venue* real `Hyperliquid` (DEX horario) vs `Binance` (CEX 8h)** usando `fundingHistory` + `premium` históricos de Hyperliquid (0 antecedentes en EdgeLab).

## Criterio de paso a `PREREGISTRO_REP`
1. `net > 0` en `MAKER_MAKER` (`7 bp` RT) y idealmente en `TAKER_TAKER` (`19 bp` RT);
2. `t_day >= 1,65` (clusterizado por día UTC);
3. Positivo tanto en `2024` como en `2025–2026-09` y `ex3_days > 0`;
4. En `2A-1`, que la variación adversa mediana/p90 de `basis` (`premium`) no borre el *funding* cobrado.
