Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Cruce CBOE Vol Surface × `H1 IBS por sesión CME` (DESC) + AddOn NT8 No-Equity

> [!NOTE]
> Aislamiento respetado: **cero escrituras** en `E:\EdgeLab-rev1206` (sesión activa de Claude). Análisis ejecutado **estrictamente en `DESC`** (`blq == "DESC"`, `2006-02-08 .. 2026-07-30`, `144` meses, `1.787` tramos, `1.119` operaciones), sin tocar `REP`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`.

---

## 1. Cruce CBOE Vol Surface × `H1` (`ES, NQ, YM, RTY`, rezago estricto K61)

Script: [cruzar_vol_surface_ibs_sesion_desc.py](cruzar_vol_surface_ibs_sesion_desc.py)  
JSON completo: [cruce_vol_surface_ibs_sesion_desc.json](cruce_vol_surface_ibs_sesion_desc.json)

### 1.1 Diagnóstico directo: ¿dónde gana `H1` en `DESC`?

| Régimen (rezago K61, `cboe_fecha < fecha`) | Cobertura | `n` en estrés | `R/tramo` en estrés | `MAE p5` en estrés | `n` fuera | `R/tramo` fuera | `MAE p5` fuera |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ratio_vix_3m > 1.00` (backwardation) | `1561/1787` | `224` | **`+0.2275`** | `-1.88 ATR` | `1337` | `+0.0664` | `-1.47 ATR` |
| `ratio_9d_vix > 1.05` (pánico corto plazo) | `1425/1787` | `326` | **`+0.2167`** | `-1.95 ATR` | `1099` | `+0.0546` | `-1.47 ATR` |
| `VVIX > 110` (estrés vol-of-vol) | `1775/1787` | `528` | **`+0.1500`** | `-1.65 ATR` | `1247` | `+0.0733` | `-1.45 ATR` |
| `SKEW > 140` (cola cara sin pánico spot) | `1787/1787` | `405` | `+0.0538` | `-1.66 ATR` | `1382` | **`+0.1119`** | `-1.48 ATR` |
| `ratio_vix_3m > 1.00 OR VVIX > 110` | `1561/1787` | `579` | `+0.1241` | `-1.67 ATR` | `1020` | `+0.0725` | `-1.40 ATR` |

### 1.2 Impacto de Veto duro (`0x`) vs Escalado defensivo (`0.5x`) en todo `DESC`

| Variante | `n` activos | `R/tramo` | Sharpe mensual | `p` mensual | MDD canasta | `Ret/MDD` | Peor día canasta `R` | Peor día `MAE` | `MAE p5` tramo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`BASELINE`** | `1787 (100%)` | `+0.0987` | **`1.198`** `[0.73, 1.70]` | `0.0000` | `5.42 R` | **`8.13`** | `-2.472 R` | `-2.718 ATR` | `-1.51 ATR` |
| `VETO_0x (ratio_vix_3m > 1.00)` | `1563 (87.5%)` | `+0.0803` | `0.928` | `0.0004` | `5.13 R` | `6.12` | **`-1.725 R`** | **`-2.272 ATR`** | `-1.46 ATR` |
| **`HALF_0.5x (ratio_vix_3m > 1.00)`** | `1787 (100%)` | `+0.0845` | **`1.115`** `[0.62, 1.65]` | `0.0000` | **`4.82 R`** | **`7.82`** | **`-1.725 R`** | **`-2.272 ATR`** | `-1.41 ATR` |
| `VETO_0x (ratio_9d_vix > 1.05)` | `1461 (81.8%)` | `+0.0724` | `0.841` | `0.0017` | `6.17 R` | `4.29` | `-1.725 R` | `-2.272 ATR` | `-1.43 ATR` |
| `HALF_0.5x (ratio_9d_vix > 1.05)` | `1787 (100%)` | `+0.0790` | `1.101` | `0.0000` | `5.14 R` | `6.86` | `-1.725 R` | `-2.272 ATR` | `-1.38 ATR` |
| `VETO_0x (VVIX > 110)` | `1259 (70.5%)` | `+0.0772` | `0.753` | `0.0042` | `7.08 R` | `3.43` | `-1.725 R` | `-2.272 ATR` | `-1.45 ATR` |
| `HALF_0.5x (VVIX > 110)` | `1787 (100%)` | `+0.0766` | `1.064` | `0.0001` | `5.42 R` | `6.31` | `-1.725 R` | `-2.272 ATR` | `-1.33 ATR` |
| `VETO_0x (SKEW > 140)` | `1382 (77.3%)` | `+0.1119` | `1.126` | `0.0000` | `5.42 R` | `7.13` | `-2.472 R` | `-2.718 ATR` | `-1.48 ATR` |
| **`HALF_0.5x (ratio_vix_3m > 1.00 OR VVIX > 110)`** | `1787 (100%)` | `+0.0786` | **`1.127`** | `0.0001` | **`4.82 R`** | `7.28` | **`-1.725 R`** | **`-2.272 ATR`** | **`-1.28 ATR`** |

