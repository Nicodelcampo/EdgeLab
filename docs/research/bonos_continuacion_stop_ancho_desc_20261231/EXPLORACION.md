# Exploración DESC: `bonos_continuacion_stop_ancho_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (`Encaje: cuenta=intradia_prop; ops_mes=10.0; ops_rep=250; potencia_rep=0.80; bruto_sd=0.15`) · Script Colab: [colab_bonos_cont_desc.py](colab_bonos_cont_desc.py) (`62,2 s`, `0` sesiones residuales) · Datos crudos: [RESULTADOS.json](RESULTADOS.json) · Ortogonalidad local: [ORTOGONALIDAD_Y_PROP.json](ORTOGONALIDAD_Y_PROP.json).

---

## 1. Veredicto principal: **`0/84` sobrevivientes `max_null` (`NO_REPETIR`)**

- **Control global `max_null` (`10.000` perms `sign-flip` por día sobre `R_net`, `K = 84`, `D = 1.409`):** `q95 = 2,643`, `q99 = 3,221`, **`0/84` sobrevivientes**.
- **Datos evaluados (`DESC` A5):** `ZN` (`3.005` días, `20060109..20260731`), `ZB` (`2.284` días, `20110103..20260731`), `ES` (`3.019` días, `20060105..20260731`), calendario Tier-1 `08:30 NY` (`1.418` fechas pre-HD desde `config/noticias/calendario_usd_tier1.csv`).
- **Diagnóstico definitivo:** ampliar el stop a `1,25–2,00 ATR20` sí redujo `fric_R` de `0,13–0,20` a **`0,048–0,080`**, y la **continuación bruta en `ZN` existe** (`+0,0662 R`, `t_gr = +3,56` en `W3 ALL NOSL`, vs `WEAK +0,0032`, `PLC 11:30 +0,0022` y `FADE -0,0662`), **pero la magnitud bruta (`+0,019..+0,074 R`) no cubre el costo canónico `1×`** en ninguna de las `84` celdas, y **se deteriora claramente en `2018–2026` (`la` de `-0,045` a `-0,086 R`)**.
- **Decisión:** cerrar definitivamente como **`NO_REPETIR`** en `ZN`/`ZB` intradía `M1` con costos canónicos. No gastar `REP` ni `HOLDOUT`.

---

## 2. Mejores celdas (`CONT`), controles y placebos (`RESULTADOS.json`)

