# Pre-registro — `cripto_id17_vol_ratio_20261220` (`CRIPTO_ID17_VOL_RATIO`, `1` prueba)

Fecha: 2026-12-20
Estado: PRE-REGISTRO
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF3 (`DESC` y **1 única lectura confirmatoria en `REP` de A5**; `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0, §1, §2, §3, §5.
Antecedentes: «ID17 liquidez volumen relativo qvol 7d 30d cripto cross-sectional» — familias relacionadas: `CRIPTO_MN_4H1D_20261214` (`F-CRIPTO-MN-4H1D-DESC-NO`), `CRIPTO_COMBO` (`PROBABLE`), `OFI` (`PROBABLE`). Código: `edgelab/research/cripto_id17_vol_ratio.py`.
Cambio respecto a falla previa: las 3 reglas descartadas en `F-CRIPTO-MN-4H1D-DESC-NO` no usaban aceleración de liquidez relativa (`log(qvol_7d/qvol_30d)`) ni filtro mínimo de `$50M/día` con rebalanceo semanal causal `t+1`.
Potencia previa: auditoría `DESC` (`2020–2026`, `vol_50M`): `Sh_d = 1,45`, `p_mes = 0,0040`, `2020–21: 1,21 / 2022–23: 1,48 / 2024–26: 1,61`, `MDD = -29,12 %`, potencia en `REP` (`18` meses A5) = `54 %` (OK, `>= 50 %`).
Diagnóstico de mecanismo: no aplica — una sola regla congelada sin grilla ni ajuste de parámetros.
Encaje: cuenta=capital_propio; ops_mes=4.3; ops_rep=78; potencia_rep=0.54
Frecuencia: 1 rebalanceo semanal (~4,3 rebalanceos/mes sobre ~32 pares líquidos `>= $50M/día`), `~78` rebalanceos esperados en `18` meses `REP`.

## Justificación económica
En perpetuos cripto USDT, una expansión rápida del volumen en dólares (`qvol_7d / qvol_30d > 1`) acompañada de retorno direccional de 7 días refleja entrada persistente de flujo institucional/especulativo y atención de mercado, mientras que la caída de liquidez relativa en pares débiles señala abandono y deriva negativa. En cartera dollar-neutral de quintiles con rebalanceo semanal, este mecanismo es distinto del carry/momentum de 1D+4H de `CRIPTO_COMBO` (correlación diaria `DESC +0,157`, cola 10 % `+0,118`).

## Cómo podría refutarse
Si en la lectura única de `REP` (con reserva en `LibroLord`): (1) la media neta mensual `<= 0` o `Sh_d_stress_30bps <= 0`, (2) `p_mes > 0,10` bajo el nivel reservado de `LibroLord` (no rechaza el nulo), o (3) no supera el placebo de permutación transversal (`p_placebo > 0,10`).

## Regla congelada (1 única prueba en `REP`)
- Señal: `log(mean(qvol, 7d) / mean(qvol, 30d)) * sign(ret_7d)` al cierre `t`, ejecutada en `t+1`.
- Universo: perpetuos Binance USDT (`data/crypto_binance_pit_4h`, `< 2026-10-01`), excluyendo `TRADFI_EXCLUDE`, acciones tokenizadas y stablecoins; liquidez mínima `qvol_30d >= $50M/día`.
- Cartera: quintil largo (`+0.5`) vs quintil corto (`-0.5`), rebalanceo semanal (cada 7 días).
- Costos: `10 bps` RT + deriva diaria de pesos + funding real (`funding_1d_panel_pre20261001.parquet`); estrés `30 bps` RT.
Pregunta 1: rendimiento neto mensual en `REP` (`Sh_d`, `Sh_m`, `IC90`, `p_mes` unilateral, estrés `30 bps`, `MDD`) evaluado a 1 paso reservado en `LibroLord`.
Pregunta 2: placebo de permutación transversal de pesos (`B = 400`) y contribución marginal (`corr`, `corr_cola_10`, `ΔSharpe` 70/30 y 50/50) contra `CRIPTO_COMBO` en `REP`.
