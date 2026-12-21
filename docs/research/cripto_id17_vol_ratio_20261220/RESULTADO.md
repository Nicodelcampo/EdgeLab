# Resultado — `cripto_id17_vol_ratio_20261220` (`CRIPTO_ID17_VOL_RATIO`, lectura única en `REP`)

Fecha: 2026-12-20
Estado: RESULTADO
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF3 (`DESC` + **1 única lectura confirmatoria en `REP` de A5**; `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
Frecuencia: 1 rebalanceo semanal (~4,3 rebalanceos/mes sobre perpetuos líquidos `>= $50M/día`; `1154` días en `DESC`, `360` días en `REP`).
Veredicto: **NO_CONFIRMA_REP** (`NO_REPETIR` — refutada fuera de muestra en `REP` y en aporte marginal contra `CRIPTO_COMBO`).

## Decisión `LibroLord` (1 prueba, sin grilla)

| Campo | Valor |
| --- | --- |
| Familia | `CRIPTO_ID17_VOL_RATIO` |
| Reserva `t` | `1` (`cripto_id17_vol_ratio_20261220`) |
| Nivel reservado | `0.010937333410740489` |
| `p_simes` (`p_mes` unilateral `REP`) | `0.592` |
| Rechazo | `false` |

## Lectura en dos preguntas:

Pregunta 1: en la lectura única confirmatoria de `REP` (`360` días, `65` meses calendario con actividad A5), `ID17` (`log(qvol_7d / qvol_30d) * sign(ret_7d)`, quintiles dollar-neutral, `qvol_30d >= $50M/día`, rebalanceo semanal `t+1`, `10 bps` RT + deriva + funding real) rindió **−9,84 % anual** (**−18,41 % acumulado**, `MDD −55,74 %`), con `Sh_d = −0,211` (`Sh_d` a `30 bps` = `−0,419`), `Sh_m = −0,077` (`IC90 [−0,68, 0,55]`, `t_mes = −0,18`, **`p_mes = 0,592`**). No confirma el `DESC` (`Sh_d = 1,563`, `p_mes = 0,001`).

Pregunta 2: tampoco supera el placebo de permutación transversal (`media placebo −0,06 pb/d`, **`p_placebo = 0,6933`**) y **destruye** el desempeño de `CRIPTO_COMBO` en `REP` (`299` días comunes): `corr_diaria = +0,048`, **`corr_cola_10 = −0,496`**, `Sh_combo = 1,755` → `Sh_70/30 = 1,165` (`ΔSh = −0,590`) y `Sh_50/50 = 0,573` (`ΔSh = −1,182`).

## Comparativa `DESC` vs `REP`

| Métrica | `DESC` (`1154` d, `70` m) | `REP` (`360` d, `65` m) |
| --- | --- | --- |
| Universo / liquidez | `219` pares / `>= $50M/d` | `219` pares / `>= $50M/d` |
| Turnover diario medio | `10,70 %` | `10,88 %` |
| Retorno anualizado | `+60,99 %` | `−9,84 %` |
| Retorno acumulado | `+441,68 %` | `−18,41 %` |
| `MDD` | `−26,95 %` | `−55,74 %` |
| `Sharpe` diario (`10 bps`) | `1,563` | `−0,211` |
| `Sharpe` diario (`30 bps` estrés) | `1,320` | `−0,419` |
| `Sharpe` mensual (`IC90`) | `1,381` (`[0,99, 1,77]`) | `−0,077` (`[−0,68, 0,55]`) |
| `t_mes` / `p_mes` | `3,34` / `0,001` | `−0,18` / `0,592` |
| Placebo perm. (`pb/d` / `p`) | `−0,08` / `0,0025` | `−0,06` / `0,6933` |
| Funding anualizado | `+1,10 %` | `−0,16 %` |

### Retorno anual (`sum`, `%`)

| Año | `DESC` (`%`) | `REP` (`%`) |
| --- | --- | --- |
| `2020` | `−2,40` | — |
| `2021` | `+59,04` | `−0,05` |
| `2022` | `+24,78` | `+1,00` |
| `2023` | `+30,80` | `−9,43` |
| `2024` | `+24,50` | `−0,30` |
| `2025` | `+30,73` | `+3,26` |
| `2026` | `+25,37` | `−4,18` |

## Contribución marginal vs `CRIPTO_COMBO` (`taker`)

| Bloque | Días comunes | `corr_diaria` | `corr_cola_10` | `Sh_combo` | `Sh_70/30` (`ΔSh`) | `Sh_50/50` (`ΔSh`) |
| --- | --- | --- | --- | --- | --- | --- |
| `DESC` | `942` | `+0,168` | `+0,088` | `1,465` | `1,888` (`+0,423`) | `1,893` (`+0,429`) |
| `REP` | `299` | `+0,048` | `−0,496` | `1,755` | `1,165` (`−0,590`) | `0,573` (`−1,182`) |

## Cierre

Refutación limpia fuera de muestra (caso de libro de sobreajuste/no-estacionariedad de una señal con `Sh_d = 1,563` en `DESC` que cae a `−0,211` en `REP`). No desplegar capital ni reintentar variantes de `qvol_7d/qvol_30d * sign(ret_7d)` en cripto. Registrado como `F-CRIPTO-ID17-VOL-RATIO-NO` (`NO_REPETIR`) en `docs/research/FACTORES.jsonl`.
