# Resultado: `ibs_global_sectores_20261214` (`IBS_GLOBAL_SECTORES_20261214`)

- **Alcance:** Regla congelada `IBS <= 0,20 -> salida IBS > 0,50` en `6` índices M1 Dukascopy (spread real `1x/2x`), `11` ETFs sectoriales/globales (K66 `DTB3` + `2/5 bps`) y spread neutral sectorial. `HOLDOUT` y `TERMINAL` sellados.
- **Frecuencia:** Frecuencia: 32.18 ops/mes, +3.295 R/mes (+0.102 R/op), t mensual 3.44, 70 % de meses positivos, 147 meses (líder `IBS_U20_SECTORES_11ETF` en `DESC`).
- **Lectura en dos preguntas:**
  1. ¿Gana neto en `DESC` tras BH (`q = 0,10`) sobre 3 pruebas? Mejor: `IBS_U20_SECTORES_11ETF` con Sharpe `+0.984`, `R neto = +0.1024`, `R adv = +0.0818`, `q_BH = 0.0018`.
  2. ¿Supera placebo (`B = 400`) y diversifica al Núcleo? `p_plac = 0.0025`, corr vs `IBS_ES_YM` = `0.6709`, corr vs `CRIPTO_COMBO` = `-0.2447`.
- **Episodios:** ver desglose inferior.

## Resultados en `DESC` (A5)

| Estrategia | Ops (ops/m, Meses) | Activos+ | R neto / adv | Sharpe [IC90] | Sharpe adv | p_boot | q_BH | p_plac | Corr IBS / CRIPTO | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `IBS_U20_INTL6_M1` | 1230 (16.62/m, 74m) | 4/6 | -0.0194 / -0.0359 | -0.169 [-0.71, +0.52] | -0.312 | 0.6778 | 0.9254 | 0.4564 | 0.17 / -0.0134 | **DESCARTADA_EN_DESC** |
| `IBS_U20_SECTORES_11ETF` | 4730 (32.18/m, 147m) | 11/11 | +0.1024 / +0.0818 | +0.984 [+0.49, +1.50] | +0.787 | 0.0006 | 0.0018 | 0.0025 | 0.6709 / -0.2447 | **NOMINADA_Y_REPLICADA** |
| `XS_SECTOR_IBS_MN_9ETF` | 470 (3.2/m, 147m) | 3/9 | -0.0182 / -0.0406 | -0.400 [-0.95, +0.14] | -0.875 | 0.9254 | 0.9254 | 0.6135 | -0.0876 / -0.0245 | **DESCARTADA_EN_DESC** |

## Lectura única congelada en `REP` (A5)

| Estrategia | Ops (ops/m, Meses) | Activos+ | R neto / adv | Sharpe [IC90] | Sharpe adv | p_boot | p_plac |
|---|---:|---:|---:|---:|---:|---:|---:|
| `IBS_U20_SECTORES_11ETF` | 1271 (29.56/m, 43m) | 10/11 | +0.1218 / +0.1037 | +0.903 [+0.03, +2.28] | +0.767 | 0.0330 | 0.0025 |

## Episodios (`DESC`)

- `IBS_U20_INTL6_M1` — Episodios: media -0.019 (n 1230); sin los 3 peores meses +0.033; sin los 3 mejores -0.047; peores {'202003': -26.66, '201810': -21.02, '202206': -15.0}; mejores {'202303': 10.19, '202105': 10.25, '201609': 10.41}.
- `IBS_U20_SECTORES_11ETF` — Episodios: media +0.102 (n 4730); sin los 3 peores meses +0.124; sin los 3 mejores +0.078; peores {'202206': -33.21, '202412': -28.51, '202309': -27.62}; mejores {'200706': 27.87, '202003': 47.74, '201108': 49.72}.
- `XS_SECTOR_IBS_MN_9ETF` — Episodios: media -0.018 (n 470); sin los 3 peores meses -0.010; sin los 3 mejores -0.030; peores {'202602': -1.53, '202109': -1.5, '202108': -1.09}; mejores {'201807': 1.12, '200609': 1.42, '201705': 2.05}.
