# Auditoría Profunda de los `233` Bloques AlgoCloud (2026-12-06)

Fuente inspeccionada: `C:\StrategyQuantX145\user\extend\AlgoCloud Building Blocks` (`233` bloques en `CustomBlocksImport.xml`, `43` grupos en `RandomGroupsImport.xml`).

> **Hallazgo crítico de causalidad (`Shift=0` en `98/233` bloques):** AlgoCloud (`strategyType="AWCloud"`) mezcla `Close[0]/High[0]/Low[0]` con indicadores en `Shift=1` porque asume ejecución diaria EOD (cierre→siguiente apertura). **Regla obligatoria EdgeLab:** importar estos bloques en SQX intrabarra sin normalizar `Shift=0 → Shift=1` introduce look-ahead; toda traducción a Python/EdgeLab (`Cripto` o `MetaSimu`) fuerza desplazamiento estricto `t-1`.

## 1. Veredicto Honesto por Tier y Categoría

| Categoría | Cantidad | Tier EdgeLab | Diagnóstico de expectativa real |
| :--- | :---: | :--- | :--- |
| `ENTRY_BO` | `6` | `TIER_1_EXPLOTAR` | Rupturas de rango/canal (Keltner, Donchian, InsideBar) alineadas con motor STOP K40. |
| `ENTRY_CDL` | `18` | `TIER_3_DESCARTAR` | Patrones de vela discreta (18 bloques): sobreajustan ruido intrabarra sin prima estructural. |
| `ENTRY_MOM` | `18` | `TIER_2_SEGUIMIENTO` | Condiciones binarias de momentum (LinRegSlope, 52wHigh, ROC accel); versiones continuas ya viven en SCORES. |
| `ENTRY_MR` | `27` | `TIER_3_DESCARTAR_PARCIAL` | Mean reversion de corto plazo: frágil a selección adversa pasiva salvo como factor rank (-RSI2) en universo líquido. |
| `ENTRY_PB` | `4` | `TIER_3_PRECAUCION` | Pullbacks limitados; útiles sólo dentro de tendencia y evitando fills limit pasivos ciegos. |
| `ENTRY_TF` | `20` | `TIER_2_SEGUIMIENTO` | Seguimiento de tendencia clásico D1 (SAR, Aroon, TRIX, HH+HL); menor densidad STOP que ENTRY_BO. |
| `ENTRY_VOL` | `5` | `TIER_1_EXPLOTAR` | Compresión/expansión de volatilidad (NR7, WR7, ATR Expanding) con alta asimetría de colas. |
| `EXIT_CDL` | `12` | `TIER_3_DESCARTAR` | Salidas por patrón de vela (12 bloques): ruido puro en H1/D1. |
| `EXIT_MOM` | `14` | `TIER_3_DESCARTAR` | Salidas discretas de momentum: cortan ganadores prematuramente en sistemas breakout/trend. |
| `EXIT_MR` | `18` | `TIER_3_DESCARTAR` | Salidas MR (18 bloques): redundantes fuera de sistemas MR puros. |
| `EXIT_TREND` | `21` | `TIER_3_DESCARTAR` | Salidas discretas por cruce de indicador; inferiores a trailing/TP amplio STOP en SQX y MetaSimu. |
| `EXIT_VOL` | `2` | `TIER_3_DESCARTAR` | Clímax de volumen como salida discreta; requiere calibración por instrumento. |
| `FILTER_SEAS` | `4` | `TIER_2_FILTRO_REGIMEN` | Turn of Month (ya validado en MetaSimu V3-T TOM); Nov-Apr / DoW son específicos de equities. |
| `FILTER_STOCK` | `4` | `TIER_3_DESCARTAR` | Supuestos específicos de equities/AWCloud (Min Price $5, Volume > Avg stock). |
| `FILTER_TREND` | `10` | `TIER_2_FILTRO_REGIMEN` | Filtros EMA/KAMA/ADX útiles en niveles altos o cruzando contra benchmark. |
| `FILTER_VOL` | `4` | `TIER_2_FILTRO_REGIMEN` | Filtros NATR / ATR/Close útiles como gates causales de volatilidad/squeeze. |
| `ORDERS` | `24` | `TIER_1_EXPLOTAR_PARCIAL` | Usar solo ORDERS STOP (KC/BB/High+ATR/Breakout) en futuros/FX; descartar ORDERS LIMIT por F-SELECCION-ADVERSA-PASIVA. |
| `SCORES` | `22` | `TIER_1_EXPLOTAR` | Rankings cross-sectional (Shift=1) ideales para Cripto PIT / rotación multi-activo. |

## 2. Tier 1 — Bloques de Mayor Expectativa y Fórmula Exacta

