Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Profundización `IBS-RTH` (`09:30–15:55 NY`) y Lentes Técnicas de Canalización (sólo `DESC`)

> [!NOTE]
> Estudio exploratorio **estrictamente en `DESC`** (`2006-01-27 .. 2026-07-31`, `144` meses, `8.863` sesiones en `ES, NQ, YM, RTY`, cero `REP`, cero `HOLDOUT`, cero `TERMINAL >= 2026-10-01`). Cero escrituras en `E:\EdgeLab-rev1206`.  
> Script: [profundizar_ibs_rth_direccional_desc.py](profundizar_ibs_rth_direccional_desc.py) · JSON: [profundizar_ibs_rth_direccional_desc.json](profundizar_ibs_rth_direccional_desc.json)

---

## 1. Anatomía intradía del sesgo direccional (`ES, NQ, YM`, unidad = `ATR20` previo)

| Régimen día previo | `n` | Bruto RTH | Neto micro | `MAE p50 / p5` | `09:30–10:00` | `10:00–11:00` | `11:00–13:00` | `13:00–15:00` | **`15:00–15:55`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`IBS < 0.10`** | `683` | **`+0.0895`** | **`+0.0542`** | `-0.40 / -1.39` | `+0.0088` | `+0.0096` | `+0.0095` | **`+0.0245`** | **`+0.0371`** |
| **`IBS < 0.20`** | `1.319` | `+0.0691` | `+0.0335` | `-0.38 / -1.27` | `-0.0012` | **`+0.0231`** | `+0.0114` | `+0.0125` | **`+0.0233`** |
| `0.20 <= IBS <= 0.80` | `4.185` | `-0.0025` | `-0.0420` | `-0.31 / -1.22` | `+0.0075` | `-0.0082` | `+0.0113` | `-0.0049` | `-0.0082` |
| `IBS > 0.90` | `1.178` | `+0.0192` | `-0.0182` | `-0.27 / -1.16` | `+0.0146` | `+0.0015` | `-0.0026` | `+0.0087` | `-0.0030` |

**Lectura estructural:**
1. En `IBS < 0.10`, el **`69%` del retorno bruto** (`+0.0616` de `+0.0895`) ocurre en la **tarde (`13:00–15:55 NY`)**, después de un barrido bajista matutino típico (`MAE p50 = -0.40 ATR`).
2. No hay señal bajista simétrica en `IBS > 0.90` (`+0.0192` bruto, neutro/ligeramente positivo). El sesgo es asimétricamente **alcista tras capitulación**.

---

## 2. ¿Qué pasa al usar "lo técnico como lente" sobre la señal direccional? (`ES, NQ, YM`, `DESC`)

| Lente técnica de entrada (salida `15:55 NY`) | `IBS < 0.10` (`R/op` · `Sh` · `Ret/MDD` · `p`) | `IBS < 0.20` (`ops/m` · `R/op` · `Sh` · `Ret/MDD` · `p`) | Veredicto técnico |
|---|---|---|---|
| **`M0` Baseline `09:30` sin stop** | `+0.0542` · `0.502` · `3.00` · `0.0446` | `9.16/m` · `+0.0335` · `0.417` · `1.73` · `0.0719` | Referencia pura |
| **`M1` Espera `09:45`** | **`+0.0590`** · **`0.562`** · **`3.30`** · **`0.0259`** | `9.16/m` · `+0.0409` · **`0.509`** · `—` · `—` | Evita ruido de apertura |
| **`M3` Dip límite `-0.30 ATR`** | **`+0.1075`** · **`0.649`** · **`4.30`** · **`0.0151`** | **`4.55/m`** · **`+0.0932`** · **`0.767`** · **`5.55`** · **`0.0042`** | **MULTIPLICA el edge (sin selección adversa)** |
| `M6` Lente `TWAP` alcista M5 | `+0.0476` · `0.476` · `3.57` · `0.0481` | `9.02/m` · `+0.0269` · `0.347` · `1.95` · `0.1082` | Conserva, no mejora Sharpe |
| `M8` Lente `RSI(14)` giro M5 (`<35 -> >=40`) | `+0.0534` · `0.479` · `3.59` · `0.0471` | `6.77/m` · `+0.0315` · `0.372` · `2.12` · `0.0963` | Conserva, mejora `Ret/MDD` leve |
| `M4` Sweep `-0.25 ATR` + Reclaim `09:30` | `+0.0582` · `0.335` · `1.24` · `0.1211` | `2.94/m` · `+0.0321` · `0.230` · `0.82` · `0.2125` | Pierde frecuencia y Sharpe |
| `M7` Lente `EMA9 > EMA21` M5 | `+0.0293` · `0.269` · `1.70` · `0.1743` | `8.42/m` · `+0.0120` · `0.152` · `0.86` · `0.2899` | **Destruye el edge** (entra tarde) |
| `M2` Lente tendencial `ORB30` long | `+0.0098` · `0.074` · `0.29` · `0.3961` | `5.97/m` · `-0.0125` · `-0.166` · `-0.41` · `0.7275` | **Destruye el edge** (choca con el mecanismo) |

