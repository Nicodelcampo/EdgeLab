# Resultado: `cobertura_cola_y_ibs_no_equity_20261214` (`COBERTURA_COLA_IBS_20261214`)

- **Alcance:** Evaluación en `DESC` (+ `REP` condicional) de cobertura de cola izquierda para el pilar IBS (`HOLDOUT` y `TERMINAL` sellados).
- **Frecuencia:** Frecuencia: 17.31 ops/mes, +0.603 R/mes (+0.035 R/op), t mensual 1.16, 56 % de meses positivos, 147 meses (`IBS_U20_BONOS_ORO_6ETF`).
- **Lectura en dos preguntas:**
  1. `IBS_U20_BONOS_ORO_6ETF` (K66 + `2/5 bps`): `2544` ops (`17.31/m`, `5/6+`), `R neto = +0.0348` (`adv = -0.0083`), `Sh = +0.331` (`IC90 [-0.129, 0.812]`), `p_boot = 0.1202`, `q_BH = 0.2404`, `p_plac = 0.0025`, corr M / cola20% vs `IBS_11ETF = 0.3385 / 0.3132` -> **DESCARTADA_EN_DESC**.
  2. `IBS11_VIX_REGIMEN_SIZING` (`VIX > 1,15*SMA20 -> 0,5x`, `12.66%` ops): `Sh +0.984 -> +0.838` (`ΔSh = -0.1457`), `MDD 6.39 -> 5.92 R` (`Ret/MDD 6.89 -> 5.67`), exceso sobre exposición constante `p_boot = 0.9850`, `q_BH = 0.9850`, `p_plac = 1.0000` -> **DESCARTADA_EN_DESC**.
- **Episodios:** ver líneas abajo.

## Lectura en `REP`

No se abrió `REP` porque ninguna hipótesis superó simultáneamente `BH q <= 0,10` y `p_plac < 0,05` en `DESC`.

## Episodios (`DESC`)

- `IBS_U20_BONOS_ORO_6ETF` — Episodios: media +0.035 (n 2544); sin los 3 peores meses +0.059; sin los 3 mejores +0.012; peores {'202309': -26.32, '201005': -19.67, '201203': -13.05}; mejores {'201108': 15.91, '201406': 16.41, '201606': 25.92}.
- `IBS11_VIX_REGIMEN_SIZING` — Episodios: media +0.078 (n 4730); sin los 3 peores meses +0.099; sin los 3 mejores +0.064; peores {'202206': -34.54, '202412': -29.62, '201205': -26.03}; mejores {'202003': 24.18, '200706': 25.31, '201108': 26.22}.
