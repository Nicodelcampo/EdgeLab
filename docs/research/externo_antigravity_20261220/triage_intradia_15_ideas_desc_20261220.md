Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Triage intradia prop (15 ideas restantes sin medir) — SOLO DESC (2026-12-20)

> [!IMPORTANT]
> **Veredicto global: `0 / 15` pasan la puerta `DESC`.** Sumado a las `11` campañas intradia ya cerradas por Claude el `2026-12-17` (`0 / 11` aptas en `2022–2026`), las **26 ideas intradia basadas en barras OHLC M1** de los Lotes 1, 2 y 3 quedan completamente agotadas **sin gastar ni una sola lectura de `REP` ni `HOLDOUT`**.
>
> **Protocolo estricto:** 100 % `bloques=("DESC",)` via `edgelab.sdk.datos.sesiones_y_velas_nt8` (`< 2026-10-01`), exclusion `K68` de sesiones con empalme en activo operado y senal, lag causal `K61` en bloques contiguos (`S.bid`), costos reales medidos (`MES/MNQ/MYM/M2K`, `MCL`, `MGC`, `SI`, `HG`, `ZN`, `ZB`, `6E`, `6B`), y **cero escrituras** en `E:\EdgeLab-rev1206` ni worktrees de Astra.

---

## 1. Tabla maestra consolidada (15 ideas intradia SOLO DESC)

Todas las cifras en **R por operacion** (`1 R = distancia al stop` en puntos), con costos `base` reales medidos y grilla completa de meses calendario `DESC` (meses sin senal = `0.0`). Puerta `DESC`: `neto_R > 0`, `t_mensual >= 1.5`, `p <= 0.05` y `bruto 2022–2026 >= 2x costo` con `n >= 20`.