> [!IMPORTANT]
> **Ley descubierta:** Lo técnico **SÍ potencia** una señal direccional, **pero SÓLO cuando la lente técnica es coherente con el mecanismo de la señal**:
> - Sobre una señal de **reversión / provisión de liquidez (`IBS`)**, las lentes de **confirmación tendencial (`ORB30`, `EMA9>21`) matan el edge** porque te hacen pagar el rebote cuando ya ocurrió.
> - En cambio, una lente de **absorción / retroceso (`M3` dip `-0.30 ATR`)** hace lo opuesto a `F-ENTRADA-RETROCESO-SELECCION-ADVERSA` (que era sobre rupturas): aquí **duplica/triplica el `R/op` (`+0.0335 -> +0.0932`), lleva el Sharpe a `0.767` (`p = 0.0042`) y `Ret/MDD` a `5.55`**, además de bajar el peor día de `-1.594` a `-1.294 R`. *(Requiere auditoría de fill estricto con 1 tick de penetración y prueba congelada en `REP` sin optimizar el umbral `0.30`.)*

### Stops estructurales (`M0` en `IBS < 0.10`)
- `Sin stop`: `Sh = 0.502`, peor MAE 1 micro: `ES -$984`, `YM -$663`, `NQ -$1.498`.
- `Stop 2.0 ATR`: `Sh = 0.461` (`92%` del Sharpe).
- `Stop 1.5 ATR`: `Sh = 0.372`.
- `Stop 1.0 ATR`: `Sh = 0.121` (**mata el edge**, corta el barrido matutino normal de `-0.40 a -1.0 ATR`).

---

## 3. Sinergia y efecto multiplicador sobre la cartera prop existente (`DESC`, `1.040` días)

- **Correlación diaria de `IBS_RTH_010` con las 5 estrategias prop de `NQ`:** `T_NQ: 0.050`, `R_NQ: -0.009`, `Z_NQ: 0.138`, `RQ5_NQ: 0.075`, `FR_NQ: 0.039` → **prácticamente ortogonal**.
- **Efecto multiplicador (rendimiento medio de cada estrategia en días `IBS_prev(NQ) < 0.20` vs resto de días, `DESC`):**
  - **`FR_NQ`:** `+82.61` (`n=68`) vs `+13.56` (`n=276`) → **6.1× mayor**
  - **`T_NQ`:** `+36.91` (`n=148`) vs `+19.85` (`n=643`) → **1.9× mayor**
  - **`RQ5_NQ`:** `+35.48` (`n=113`) vs `+19.13` (`n=475`) → **1.9× mayor**
  - **`R_NQ`:** `+168.35` (`n=16`) vs `+92.42` (`n=99`) → **1.8× mayor**
  - **`Z_NQ` (tendencial):** **`-47.22`** (`n=25`) vs **`+77.99`** (`n=74`) → **pierde en días de IBS bajo** (confirmando que lo tendencial puro choca con días de reversión!).

---

## 4. Diseño del "Generador basado en señal direccional" para EdgeLab

Para implementar la idea de Nico sin repetir los fallos del Mini-Builder (`F-MOTOR-MINI-BUILDER-INTRADIA-REFUTA`):
1. **Capa 1 — Señal direccional pre-validada (congelada, 0 perillas):** por ejemplo `IBS_prev < 0.20` (reversión), `ID04/ID59` (impulso macro 08:30), `ID51` (shock nocturno 6J), `ID01` (`GEX` Q1/Q5).
2. **Capa 2 — Menú chico de lentes técnicas coherentes con el mecanismo (máx. 4–5 lentes fijas, no 6.930 cruces):**
   - Para señales de **reversión** (`IBS`, `ID02`, `ID07`, `ID54`): `{entrada fija, espera 15m, dip límite -k ATR con penetración 1t, giro oscilador RSI/TWAP}`.
   - Para señales de **impulso/continuación** (`ID04`, `ID51`, `ID55`, `ID59`): `{entrada fija, ruptura de rango corto, EMA/VWAP a favor, trailing ATR}`.
3. **Capa 3 — Placebo obligatorio contra la propia señal fija (`M0`):** una lente técnica sólo se aprueba si mejora `Sharpe` o `Ret/MDD` **contra entrar fijo en `M0`** (corregido por BH sobre las 4–5 lentes) y **mejora `P(cobro <= 12m)` en `python -m edgelab cuenta`** (`LucidFlex 50K/150K`) antes de abrir `REP`.
