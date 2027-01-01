# Resultado HOLDOUT A5: `s2i_neon_cripto` (`B_BYB_COMBO_FCARRY_42_K4H10_8H` + `B_BYB_COMBO_TRIPLE_42_K4H10_8H`)

Estado: `VIGENTE` (**lectura ÚNICA congelada `HOLDOUT` A5**, `< 2026-09-30T22:00:00Z`; autorizada por Nico el `2026-12-31`; **CERO `HOLDOUT_SELLADO`** `>= 2026-10-01`).
Fecha: `2026-12-31`
Pre-registro: [PREREGISTRO_HOLDOUT.md](PREREGISTRO_HOLDOUT.md) · Script Colab: [colab_s2i_cripto_holdout.py](colab_s2i_cripto_holdout.py) (`93,1 s`, `0` sesiones residuales) · Datos crudos + HyroTrader: [RESULTADO_HOLDOUT.json](RESULTADO_HOLDOUT.json).
Frecuencia: `~8,1–8,2×/mes` de rotación (`454` días `HOLDOUT` `2022–2026-09`, `4` patas largas + `4` cortas cada `8H`).
Lectura en dos preguntas:
- **Pregunta 1 (¿confirma estadísticamente en `HOLDOUT` A5?):** **NO (`NO_CONFIRMA_HOLDOUT` estricto).** Ni `FCARRY` (`p_plac = 0,3762`) ni `TRIPLE` (`p_plac = 0,5248`) superan `p_plac <= 0,05` frente a `100` desplazamientos circulares de tiempo (`p95 = 1,862–1,943`).
- **Pregunta 2 (¿de dónde sale y qué sobrevive?):** **`FCARRY_42_K4H10_8H` supera claramente a `TRIPLE` y cumple `3/4` criterios en `REP` *y* `3/4` en `HOLDOUT`** (`Sh_10 = +0,748`, `Sh_20 = +0,508`, `4/5` años positivos, `APTA = True` en HyroTrader a `10` y `20 bps`), **pero `2024` concentró `+15,09 %` de `+18,88 %` en `HOLDOUT` (`ex-2024 = +0,201`)**. `TRIPLE` cayó a `2/5` años positivos y `ex-2024 = -0,453`: la pata de **carry de funding (`-F_lag`)** es la que sostuvo consistencia entre particiones.

---

## 1. Trayectoria completa `DESC → REP → HOLDOUT` (`1.695` días `2022–2026-09`, `0` `HOLDOUT_SELLADO`)

| Candidato | Partición | `n_days` | `Sh_10` (`>0,60`) | `Sh_20` (`>0,40`) | `Sh_40` | `ret10 / ret20` | `ex-2024` | `yr+` (`>=3/5`) | `p_plac` (`<=0,05`) | `delist` |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| **`FCARRY_42_K4H10_8H`** | `DESC` *(paridad `0,000`)* | `942` | `+1,557` | `+1,366` | `+0,984` | — | `+1,446` | `5/5` | `0,0099` | `2` |
| **`FCARRY_42_K4H10_8H`** | `REP` | `299` | **`+0,822`** ✅ | **`+0,608`** ✅ | `+0,184` | `+14,54 % / +10,79 %` | `+1,291` | **`4/5`** ✅ | `0,1683` ❌ | `0` |
| **`FCARRY_42_K4H10_8H`** | **`HOLDOUT`** | **`454`** | **`+0,748`** ✅ | **`+0,508`** ✅ | `+0,030` | `+18,88 % / +12,84 %` | `+0,201` | **`4/5`** ✅ | `0,3762` (`p95=1,862`) ❌ | `2` |
| `TRIPLE_42_K4H10_8H` | `DESC` *(paridad `0,000`)* | `942` | `+1,367` | `+1,168` | `+0,772` | — | `+1,457` | `5/5` | `0,0198` | `2` |
| `TRIPLE_42_K4H10_8H` | `REP` | `299` | `+0,740` ✅ | `+0,542` ✅ | `+0,149` | `+14,64 % / +10,75 %` | `+1,725` | `4/5` ✅ | `0,2178` ❌ | `0` |
| `TRIPLE_42_K4H10_8H` | **`HOLDOUT`** | **`454`** | `+0,560` ❌ | `+0,313` ❌ | `-0,178` | `+13,96 % / +7,82 %` | `-0,453` | `2/5` ❌ | `0,5248` (`p95=1,943`) ❌ | `2` |

### Desglose anual `HOLDOUT` (`10 bps`)

| Candidato | `2022` (`92d`) | `2023` (`89d`) | `2024` (`90d`) | `2025` (`92d`) | `2026` (`91d`) |
|---|---:|---:|---:|---:|---:|
| **`FCARRY_42_K4H10_8H`** | `+1,30 %` (`0,24`) | `-2,57 %` (`-0,61`) | `+15,09 %` (`2,46`) | `+4,82 %` (`1,16`) | `+0,24 %` (`0,05`) |
| `TRIPLE_42_K4H10_8H` | `-4,89 %` (`-0,87`) | `-6,15 %` (`-1,46`) | `+22,68 %` (`4,11`) | `-1,19 %` (`-0,26`) | `+3,51 %` (`0,72`) |

---

## 2. HyroTrader oficial sobre `HOLDOUT` (`edgelab/propfirm/cuenta.py`, `6.000` caminos, proxy `4H` min)

| Candidato | Costo | `APTA` | Plan elegido | `P12` (`f=0,50` vs `0-α`) | `Net12` (`f=0,50` vs `0-α`) | `alpha Net12` | `Net24` | `m1` |
|---|---:|:---:|---|---:|---:|---:|---:|---:|
| **`FCARRY_42_K4H10_8H`** | `10 bps` | **`True`** | `HYRO_UN_PASO\|vol18` | **`0,665`** (`0,561`) | **`+$4.892`** (`+$2.722`) | **`+$2.170`** | `+$12.216` | `7,5 m` |
| **`FCARRY_42_K4H10_8H`** | `20 bps` | **`True`** | `HYRO_UN_PASO\|vol18` | **`0,634`** (`0,564`) | **`+$4.185`** (`+$2.774`) | **`+$1.411`** | `+$10.690` | `7,8 m` |
| `TRIPLE_42_K4H10_8H` | `10 bps` | `True` | `HYRO_UN_PASO\|vol20` | `0,680` (`0,592`) | `+$4.822` (`+$3.039`) | `+$1.783` | `+$12.069` | `7,3 m` |
| `TRIPLE_42_K4H10_8H` | `20 bps` | `True` | `HYRO_UN_PASO\|vol20` | `0,644` (`0,594`) | `+$4.055` (`+$3.072`) | `+$983` | `+$10.434` | `7,6 m` |

## 3. Conclusión y qué sigue
- **`REP` y `HOLDOUT` A5 de `S2I_NEON_CRIPTO` quedan gastados.** No re-optimizar ni repetir `TRIPLE_42_K4H10_8H` (cerrar en favor de `FCARRY`).
- **Para `FCARRY_42_K4H10_8H`:** no tiene confirmación estadística formal (`p_plac = 0,168 / 0,376`), pero es el candidato cripto **más estable fuera de muestra** de EdgeLab (`~0,75–0,82` Sharpe a `10 bps`, `~0,51–0,61` a `20 bps`, `4/5` años positivos tanto en `REP` como en `HOLDOUT`, `APTA = True` en ambos). Si se evalúa en HyroTrader, hacerlo sólo con **verificación previa de `1H_EXT`** y **riesgo/tamaño mínimo**, asumiendo que la media real probable es `Sh_20 ≈ 0,50` (no `1,37` de `DESC`).
