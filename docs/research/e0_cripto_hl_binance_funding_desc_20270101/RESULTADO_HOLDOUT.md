# Resultado HOLDOUT: `e0_cripto_hl_binance_funding_desc_20270101` (`HL vs Binance` delta-neutral funding arb)

Estado: VIGENTE
Frecuencia: baja en régimen actual (`2026-10..12`: `16` ops / `3` meses en `72 h` y `14` ops / `3` meses en `7 d` sobre `23` perps líquidos ≈ `5` ops/mes).
Lectura en dos preguntas:
- **Pregunta 1 (¿el efecto de *funding* es real en `HOLDOUT`?):** **Sí, estadísticamente es real** (`t_day` de `+4,10` a `+6,05` en `HOLDOUT_A5` para las 4 celdas).
- **Pregunta 2 (¿supera `CONFIRMA_HOLDOUT` y le gana a la tasa libre de riesgo USD `4,5 %`?):** **No (`CONFIRMA_HOLDOUT = False`, `0/4` celdas).** El spread se comprimió con fuerza en `2025–2026` y dejó el `ROE` anualizado con margen `2×/3×` en **`+1,9 %..+3,5 %` (`HOLDOUT_A5`)** y **`+1,2 %..+3,9 %` (`POST_20260930`)**, por debajo de *T-bills* (`4,5 %`).

---

## 1. Compuerta de paridad `DESC` y `REP` (`PASS`, exacto `diff = 0,000`)

- `DESC`: `HL_BN_THR3_H72H` `528 / +18,60 bp`; `HL_BN_THR3_H7D` `326 / +36,90 bp`.
- `REP`: `HL_BN_THR3_H72H` `214 / +26,61 bp`; `HL_BN_THR3_H7D` `125 / +51,33 bp`.

## 2. `HOLDOUT_A5` (`2024-01-01 .. 2026-09-30T22:00:00Z`, meses `HOLDOUT`)

| Celda | `ops` (`d`) | `WR` | `fund` bp | `px_leg` bp (`p5`) | **`M7` bp** | **`t_day`** | `ex3` bp | `T19` bp | **`ROE 2×/3×`** | `2024` / `25–26` bp | `CONFIRMA` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`HL_BN_THR3_H72H`** | `143` (`84`) | `75,5 %` | `+11,95` | `-0,37` (`-11,21`) | **`+4,58`** | `+4,098` | `+5,04` | `-7,42` | **`+2,8 % / +1,9 %`** | `+12,40 / -4,30` | **`False`** |
| **`HL_BN_THR3_H7D`** | `107` (`63`) | `75,7 %` | `+19,61` | `+0,78` (`-14,19`) | **`+13,39`** | `+5,511` | `+12,48` | `+1,39` | **`+3,5 % / +2,3 %`** | `+22,00 / +5,25` | **`False`** |
| `HL_BB_THR3_H72H` (sec.) | `127` (`78`) | `64,6 %` | `+8,73` | `0,00` | `+1,73` | `+4,024` | `+3,34` | `-10,27` | `+1,1 % / +0,7 %` | `+5,35 / -0,86` | `False` |
| `HL_BB_THR3_H7D` (sec.) | `100` (`61`) | `70,0 %` | `+14,27` | `0,00` | `+7,27` | `+6,051` | `+10,64` | `-4,73` | `+1,9 % / +1,3 %` | `+10,92 / +4,40` | `False` |

## 3. Tramo reciente priorizado por Nico: `POST_20260930` (`2026-10-01 .. 2027-01-01T16:00:00Z`)

| Celda | `ops` (`d`) | `WR` | `fund` bp | `px_leg` bp (`p5`) | **`M7` bp** | **`t_day`** | `ex3` bp | `T19` bp | **`ROE 2×/3×`** | Rango |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`HL_BN_THR3_H72H`** | `16` (`14`) | `75,0 %` | `+8,82` | `+4,57` (`-8,64`) | **`+6,39`** | `+1,672` | `+1,78` | `-5,61` | **`+3,9 % / +2,6 %`** | `20261001..20261215` |
| **`HL_BN_THR3_H7D`** | `14` (`12`) | `64,3 %` | `+12,16` | `+1,75` (`-9,95`) | **`+6,91`** | `+1,248` | `-2,57` | `-5,09` | **`+1,8 % / +1,2 %`** | `20261001..20261219` |
| `HL_BB_THR3_H72H` (sec.) | `28` (`20`) | `64,3 %` | `+9,96` | `0,00` | `+2,96` | `+0,998` | `-0,13` | `-9,04` | `+1,8 % / +1,2 %` | `20261008..20270101` |
| `HL_BB_THR3_H7D` (sec.) | `21` (`17`) | `81,0 %` | `+18,20` | `0,00` | `+11,20` | `+3,146` | `+8,12` | `-0,80` | `+2,9 % / +1,9 %` | `20261008..20261230` |

### Desglose mensual `POST_20260930` (`HL vs Binance`)

| Mes | `H72H` `ops` (`WR`) | `H72H` `fund` / `px` | **`H72H` `M7`** (`T19`) | `H7D` `ops` (`WR`) | `H7D` `fund` / `px` | **`H7D` `M7`** (`T19`) |
|---|---:|---:|---:|---:|---:|---:|
| `2026-10` | `7` (`57,1 %`) | `+2,88 / +3,77` | **`-0,36`** (`-12,36`) | `6` (`50,0 %`) | `+6,19 / -0,94` | **`-1,75`** (`-13,75`) |
| `2026-11` | `5` (`80,0 %`) | `+8,48 / +6,01` | **`+7,49`** (`-4,51`) | `4` (`50,0 %`) | `+10,18 / +3,24` | **`+6,42`** (`-5,58`) |
| `2026-12` | `4` (`100,0 %`) | `+19,65 / +4,16` | **`+16,81`** (`+4,81`) | `4` (`100,0 %`) | `+23,08 / +4,29` | **`+20,37`** (`+8,37`) |

## 4. `COMBINED_HO` (`HOLDOUT_A5 ∪ POST_20260930`)
- **`HL_BN_THR3_H72H`:** `ops=159 (98d)`, `WR 75,5 %`, `M7 +4,76 bp` (`t=+4,374`, `ex3=+5,29`), `T19 -7,24`, **`ROE 2×/3× = +2,9 % / +1,9 %`** → **`CONFIRMA = False`**.
- **`HL_BN_THR3_H7D`:** `ops=121 (75d)`, `WR 74,4 %`, `M7 +12,64 bp` (`t=+5,450`, `ex3=+11,90`), `T19 +0,64`, **`ROE 2×/3× = +3,3 % / +2,2 %`** → **`CONFIRMA = False`**.

## 5. Conclusión práctica
1. **El mecanismo es real pero no paga el costo de oportunidad** en `23` perps grandes en `2025–2026`: con margen `2×–3×` rinde **`+1,2 %..+3,9 %` anualizado**, debajo de `4,5 %` USD libre de riesgo, y en `2026-10..12` disparó apenas `4–7` veces al mes.
2. **Cuándo volvería a tener sentido:** sólo como **módulo oportunista** durante picos de *funding* (como `2026-12`, donde dio `+16,81 / +20,37 bp` con `100 % WR`), o ampliando a un universo mucho más ancho (`60–200` altcoins con *funding* más disperso y ejecución *maker* real verificada). **No desplegar capital dedicado en las `23` mayores.**

Artefactos: [PREREGISTRO_HOLDOUT.md](PREREGISTRO_HOLDOUT.md), [hl_bn_holdout.py](hl_bn_holdout.py), [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json).