### A. `SCORES (22)` — Factores continuos cross-sectional
Todos operan como valores continuos comparables entre activos (`Shift=1`). Mapeo directo a Cripto PIT (`226` monedas) / ETFs / Futuros:

| Bloque (`SCORES`) | Fórmula XML exacta | Parámetros default | Arquetipo / Comentario |
| :--- | :--- | :--- | :--- |
| **`lc Score ROC`** | `ROC(50)` | `#Int2#=50` | lc Score ROC |
| **`lc Score Neg RSI`** | `(0 - RSI(2))` | `#Int2#=2` | lc Score Neg RSI |
| **`lc Score RSI`** | `RSI(14)` | `#Int2#=14` | lc Score RSI |
| **`lc Score ADX`** | `ADX(14)` | `#Int2#=14` | lc Score ADX |
| **`lc Score Aroon Osc`** | `AROONOSC(25)` | `#Int2#=25` | lc Score Aroon Osc |
| **`lc Score TRIX`** | `TRIX(15)` | `#Int2#=15` | lc Score TRIX |
| **`lc Score CCI`** | `CCI(20)` | `#Int2#=20` | lc Score CCI |
| **`lc Score LinReg Slope`** | `LINEARREG_SLOPE(90)` | `#Int2#=90` | lc Score LinReg Slope |
| **`lc Score Composite Mom`** | `((ROC(10) + (ROC(20) + ROC(50))) / 3)` | `-` | lc Score Composite Mom |
| **`lc Score MFI`** | `MFI(14)` | `#Int2#=14` | lc Score MFI |
| **`lc Score PPO`** | `PPO(12,26)` | `-` | lc Score PPO |
| **`lc Score 52w Proximity`** | `(Close[s0] / MAX(252))` | `-` | lc Score 52w Proximity |
| **`lc Score Neg NATR`** | `(0 - NATR(20))` | `#Int2#=20` | lc Score Neg NATR |
| **`lc Score Neg WillR`** | `(0 - WILLR(14))` | `#Int2#=14` | lc Score Neg WillR |
| **`lc Score Vol Surge`** | `(Volume[s0] / SMA(20))` | `-` | lc Score Vol Surge |
| **`lc Score Price Position`** | `((Close[s0] - MIN(20)) / (MAX(20) - MIN(20)))` | `#Int2#=20` | Position within N-day close range (1 = at high, 0 = at low) |
| **`lc Score ATR-Norm Mom`** | `(ROC(20) / NATR(14))` | `#Int2#=20` | ROC(N) / NATR(14) — momentum per unit of volatility |
| **`lc Score Dist From MA`** | `((SMA(50) - Close[s0]) / SMA(50))` | `#Int2#=50` | (SMA(N) - Close) / SMA(N) — stretch below MA (MR/pullback ranking) |
| **`lc Score Neg Z-Score`** | `(0 - ((Close[s0] - SMA(30)) / STDDEV(30)))` | `#Int2#=30` | -(Close - SMA(N)) / STDDEV(N) — oversold z-score ranking |
| **`lc Score Neg StochRSI`** | `(0 - STOCHRSI(14))` | `-` | -STOCHRSI(14) — oversold StochRSI ranking |
| **`lc Score Rel Strength`** | `(ROC(20) - ROC(20,C1))` | `#Chart2#=1, #Int2#=20` | ROC(Stock,N) - ROC(Benchmark,N) — relative strength ranking |
| **`lc Score JT 12-1`** | `(ROC(252) - ROC(21))` | `-` | ROC(252) - ROC(21) -- 12-month momentum minus 1-month reversal |

### B. `ENTRY_BO (6)` + `ENTRY_VOL (5)` + `ORDERS STOP (10)` — Ruptura estructural