| ID | Activos / Ventana NY | Ops (`ops/m`) | Bruto R | Costo R | Neto R | `t` mes (`p`) | `2022–2026` (`n`, bruto, ratio) | Veredicto `DESC` |
|---|---|---:|---:|---:|---:|---:|---|---|
| **`ID02`** Globex inventory unwind | ES/NQ/YM/RTY `09:35–15:55` | 343 (`3.1`) | -0.0339 | 0.0218 | **-0.0557** | -1.37 (`0.914`) | `n=113`, `+0.0468` (`4.9x`) | **NO_PASA** (inestable: `-0.135` en `15–21`) |
| **`ID03`** CL post-EIA drift | CL mie `10:46–15:55` | 75 (`0.7`) | +0.0268 | 0.0245 | **+0.0023** | +0.06 (`0.464`) | `n=5`, `+0.0241` (`1.2x`) | **NO_PASA** (sin frecuencia ni neto) |
| **`ID06`** Globex contango carry | ES/NQ/YM/RTY `18:05–09:25` | 3114 (`25.9`) | +0.0074 | 0.0214 | **-0.0140** | -3.17 (`0.999`) | `n=734`, `+0.0033` (`0.4x`) | **NO_PASA** (peor que noches fuera del filtro) |
| **`ID07`** FX post-WMR fixing | 6E/6B `16:05 LON–15:55 NY` | 387 (`2.7`) | -0.0064 | 0.0241 | **-0.0305** | -2.10 (`0.981`) | `n=80`, `+0.0521` (`1.8x`) | **NO_PASA** (bruto negativo historico) |
| **`ID26`** Dispersion NQ-RTY 1 pata | NQ/RTY `10:35–15:55` | 28 (`0.5`) | +0.0468 | 0.0102 | **+0.0365** | +0.59 (`0.268`) | `n=17`, `+0.1485` (`17.3x`) | **NO_PASA** (`n=28` en 19 anos, inviable) |
| **`ID27`** CL reafirmacion pit open | CL `09:05–14:30` | 151 (`1.2`) | +0.0034 | 0.0180 | **-0.0146** | -0.51 (`0.705`) | `n=41`, `+0.0477` (`3.4x`) | **NO_PASA** (bruto ~0; sin mie `-0.0086`) |
| **`ID28`** Bonos alivio post-13:00 | ZN/ZB `13:05–15:55` | 481 (`3.4`) | -0.0283 | 0.0848 | **-0.1131** | -6.14 (`1.000`) | `n=122`, `-0.0417` (`-0.5x`) | **NO_PASA** (negativo en ZN y ZB) |
| **`ID29`** Shock 6E -> Commodities | GC/SI/HG/CL `08:35–14:30` | 733 (`5.7`) | +0.0184 | 0.0245 | **-0.0061** | -0.28 (`0.614`) | `n=204`, `+0.0300` (`1.9x`) | **NO_PASA** (no paga costo; rezagados `-0.0098`) |
| **`ID30`** Globex squeeze breakout | ES/NQ/RTY `10:00–15:55` | 733 (`5.2`) | -0.0666 | 0.1416 | **-0.2083** | -4.23 (`1.000`) | `n=179`, `+0.0286` (`0.6x`) | **NO_PASA** (peor que Globex amplio `-0.0756`) |
| **`ID31`** Lunes desarme coberturas | ES/NQ/YM/RTY lun `09:35–15:55` | 193 (`1.8`) | +0.0218 | 0.0200 | **+0.0017** | +0.05 (`0.482`) | `n=77`, `+0.0255` (`2.8x`) | **NO_PASA** (ruido puro `t=0.05`) |
| **`ID53`** Ruptura tras defensa fallida IB | ES/NQ/YM/RTY `10:35–15:55` | 355 (`2.5`) | +0.0517 | 0.1210 | **-0.0693** | -0.81 (`0.794`) | `n=99`, `-0.1092` (`-2.4x`) | **NO_PASA** (muere en `22–26` y stop chico) |
| **`ID54`** Fade tras dia ultra-limpio | ES/NQ/YM/RTY `09:35–15:55` | 1043 (`7.6`) | +0.0400 | 0.0228 | **+0.0172** | +1.01 (`0.151`) | `n=304`, `+0.0146` (`1.7x`) | **NO_PASA** (100% solapado con IBS; ver §2) |
| **`ID59`** FX 08:30 macro continuacion | 6E/6B `08:46–15:55` | 181 (`1.3`) | -0.0349 | 0.0249 | **-0.0598** | -1.37 (`0.912`) | `n=56`, `-0.0431` (`-1.4x`) | **NO_PASA** (bruto negativo, igual que ZN/ZB) |
| **`ID60`** CL desequilibrio AM -> settl. | CL `11:05–14:30` (sin mie) | 313 (`2.5`) | +0.0329 | 0.0228 | **+0.0101** | +0.57 (`0.269`) | `n=78`, `+0.0325` (`1.7x`) | **NO_PASA** (bruto debil `t=0.57`) |
| **`ID61`** GC Londres -> SI/HG 1 pata | SI/HG `09:05–14:30` | 98 (`0.8`) | -0.0202 | 0.0250 | **-0.0452** | -1.40 (`0.919`) | `n=24`, `-0.0209` (`-1.2x`) | **NO_PASA** (bruto negativo) |

---

## 2. Tres lecciones forenses que cierran pistas abiertas del repo

1. **`ID54` cierra la pista abierta de `F-SELECTIVIDAD-INVERSA` ("fade de días limpios"):**
   - Parecia el unico positivo moderado (`neto = +0.0172 R`, `t = +1.01`), pero al descomponerlo: **pata larga `n=485`, `neto = +0.0566 R`** vs **pata corta `n=558`, `neto = -0.0170 R`**; correlacion diaria **`+0.675` con `IBS_SES`** y `+0.552` con `FR_NQ`.
   - Al quitar los dias con `IBS_prev <= 0.20` (`ID54_SIN_IBS`), el neto colapsa a **`-0.0035 R`** (`2022–2026: -0.0342 R`). Era **100 % `IBS` disfrazado**.
