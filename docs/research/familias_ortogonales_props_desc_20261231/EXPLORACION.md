# Exploración DESC: `familias_ortogonales_props_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (`Encaje: cuenta=intradia_prop; ops_mes=12.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.15`) · Script Colab: [colab_familias_ortogonales_props_desc.py](colab_familias_ortogonales_props_desc.py) (`444,8 s`, `0` sesiones residuales) · Datos crudos: [RESULTADOS.json](RESULTADOS.json) · Ortogonalidad local: [ORTOGONALIDAD_Y_PROP.json](ORTOGONALIDAD_Y_PROP.json).

---

## 1. Veredicto principal: **`0/67` sobrevivientes `max_null` (`NO_REPETIR`)**

- **Control global `max_null` (`10.000` perms por día sobre `R_net`, `K = 67`, `D = 2.533`):** `q95 = 3,062`, `q99 = 3,558`, **`0/67` sobrevivientes**.
- **Ortogonalidad real confirmada:** todas las familias mostraron correlación mínima frente a `PROP_B2_LIMPIA` (`|corr_all| <= 0,06`), pero **ninguna alcanzó `t_cl_net >= 1,65`** tras costos canónicos reales (`estres_prop: {}`).

---

## 2. Resumen por familia (`RESULTADOS.json`, `DESC` A5)

| Familia | Mejor celda (`1×`) | `n` | `fric_R` | Bruto (`t_gr`) | Neto `1×` (`t_net`) | `2×` adv | Lectura |
|---|---|---:|---:|---:|---:|---:|---|
| **`P1` Bonos** | `P1b_ZB_DIV_CONT_SL75_RR15` | `319` | `0,127` | **`+0,1176`** | `-0,0102 (-0,28)` | `-0,0930` | Ver pista observacional abajo (`SL` angosto) |
| **`P1a` Bonos** | `P1a_ZN_FADE_SL50_EOD` | `747` | `0,200` | **`-0,1014 (-3,17)`** | `-0,3112 (-9,67)` | — | `FADE` pierde fuerte en bruto (ver §3) |
| **`P1a` Bonos** | `P1a_ZB_FADE_SL50_EOD` | `585` | `0,189` | **`-0,0969 (-2,73)`** | `-0,2877 (-8,08)` | — | Mismo signo en ambos Tesoros |
| **`P2a` Energía/Metales** | `P2a_NG_CONT_RR2_SL50` | `645` | `0,060` | `+0,0492` | `-0,0115 (-0,30)` | `-0,0465` | Sin edge en apertura pit (`CL/NG/HG/SI` neg.) |
| **`P2b` Post-EIA** | `P2b_CL_EIA_CONT_P60` | `354` | `0,031` | `+0,0393` | `+0,0071 (+0,19)` | `-0,0096` | Cero edge (`NG` también negativo) |
| **`P3a` FX LDN `FADE`** | `P3a_EURUSD_FADE_SL60_EOD` | `378` | `0,006` | `+0,0160` | `+0,0097 (+0,25)` | `-0,0031` | `BASKET10` **`-0,0324 R (t=-1,81)`** (`CONT -0,0093`) |
| **`P3b` FX `XS_DN`** | `P3b_FX10_XS_DN_FADE_L2S2` | `1.545` | `0,015` | — | `-0,0157 (-1,58)` | — | Negativa intradía |
| **`P4` DAX** | `P4a_DAX_GAP_FADE_EOD` | `378` | `0,010` | `+0,0121` | `+0,0016 (+0,03)` | `-0,0044` | `P4b ES_CONV` `-0,0266 R (-0,42)` |

*(Controles `P1a` verifican el contraste bruto: `CTRL_P1a_ZN_WEAK_SL50_EOD` `-0,0151 R` (`t_gr=-0,82`), `PLC_P1_ZN_1130` `-0,0135 R` (`t_gr=-0,51`), `CTRL_P1a_ZB_WEAK_SL50_EOD` `-0,0099 R` (`t_gr=-0,48`), `PLC_P1_ZB_1130` `-0,0348 R` (`t_gr=-1,08`).)*

---

## 3. Pista observacional genuina en Bonos (`ZN`/`ZB`) — NO probada como `CONT` con stop ancho

Aunque `P1` se cierra en `NO_REPETIR` para `FADE` y `SL = 0,50–0,75 ATR20` (`fric_R = 0,13–0,20`, violando `F-STOP-GRANDE-FRENTE-A-FRICCION`), los resultados brutos apuntan de forma simétrica al signo **opuesto**:
- **`ZN` (`09:50→15:00 NY`, `n=747`):** `FADE` pierde **`-0,1014 R` bruto (`t_gr = -3,17`)** vs `WEAK` `-0,0151` y placebo `11:30` `-0,0135`.
- **`ZB` (`09:50→15:00 NY`, `n=585`):** `FADE` pierde **`-0,0969 R` bruto (`t_gr = -2,73`)** vs `WEAK` `-0,0099` y placebo `11:30` `-0,0348`.
- **`P1b_ZB_DIV_CONT_SL75_RR15`:** `+0,1176 R` bruto.
- **Implicación:** cuando los Tesoros (`ZN`/`ZB`) se mueven fuerte antes de `09:45 NY`, **tienden a continuar** hasta `15:00 NY` (`corr_all = +0,024` vs `PROP_B2_LIMPIA`). Para evaluarlo limpiamente haría falta un **nuevo pre-registro `DESC`** de `CONT` con **stop ancho `SL >= 1,25–1,50 ATR20`** o sin stop intradía (para bajar `fric_R` a `<= 0,06`).

---

## 4. Correlación con `PROP_B2_LIMPIA` (`ORTOGONALIDAD_Y_PROP.json`, `DESC` `2018–2026`)

| Serie | `ORB_NQ` (`all`) | `RUPTURA_PREVIA` (`all`) | `ORO_MADRUGADA` (`all`) | `PROP_B2_LIMPIA` (`all` / `ambos`) |
|---|---:|---:|---:|---:|
| `P1b_ZB_DIV_CONT_SL75_RR15` | `+0,017` | `+0,039` | `-0,032` | `+0,024` / `+0,100` |
| `P2a_CL_FADE_SL50` | `-0,020` | `-0,044` | `-0,067` | `-0,057` / `-0,147` |
| `P2b_CL_EIA_CONT_P60` | `-0,011` | `-0,012` | `+0,057` | `0,000` / `-0,007` |
| `P3a_BASKET10_FADE_SL60_EOD` | `-0,005` | `-0,027` | `+0,034` | `~0` |
| `P3b_FX10_XS_DN_FADE_L2S2` | `-0,030` | `-0,037` | `+0,048` | `-0,022` / `-0,032` |
| `P4a_DAX_GAP_FADE_EOD` | `-0,022` | `+0,033` | `-0,047` | `+0,016` / `+0,031` |
