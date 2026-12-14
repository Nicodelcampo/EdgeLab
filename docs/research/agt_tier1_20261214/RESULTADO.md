# Resultado DESC: `agt_tier1_20261214` (`AGT_TIER1_LITE`, 4 pruebas BH)

Estado: MEDIDO EN DESC (`< 2026-04-01`; `REP`, `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos sin abrir).
Pre-registro: `docs/research/agt_tier1_20261214/PREREGISTRO.md` (commit aislado previo).
Muestra: `ES, NQ, YM, RTY` M1 NT8 (`144` meses `DESC`, ajuste K68 + costos canónicos `edgelab.costos`). Tiempo cómputo: `159.88 s`.

Frecuencia: Canasta 4 índices en `DESC`: Trial 1 IBS base `809` ops (`5.62 ops/m`), Trial 2 LAT+RVOL `977` ops (`6.78 ops/m`), Trial 3 ToD RVOL `4177` ops (`29.01 ops/m`), Trial 4 Failed Auction VA `3738` ops (`25.96 ops/m`).

## Lectura en dos preguntas (Pregunta 1: ¿Gana neto contra cero / BH q=0.10? | Pregunta 2: ¿Supera placebo?)

Lectura en dos preguntas:
- **Trial 1 (`IBS_COND_SHAPE_VM` — #49/#25 sobre IBS < 0.10):** Base IBS `DESC` (`n=809`): `+0.1833 R` (`Sh=0.514`). Filtro LOYO OOS: `Sh=0.494` (`Δ Sh=-0.021`, `p_null=0.5360`, `q_BH=1.0000`, filtros elegidos `{'shape_not_P': 18, 'vm_dir_le0': 3}`) -> **NO_GANA**.
- **Trial 2 (`LAT_LEDGE_IMBALANCE_M15` — #26 + #21):** `n=977` (`6.78 ops/m`), neto `-0.0106 R`, adverso `-0.0245 R`, `Sh=-0.142` (`IC90 [-0.697, 0.288]`), `p_boot=0.6767`, `q_BH=1.0000` | Placebo `pm=-0.0275` (`p_plac=0.055`) -> **NO_GANA**.
- **Trial 3 (`TOD_RVOL_CONTINUACION_M15` — #21):** `n=4177` (`29.01 ops/m`), neto `-0.0351 R`, adverso `-0.0488 R`, `Sh=-0.976` (`IC90 [-1.527, -0.476]`), `p_boot=0.9998`, `q_BH=1.0000` | Placebo `pm=-0.0254` (`p_plac=0.965`) -> **NO_GANA**.
- **Trial 4 (`VA_FAILED_AUCTION_M15` — #33):** `n=3738` (`25.96 ops/m`), neto `-0.0417 R`, adverso `-0.0638 R`, `Sh=-1.124` (`IC90 [-1.559, -0.69]`), `p_boot=1.0`, `q_BH=1.0000` | Placebo `pm=-0.0259` (`p_plac=0.9975`) -> **NO_GANA**.

## Desglose descriptivo `IBS < 0.10` en `DESC` por #49 Profile Shape y #25 Value Migration

- **Por Shape (#49):** `{'?': {'count': 459, 'mean': 0.2222}, 'D': {'count': 149, 'mean': 0.0702}, 'I': {'count': 24, 'mean': 0.4096}, 'P': {'count': 76, 'mean': -0.0203}, 'b': {'count': 101, 'mean': 0.2729}}`
- **Por Value Migration Dir (#25):** `{-1: {'count': 365, 'mean': 0.2529}, 0: {'count': 266, 'mean': 0.1887}, 1: {'count': 178, 'mean': 0.0326}}`

## Diagnóstico de episodios (mensual neto)

- Trial 1 IBS base: Episodios: media +0.183 (n 809); sin los 3 peores meses +0.236; sin los 3 mejores +0.125; peores {'200712': -14.49, '200804': -13.68, '202504': -10.96}; mejores {'201401': 12.28, '202109': 18.41, '202603': 19.55}.
- Trial 2 LAT+RVOL: Episodios: media -0.011 (n 977); sin los 3 peores meses +0.001; sin los 3 mejores -0.032; peores {'202401': -3.85, '202607': -3.76, '201207': -3.46}; mejores {'200910': 4.58, '202511': 5.24, '202412': 10.23}.
- Trial 3 ToD RVOL: Episodios: media -0.035 (n 4177); sin los 3 peores meses -0.028; sin los 3 mejores -0.043; peores {'200603': -12.91, '201701': -10.28, '201803': -8.68}; mejores {'201609': 9.17, '202412': 9.46, '202003': 12.77}.
- Trial 4 Failed Auction VA: Episodios: media -0.042 (n 3738); sin los 3 peores meses -0.034; sin los 3 mejores -0.048; peores {'200907': -12.13, '202503': -10.88, '202008': -9.27}; mejores {'201007': 5.04, '201008': 5.94, '201810': 7.44}.