| Categoría | Bloque | Fórmula XML exacta |
| :--- | :--- | :--- |
| `ENTRY_BO` | **`lc Breakout High`** | `((Close[s0] > MAX(20)))` |
| `ENTRY_BO` | **`lc Breakout Low`** | `((Close[s0] < MIN(20)))` |
| `ENTRY_BO` | **`lc Keltner BO Long`** | `((Close[s0] > (EMA(20) + (1.5 * ATR(20)))))` |
| `ENTRY_BO` | **`lc Keltner BO Short`** | `((Close[s0] < (EMA(20) - (1.5 * ATR(20)))))` |
| `ENTRY_BO` | **`lc Inside Bar BO Long`** | `((High[s1] < High[s2]) ; (Low[s1] > Low[s2]) ; (Close[s0] > High[s1]))` |
| `ENTRY_BO` | **`lc Inside Bar BO Short`** | `((High[s1] < High[s2]) ; (Low[s1] > Low[s2]) ; (Close[s0] < Low[s1]))` |
| `ENTRY_VOL` | **`lc ATR Expanding`** | `((ATR(14) > ATR(14)[s2]))` |
| `ENTRY_VOL` | **`lc NR7 Breakout Long`** | `(((High[s0] - Low[s0]) < (High[s1] - Low[s1])) ; ((High[s0] - Low[s0]) < (High[s2] - Low[s2])) ; ((High[s0] - Low[s0]) < (High[s3] - Low[s3])) ; ((High[s0] - Low[s0]) < (High[s4] - Low[s4])) ; ((High[s0] - Low[s0]) < (High[s5] - Low[s5])) ; ((High[s0] - Low[s0]) < (High[s6] - Low[s6])))` |
| `ENTRY_VOL` | **`lc NR7 Breakout Short`** | `(((High[s0] - Low[s0]) < (High[s1] - Low[s1])) ; ((High[s0] - Low[s0]) < (High[s2] - Low[s2])) ; ((High[s0] - Low[s0]) < (High[s3] - Low[s3])) ; ((High[s0] - Low[s0]) < (High[s4] - Low[s4])) ; ((High[s0] - Low[s0]) < (High[s5] - Low[s5])) ; ((High[s0] - Low[s0]) < (High[s6] - Low[s6])))` |
| `ENTRY_VOL` | **`lc WR7 Long`** | `(((High[s0] - Low[s0]) > (High[s1] - Low[s1])) ; ((High[s0] - Low[s0]) > (High[s2] - Low[s2])) ; ((High[s0] - Low[s0]) > (High[s3] - Low[s3])) ; ((High[s0] - Low[s0]) > (High[s4] - Low[s4])) ; ((High[s0] - Low[s0]) > (High[s5] - Low[s5])) ; ((High[s0] - Low[s0]) > (High[s6] - Low[s6])) ; (Close[s0] > Open[s0]))` |
| `ENTRY_VOL` | **`lc WR7 Short`** | `(((High[s0] - Low[s0]) > (High[s1] - Low[s1])) ; ((High[s0] - Low[s0]) > (High[s2] - Low[s2])) ; ((High[s0] - Low[s0]) > (High[s3] - Low[s3])) ; ((High[s0] - Low[s0]) > (High[s4] - Low[s4])) ; ((High[s0] - Low[s0]) > (High[s5] - Low[s5])) ; ((High[s0] - Low[s0]) > (High[s6] - Low[s6])) ; (Close[s0] < Open[s0]))` |
| `ORDERS` | **`lc Order Breakout High`** | `MAX(20)` |
| `ORDERS` | **`lc Order High + ATR`** | `(High[s0] + (0.5 * ATR(14)))` |
| `ORDERS` | **`lc Order Close + Offset`** | `(Close[s0] * 1.03)` |
| `ORDERS` | **`lc Order BB Upper`** | `(SMA(20) + (1.5 * STDDEV(20)))` |
| `ORDERS` | **`lc Order KC Upper`** | `(EMA(20) + (1.0 * ATR(20)))` |

## 3. Tier 2 y Tier 3 — Qué conservar como filtro y qué descartar

- **Conservar como filtros causales (`TIER_2`):** `FILTER_VOL (4)` (`ATR/Close`, `NATR` como gate de volatilidad/squeeze), `lc Turn of Month` (`FILTER_SEAS`, mecanismo ya confirmado en MetaSimu V3-T `TOM`), y `FILTER_TREND (10)` sólo para desactivar shorts contra tendencia secular o cruzar contra benchmark BTC/SPY.
- **Descartar (`TIER_3`, ~145/233 bloques):** `EXIT_TREND (21)`, `EXIT_MOM (14)`, `EXIT_MR (18)`, `EXIT_CDL (12)` (`65` salidas por indicador/vela que mutilan la asimetría derecha de breakouts), `ENTRY_CDL (18)` (velas discretas), `FILTER_STOCK (4)` (precio mínimo / volumen de acciones US) y la combinación `ENTRY_MR + ORDERS LIMIT` en ejecuciones pasivas por selección adversa (`F-SELECCION-ADVERSA-PASIVA`, `CM-FILLS-PASIVOS`).

**Aporte al referente:** separa quirúrgicamente los ~`35–40` bloques útiles (`SCORES` continuos, `ENTRY_BO`, `ENTRY_VOL`, `ORDERS STOP` y filtros `NATR`/`TOM`) del ~`80%` restante del paquete `AlgoCloud` que replica supuestos de acciones US, velas discretas o órdenes límite vulnerables a selección adversa.
