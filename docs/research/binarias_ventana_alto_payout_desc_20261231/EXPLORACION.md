# Exploración DESC: `binarias_ventana_alto_payout_desc_20261231`

Estado: `EXPLORACION` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `EMBARGO`, cero `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [IDEAS.md](IDEAS.md) (`Encaje: cuenta=intradia_prop; ops_mes=15.0; ops_rep=350; potencia_rep=0.85; bruto_sd=0.20`) · Script Colab: [colab_binarias_alto_payout_desc.py](colab_binarias_alto_payout_desc.py) (`816,7 s`, `0` sesiones residuales) · Datos crudos: [RESULTADOS.json](RESULTADOS.json).

---

## 1. Veredicto principal: **`0/30` sobrevivientes `max_null` (`NO_REPETIR`)**

Dentro de la ventana **`08:00–17:00 Europe/London`** (sesión Londres + solape LDN–NY, **excluyendo `WMR 15:45–16:15 UK`**) sobre **`10` pares G7** en Dukascopy M1 real `bid/ask` (`2016–2026-09`, `DESC` A5, `~2,19 M` barras M1 por par):
- **Control global `max_null` (`10.000` perms por día sobre `EV_80`, `K = 30`, `D = 1.560`):** `q95 = 2,891`, `q99 = 3,363`, **`0/30` sobrevivientes**.
- **Nota de auditoría sobre `B2_US_MACRO_POST_SPIKE`:** `us_market_events_calendar_2006_2026.parquet` (`5.282` filas) contiene únicamente flags diarios (`is_fomc_day`, `is_fomc_statement_day`, `is_monthly_opex`, `is_vix_expiry`) y **no** timestamps horarios de `08:30/10:00 NY`, por lo que `matched_0830 = 0` y `matched_1000 = 0`. Sólo se evaluó el control no-evento (`PLC_B2_NOEV_*`), y **`B2` con el calendario horario `edgelab.noticias` queda aún sin probar**.

---

## 2. Mejores celdas y controles (`RESULTADOS.json`)

| Celda | `n` (`días`) | `ops/m` | `WR` | `tie` | `EV_75` | `EV_80` | `EV_80_pen025` | `EV_90` | `t_cl_ev80` | `ea / la` (`EV_80`) | Spot `raw` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `B4b_Z25_FADE_H5_JPY4` | `7.054 (1.268)` | `94,1` | `55,88 %` | `0,47 %` | `-1,74 %` | `+1,06 %` | **`-3,95 %`** | `+6,65 %` | `+2,15` | `+2,15 / -0,46` | `-0,36 bp` |
| `B4b_Z25_FADE_H5_ALL10` | `20.802 (1.504)` | `277,4` | `54,68 %` | `0,47 %` | `-3,84 %` | `-1,11 %` | `-6,39 %` | `+4,36 %` | `+1,31` | `-1,35 / -0,77` | `-0,47 bp` |
| `B4b_Z25_FADE_H15_JPY4` | `7.054 (1.268)` | `94,1` | `54,25 %` | `0,26 %` | `-4,80 %` | `-2,09 %` | `-4,41 %` | `+3,34 %` | `+0,20` | `-0,82 / -3,86` | `-0,43 bp` |
| `B4b_Z25_FADE_H15_MAJ4` | `8.291 (1.412)` | `110,6` | `54,17 %` | `0,35 %` | `-4,86 %` | `-2,15 %` | `-5,23 %` | `+3,27 %` | `+0,11` | `-1,41 / -3,24` | `-0,30 bp` |
| `B4a_STRK5_FADE_H5_JPY4` | `18.426 (1.551)` | `245,7` | `53,61 %` | `0,48 %` | `-5,71 %` | `-3,03 %` | `-9,44 %` | `+2,33 %` | `-3,06` | `-1,84 / -4,56` | `-0,51 bp` |
| `B4a_STRK5_FADE_H5_ALL10` | `49.250 (1.557)` | `656,7` | `52,61 %` | `0,63 %` | `-7,31 %` | `-4,68 %` | `-11,30 %` | `+0,58 %` | `-8,88` | `-3,58 / -6,10` | `-0,64 bp` |
| `B3_NYSE_FADE_H15_JPY4` | `1.555 (802)` | `20,7` | `53,18 %` | `0,06 %` | `-6,86 %` | `-4,21 %` | `-7,16 %` | `+1,11 %` | `-1,46` | `-6,77 / -1,01` | `-0,50 bp` |
| `B3_NYSE_FADE_H5_JPY4` | `1.555 (802)` | `20,7` | `52,15 %` | `0,39 %` | `-8,34 %` | `-5,74 %` | `-9,36 %` | `-0,52 %` | `-2,59` | `-5,14 / -6,47` | `-0,45 bp` |
| `B3_NYSE_FADE_H15_MAJ4` | `1.547 (873)` | `20,6` | `52,04 %` | `0,13 %` | `-8,81 %` | `-6,21 %` | `-9,01 %` | `-1,00 %` | `-1,45` | `-7,27 / -4,87` | `-0,11 bp` |
| `B1_LDN_FADE_H5_MAJ4` | `3.121 (1.400)` | `41,6` | `51,91 %` | `0,61 %` | `-8,55 %` | `-5,96 %` | `-12,62 %` | `-0,77 %` | `-2,77` | `-5,99 / -5,91` | `-0,43 bp` |
| `B1_LDN_FADE_H5_JPY4` | `2.683 (1.255)` | `35,8` | `51,17 %` | `0,45 %` | `-10,00 %` | `-7,44 %` | `-12,05 %` | `-2,32 %` | `-2,67` | `-7,72 / -7,08` | `-0,81 bp` |
| *Placebo:* `PLC_B1_12UK_FADE_H5_MAJ4` | `1.966 (1.171)` | `26,2` | `50,20 %` | `0,71 %` | `-11,43 %` | `-8,92 %` | `-16,68 %` | `-3,90 %` | `-3,73` | `-6,20 / -12,45` | `-0,54 bp` |
| *Control:* `CTRL_B3_WEAK_FADE_H5_ALL10` | `11.513 (1.541)` | `153,5` | `50,40 %` | `0,63 %` | `-11,16 %` | `-8,64 %` | `-14,57 %` | `-3,60 %` | `-8,56` | `-9,60 / -7,39` | `-0,78 bp` |
| *Placebo:* `PLC_B2_NOEV_1000_L2_FADE_H5_ALL10` | `3.874 (1.099)` | `51,7` | `54,47 %` | `0,46 %` | `-4,22 %` | `-1,50 %` | `-5,91 %` | `+3,95 %` | `-0,86` | `-1,27 / -1,79` | `-0,36 bp` |

*(Incluso la mejor celda `B4b_Z25_FADE_H5_JPY4` sólo alcanza `EV_80 = +1,06 %` y **colapsa a `-3,95 %` con `-0,25 bp` de strike**, y es negativa en `2022–2026` (`-0,46 %`). El resto cae claramente por debajo del breakeven `55,56 %` para payout `80 %`.)*

---

## 3. Contraste con activos, payouts y ventanas horarias reales

- **Por qué el breakeven mata las señales genéricas:** con payout real **`80 %`** hace falta **`WR > 55,56 %`**, con **`85 %`** `> 54,05 %`, y con **`90 %`** `> 52,63 %` **después** de penalización de strike/feed. Las reversiones genéricas en solape (`B4a/B4b`), `B1` y `B3` dan `WR 51–55,9 %`, pero al restar `-0,25 bp` de strike se desploman a `EV_80 = -4 %` a `-13 %`.
- **Única estrategia confirmada hoy en ventana de alto payout y FX real no-OTC:** **`M2_WMR_DAILY_PREFIX`** (`16:01 → 16:06 UK` = **`13:01→13:06 UTC-3` nov–mar / `12:01→12:06 UTC-3` mar–oct**, `CONFIRMA_HOLDOUT`, `EV_80 +6,29 %`, `EV_90 +12,17 %`, `EURUSD +15,95 %`, `EURGBP +8,00 %`, `USDJPY +6,12 %`), operando **manualmente** con alerta desde PC o `OPERACIÓN PENDIENTE` nativa (sin bots ni autoclickers en Quotex/PO/IQ `Binary`).
- **Activos/payouts verificados:** en tu captura de Quotex (`14:30 UTC`), `EUR/JPY` (`92 %`), `AUD/JPY` (`90 %`), `EUR/AUD` (`90 %`), `EUR/GBP` (`90 %`) y `GBP/USD` (`90 %`) operan en FX **real** durante el solape Londres–NY (`~08:00–16:30 UK`). En Deriv, FX real exige **`>= 15 min`**, donde `WMR` pierde edge (`EV_80 +0,96 %`).

---

## 4. Estrategias de binarias aún NO probadas

1. **`B2_US_MACRO_POST_SPIKE` con calendario horario real (`edgelab.noticias`):** NFP, CPI, PPI, retail sales (`08:30 NY`) e ISM/JOLTS (`10:00 NY`) entrando a `+2/+5 min` tras impulso extremo (no pudo evaluarse acá por falta de columna horaria en `us_market_events_calendar`).
2. **`ECB_1415CET` condicionado a pre-fix `> p75` causal:** la misma lógica `M2_WMR_DAILY_PREFIX` aplicada al fix diario del BCE (`14:15 CET` = `13:15 UK`, plena ventana real de alto payout en `EURUSD`, `EURGBP`, `EURJPY`).
3. **`FOMC 14:05 NY` (post-comunicado) y conferencia `14:35 NY`:** muy poca frecuencia (`~8/año`) pero en plena ventana real `80–90 %`.
4. **`LBMA Gold Fix` (`10:30` y `15:00 UK`) condicionado a pre-fix `> p75` causal en `XAUUSD`:** `XAUUSD` ya tiene ticks/s1 en Kaggle y cotiza real en solape.
5. **Lag triangular en ticks reales (`EURUSD × USDJPY` vs `EURJPY`, `GBPUSD × USDJPY` vs `GBPJPY`):** requiere ticks sincronizados (por eso `AUDJPY` que empezaste a descargar también suma para `AUDUSD × USDJPY`).