| Celda | `n` | `fric_R` | Bruto (`t_gr`) | Neto `1×` (`t_net`) | `2×` adv | `ea / la` | `ev / od` | `yr+` |
|---|---:|---:|---:|---:|---:|---|---|---:|
| `ZN_W3_0825_0945_CONT_DIVES_SL125` | `456` | `0,0782` | `+0,0613 (+3,39)` | **`-0,0212 (-1,18)`** | `-0,0734` | `+0,0042 / -0,0652` | `-0,0495 / +0,0107` | `10/21` |
| `ZN_W3_0825_0945_CONT_DIVES_SL150` | `456` | `0,0652` | `+0,0493 (+3,21)` | `-0,0195 (-1,27)` | `-0,0630` | `+0,0017 / -0,0563` | `-0,0454 / +0,0097` | `9/21` |
| `ZN_W3_0825_0945_CONT_DIVES_NOSL` | `456` | `0,0978` | `+0,0736 (+3,18)` | `-0,0296 (-1,28)` | `-0,0947` | `+0,0031 / -0,0862` | `-0,0686 / +0,0145` | `10/21` |
| `ZN_W3_0825_0945_CONT_DIVES_SL200` | `456` | `0,0489` | `+0,0359 (+3,07)` | `-0,0157 (-1,34)` | `-0,0482` | `+0,0014 / -0,0452` | `-0,0359 / +0,0072` | `10/21` |
| `BASKET_W3_0825_0945_CONT_DIVES_SL125` | `793` | `0,0775` | `+0,0494 (+2,55)` | `-0,0305 (-1,72)` | `-0,0815` | `-0,0031 / -0,0678` | `-0,0649 / +0,0074` | `9/21` |
| `BASKET_W3_0825_0945_CONT_DIVES_NOSL` | `793` | `0,0968` | `+0,0600 (+2,32)` | `-0,0400 (-1,78)` | `-0,1037` | `-0,0082 / -0,0832` | `-0,0843 / +0,0089` | `9/21` |
| `ZB_W3_0825_0945_CONT_DIVES_NOSL` | `337` | `0,0965` | `+0,0415 (+1,45)` | `-0,0540 (-1,89)` | `-0,1159` | `-0,0276 / -0,0803` | `-0,1062 / +0,0016` | `5/16` |
| `ZN_W3_0825_0945_CONT_ALL_NOSL` | `771` | `0,1006` | **`+0,0662 (+3,56)`** | `-0,0380 (-2,04)` | `-0,1037` | `-0,0128 / -0,0693` | — | `8/21` |
| `ZN_W3_0825_0945_CONT_M0830_NOSL` | `328` | `0,1022` | `+0,0421 (+1,42)` | `-0,0628 (-2,12)` | `-0,1290` | `-0,0495 / -0,0746` | — | `6/19` |
| `ZN_W2_0825_0900_CONT_ALL_NOSL` | `750` | `0,1002` | `+0,0471 (+2,19)` | `-0,0572 (-2,65)` | `-0,1231` | `-0,0479 / -0,0694` | — | `4/21` |
| `ZN_W1_0800_0945_CONT_M0830_SL200` | `304` | `0,0512` | `+0,0130 (+0,91)` | `-0,0403 (-2,85)` | `-0,0739` | `-0,0394 / -0,0412` | — | `3/19` |
| *Control:* `CTRL_ZN_W3_0825_0945_FADE_NOSL` | `771` | `0,1006` | `-0,0662 (-3,56)` | `-0,1703 (-9,12)` | `-0,2360` | `-0,1801 / -0,1580` | `-0,1383 / -0,2031` | `1/21` |
| *Control:* `CTRL_ZN_W3_0825_0945_WEAK_CONT_NOSL` | `2.044` | `0,1037` | `+0,0032 (+0,30)` | `-0,1036 (-9,55)` | `-0,1710` | `-0,0945 / -0,1160` | `-0,1010 / -0,1062` | `0/21` |
| *Control:* `CTRL_ZB_W3_0825_0945_FADE_NOSL` | `579` | `0,0943` | `-0,0279 (-1,32)` | `-0,1227 (-5,81)` | `-0,1840` | `-0,1333 / -0,1144` | `-0,0732 / -0,1690` | `1/16` |
| *Control:* `CTRL_ZB_W3_0825_0945_WEAK_CONT_NOSL` | `1.564` | `0,0958` | `+0,0193 (+1,60)` | `-0,0777 (-6,44)` | `-0,1406` | `-0,0893 / -0,0687` | `-0,0746 / -0,0809` | `1/16` |
| *Placebo:* `PLC_ZN_1130_CONT_SL150` | `748` | `0,0668` | `+0,0022 (+0,23)` | `-0,0673 (-6,96)` | `-0,1112` | `-0,0613 / -0,0751` | `-0,0829 / -0,0511` | `3/21` |
| *Placebo:* `PLC_ZB_1130_CONT_SL150` | `542` | `0,0624` | `+0,0132 (+1,19)` | `-0,0497 (-4,45)` | `-0,0905` | `-0,0462 / -0,0524` | `-0,0524 / -0,0470` | `3/16` |

*(Por qué falla pese a `t_gr = +3,56`: con `1,0 ATR20` como escala de riesgo, la fricción fija de `~0,10 R` en `ZN`/`ZB` exige `r_gross > +0,10 R` sostenido; el impulso matinal real apenas entrega `+0,06–0,07 R`, insuficiente incluso antes de deslizamiento adverso.)*

---

## 3. Ortogonalidad vs `PROP_B2_LIMPIA` (`ORTOGONALIDAD_Y_PROP.json`, `2018–2026` `DESC`)

| Serie | `ORB_NQ` (`all`) | `RUPTURA_PREVIA` (`all`) | `ORO_MADRUGADA` (`all`) | `BCE_SIGUE` (`all`) | `PROP_B2_LIMPIA` (`all` / `ambos`) |
|---|---:|---:|---:|---:|---|
| `ZN_W3_0825_0945_CONT_DIVES_SL125` | `+0,014` | `+0,029` | `-0,033` | `+0,059` | `+0,026` / `+0,144` (`n=104`) |
| `BASKET_W3_0825_0945_CONT_DIVES_SL125` | `0,000` | `+0,033` | `-0,048` | `+0,013` | `+0,015` / `+0,090` (`n=130`) |
| `ZB_W3_0825_0945_CONT_DIVES_NOSL` | `-0,013` | `+0,032` | `-0,059` | `-0,031` | `+0,003` / `+0,052` (`n=109`) |

*(Todas ortogonales, pero `estres_prop: {}` porque ninguna celda tiene neto positivo ni sobrevive `max_null`.)*
