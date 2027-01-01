# Resultado REP: `s2i_neon_cripto` (`B_BYB_COMBO_TRIPLE_42_K4H10_8H` + `B_BYB_COMBO_FCARRY_42_K4H10_8H`)

Estado: `VIGENTE` (**lectura ÚNICA congelada `REP` A5**, `< 2026-09-30T22:00:00Z`; autorizada por Nico el `2026-12-31`; **CERO `HOLDOUT`, CERO `HOLDOUT_SELLADO`**).
Fecha: `2026-12-31`
Pre-registro: [PREREGISTRO_REP.md](PREREGISTRO_REP.md) · Script Colab: [colab_s2i_cripto_rep.py](colab_s2i_cripto_rep.py) (`104,5 s`, `0` sesiones residuales) · Datos crudos + HyroTrader: [RESULTADO_REP.json](RESULTADO_REP.json).
Frecuencia: `~7,7–7,9×/mes` de rotación (`299` días `REP` `2022–2026-09`, `4` patas largas + `4` cortas cada `8H`).
Lectura en dos preguntas:
- **Pregunta 1 (¿gana neto fuera de `DESC`?):** **SÍ, con `3/4` criterios congelados cumplidos (`53–54 %` de retención vs `DESC`, `4/5` años positivos, `APTA = True` en HyroTrader incluso a `20 bps`), pero formalmente `NO_CONFIRMA_REP` por `p_plac <= 0,05` (`0,1683` y `0,2178` sobre `299` días).**
- **Pregunta 2 (¿de dónde sale?):** no depende de `2024` (en `REP` **`2024` fue el único año negativo**, y **`ex-2024` sube a `+1,73` en `TRIPLE` y `+1,29` en `FCARRY`**), con `delist_hits = 0` en `REP`. La falta de significancia en `p_plac` se debe al tamaño muestral de `REP` (`299` días → `p95` placebo `= 1,44–1,45`).

---

## 1. Compuerta de paridad `DESC` (exacta al milímetro, antes de abrir `REP`)

| Candidato | `Sh_10` medido | `Sh_10` objetivo (`INFORME_S2I.md`) | `diff` | `Sh_20` | `delist_hits` |
|---|---:|---:|---:|---:|---:|
| `B_BYB_COMBO_TRIPLE_42_K4H10_8H` | **`1,367`** | `1,367` | **`0,000`** | `1,168` | `2` |
| `B_BYB_COMBO_FCARRY_42_K4H10_8H` | **`1,557`** | `1,557` | **`0,000`** | `1,366` | `2` |

---

## 2. Lectura única `REP` A5 (`299` días, `2022–2026-09`, `0` `HOLDOUT`)

| Candidato | `Sh_10` (`>0,60`) | `Sh_20` (`>0,40`) | `Sh_40` | `ex-2024` | `yr+` (`>=3/5`) | Retención (`>=40 %`) | `p_plac` (`<=0,05`) | `delist` | `rot/m` | **Veredicto congelado** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`TRIPLE_42_K4H10_8H`** | **`+0,740`** ✅ | **`+0,542`** ✅ | `+0,149` | **`+1,725`** | **`4/5`** ✅ | **`54,1 %`** ✅ | `0,2178` (`p95=1,442`) ❌ | `0` | `7,92×` | **`NO_CONFIRMA_REP` (`3/4`)** |
| **`FCARRY_42_K4H10_8H`** | **`+0,822`** ✅ | **`+0,608`** ✅ | `+0,184` | **`+1,291`** | **`4/5`** ✅ | **`52,8 %`** ✅ | `0,1683` (`p95=1,453`) ❌ | `0` | `7,65×` | **`NO_CONFIRMA_REP` (`3/4`)** |

### Desglose anual `REP` (`10 bps`)

| Candidato | `2022` (`60d`) | `2023` (`60d`) | `2024` (`57d`) | `2025` (`62d`) | `2026` (`60d`) | `ret10` / `ret20` |
|---|---:|---:|---:|---:|---:|---|
| `TRIPLE_42_K4H10_8H` | `+13,28 %` (`4,52`) | `+0,85 %` (`0,28`) | `-10,40 %` (`-2,09`) | `+3,16 %` (`0,71`) | `+7,75 %` (`1,99`) | `+14,64 %` / `+10,75 %` |
| `FCARRY_42_K4H10_8H` | `+9,77 %` (`3,32`) | `+0,94 %` (`0,33`) | `-1,98 %` (`-0,43`) | `+1,09 %` (`0,32`) | `+4,73 %` (`1,32`) | `+14,54 %` / `+10,79 %` |

---

## 3. Simulación oficial HyroTrader sobre `REP` (`edgelab/propfirm/cuenta.py`, `6.000` caminos, proxy `4H` min)

| Candidato | Costo | `APTA` | Plan elegido | `P12` (`f=0,50` vs `0-α`) | `Net12` (`f=0,50` vs `0-α`) | `alpha Net12` | `Net24` | `m1` |
|---|---:|:---:|---|---:|---:|---:|---:|---:|
| `TRIPLE_42_K4H10_8H` | `10 bps` | **`True`** | `HYRO_UN_PASO\|vol20` | `0,684` (`0,553`) | `+$5.293` (`+$2.712`) | `+$2.581` | `+$13.311` | `7,4 m` |
| `TRIPLE_42_K4H10_8H` | `20 bps` | **`True`** | `HYRO_UN_PASO\|vol20` | `0,656` (`0,556`) | `+$4.597` (`+$2.756`) | `+$1.841` | `+$11.703` | `7,6 m` |
| **`FCARRY_42_K4H10_8H`** | `10 bps` | **`True`** | `HYRO_UN_PASO\|vol20` | **`0,730`** (`0,607`) | **`+$6.233`** (`+$3.322`) | **`+$2.911`** | `+$15.092` | `6,8 m` |
| **`FCARRY_42_K4H10_8H`** | `20 bps` | **`True`** | `HYRO_UN_PASO\|vol20` | **`0,698`** (`0,608`) | **`+$5.417`** (`+$3.359`) | **`+$2.058`** | `+$13.342` | `7,2 m` |

*(Cautela metodológica: aquí `min4h` usa mínimos acumulados de `4H`; antes de poner dinero real en HyroTrader conviene verificar extremos `1H_EXT` y decidir si autorizar la lectura única de `HOLDOUT` A5 — que sigue **100 % virgen** — para resolver la falta de potencia de `299` días de `REP`.)*

## 4. Qué sigue
- **`REP` gastado.** No re-optimizar ni probar variantes sobre `REP`.
- **Decisión pendiente de Nico:** con `53–54 %` de retención, `4/5` años positivos, `ex-2024 > +1,29` y `APTA = True` en `10/20 bps`, evaluar si vale autorizar la **lectura única de `HOLDOUT` A5** (foco en `FCARRY_42_K4H10_8H`, que amortiguó mejor `2024`: `-1,98 %` vs `-10,40 %`) o mantenerla en `EN_SEGUIMIENTO`.