> [!IMPORTANT]
> **Hallazgo clave:**
> 1. **Vetar estrés (`0x`) es contraproducente** en `H1`: en backwardation (`ratio_vix_3m > 1.00`) o pánico corto (`ratio_9d_vix > 1.05`), el retorno por tramo es **3.4x–4.0x mayor** (`+0.228 R` y `+0.217 R` vs `+0.066 R` y `+0.055 R`). Ningún filtro sube el Sharpe respecto a `BASELINE (1.198)` (en submuestra común `2011+` de `1425` tramos pasa exactamente lo mismo: baseline `Sh=1.097` vs vetos `0.603–0.985`).
> 2. **Sí funciona como control de riesgo diario para prop firms (`0.5x`):** `HALF_0.5x (ratio_vix_3m > 1.00)` reduce el **peor día conjunto** de `-2.472 R` a **`-1.725 R`** (`-30%`) y el **MDD** de `5.42 R` a **`4.82 R`**, reteniendo Sharpe **`1.115`** y `Ret/MDD 7.82`.

---

## 2. AddOn NT8 creado: `EdgeLabSpreadNoEquity.cs`

Archivo independiente (sin tocar [EdgeLabTickHistory.cs](file:///C:/Users/Usuario/Documents/NinjaTrader 8/bin/Custom/AddOns/EdgeLabTickHistory.cs)):  
[EdgeLabSpreadNoEquity.cs](file:///C:/Users/Usuario/Documents/NinjaTrader 8/bin/Custom/AddOns/EdgeLabSpreadNoEquity.cs)

- **Menú en NT8 Control Center:** `Tools` -> **`EdgeLab Spread No-Equity (ZN/ZB/SI/HG/CL/NG)`**
- **Valores precargados listos para descargar:**
  - Contratos: `ZN 09-26;ZB 09-26;SI 09-26;HG 09-26;CL 09-26;NG 09-26`
  - Desde: `2026-07-27`
  - Hasta: `2026-08-18` *(ventana simultánea líquida de los 6 vencimientos `09-26` según el calendario `roll_nt8.py`, estrictamente `< 2026-10-01`)*
  - Carpeta de salida: `E:\DatosNT8\spread_no_equity`
  - Seguridad anti-fuga: frontera fail-closed `HoldoutStart = 2026-10-01` y bloqueo de escritura en `C:`.
- **Formato de salida:** idéntico a `EdgeLabTickHistory` (`<root>\<CONTRATO>\<yyyyMMdd>.Last.utc.txt` + `manifest.jsonl`), además de imprimir en vivo `spread_med` (en puntos y ticks) y `p90` en la ventana del AddOn.

### Cómo correrlo en NT8 (3 pasos)
1. Abrir **NinjaTrader 8** -> `New` -> `NinjaScript Editor` -> clic en **Compile** (`F5`) para compilar el nuevo `.cs` (si `Tools` ya tenía otros AddOns, aparece sin errores).
2. Verificar **una sola conexión histórica activa** en `Connections`.
3. Ir a `Tools` -> **`EdgeLab Spread No-Equity (ZN/ZB/SI/HG/CL/NG)`** -> opcionalmente hacer clic en **Probar** primero (1 día por semana sin escribir) y luego **Descargar**.