2. **`ID06` cierra la pista abierta de `F-C2VZ-GLOBEX-HOLDOUT-A6` ("stop más ancho + contango calmo"):**
   - Aun ampliando el stop a `2.0 ATR` (`costo = 0.0214 R`), exigir contango calmo (`ratio_vix_3m < 0.90 & VVIX < 95 & c > SMA200`) **reduce el bruto a la mitad** respecto a las noches fuera del filtro (`+0.0074 R` vs `+0.0159 R` en `ID06_CTRL_OUTSIDE`) y da **`neto = -0.0140 R` (`t = -3.17`)**.
   - Mas importante aun: en `2022–2026`, comprar **todas** las noches Globex (`n=2558`) deja solo `+0.0026 R` brutos (`0.40x` del costo micro). La deriva nocturna incondicional dejo de cubrir friccion en micros.
3. **`ID53` cierra la pista abierta de `F-IB-MADONNA-NO-DEFIENDE` ("ruptura tras rechazo del IB"):**
   - Aunque supera al control de ruptura directa (`ID53_CTRL_DIRECT_BO`: `neto = -0.1482 R`), sufre dos golpes fatales: stop estrecho al punto medio (`costo = 0.121 R`) y reversion total en `2022–2026` (`bruto = -0.1092 R`).

---

## 3. Implicacion estrategica para el referente principal

Con **`0 / 26`** ideas intradia OHLC M1 viables entre Claude y Gemini en los 12 futuros liquidos con spread real medido:

1. **En intradia puro (`LucidFlex` / `Tradeify`), el espacio de reglas sobre velas M1 OHLC esta empiricamente agotado.** Seguir buscando reglas horarias/patrones M1 sobre los mismos precios tiene valor esperado negativo. El unico frente intradia realmente virgen es **microestructura de ticks / libro L2** (linea `relevo_intra.py` de Astra, migrando a los pares de alta frecuencia `NQ->YM`, `NQ->RTY`, `ZN->ZB`, `GC->SI` que identificamos en la auditoria sin objetivo).
2. **Donde SI hay evidencia positiva viva y terreno sin barrer (dandole el valor que corresponde al resto del referente):**
   - **Cripto market-neutral (`HyroTrader` / `Lighter` / capital propio):** `CRIPTO_COMBO` + `ID17` (ortogonal, corr `-0.118`) + `ID43` (`5/5` anos positivos en Bybit) ya elevaron `HYRO_UN_PASO vol15` a `P12 = 61.5%` en `DESC`; faltan auditar **`ID41` (reversion 28d-skip-7d)**, **`ID42` (Low Downside Beta BTC)** y **`ID45` (efecto loteria MAX3 4H)**, mas agregar vol-inversa/squeeze control y chequeo `1H` a la mezcla `COMBO + ID17 + ID43`.
   - **Swing Prop / Multi-Activo (`Darwinex Zero` / `FTMO Swing` / `IBKR`):** faltan barrer en `DESC` las 9 ideas limpias del Lote 2 (`ID34` ZN->GC/SI, `ID35` FX G10 canal vol-expansion, `ID36` Intl-6 XSMOM L2/S2 Dukascopy, `ID37` Commodities 15d TSMOM, `ID39` ZN/ZB adaptativo a corr ES-ZN, `ID40` DIX×GEX 5d, `ID48–ID50` ETFs macro/credito).

---

## 4. Trazabilidad local (scratch)

- Lote 11 ideas (`ID26–ID31`, `ID53`, `ID54`, `ID59–ID61`): [triage_intradia_11_ideas_desc.py](triage_intradia_11_ideas_desc.py) -> [triage_intradia_11_ideas_desc.json](triage_intradia_11_ideas_desc.json)
- Lote 4 ideas restantes (`ID02`, `ID03`, `ID06`, `ID07`): [triage_intradia_4_lote1_desc.py](triage_intradia_4_lote1_desc.py) -> [triage_intradia_4_lote1_desc.json](triage_intradia_4_lote1_desc.json)
