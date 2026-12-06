# Anatomía SQX (`2003–2011`), Auditoría AlgoCloud (`233` bloques) y Blueprint Mini-Builder / MetaSimu (2026-12-05)

Estado: DIAGNÓSTICO Y DISEÑO — sin lectura de `REP` (`2012+`) ni pruebas nuevas contadas.  
Fuentes: `7.400` archivos `.sqx` de `MOTOR_BUILDER` (`EURUSD`: 200 reales vs 4.000 nulos; `USDJPY`: 200 reales vs 3.000 nulos; sólo estructura `2003–2011`), `C:\StrategyQuantX145\user\extend\AlgoCloud Building Blocks\{CustomBlocksImport,RandomGroupsImport}.xml`, `MNQ_RTH_Gap_ATR_Template.sqx`, `config/mini_builder/catalogo_bloques_v{2,3}.json`.

---

## 1. Anatomía diferencial de SQX `BUILDER_V2` (`REAL` vs `NULOS`, `2003–2011`, cero lectura de `REP`)

- **Causalidad:** `d1_shift0 = 0` en las `7.400` estrategias (reales y nulas). `100%` órdenes `STOP` simétricas.
- **Salidas:** en `USDJPY` real, SQX duplica la preferencia por `TP_AMPLIO` (`54,5%` vs `27,5%` en nulos) a costa de `EOD_TIME` (`23,5%` vs `40,9%`). En `EURUSD` se reparten `EOD_TIME 40,5%`, `TRAILING 30,0%`, `TP_AMPLIO 29,5%`.

### Indicadores consistentes en ambos símbolos (`REAL` vs `NULOS`)

| Bloque | `EURUSD` Real vs Nulo (Lift) | `USDJPY` Real vs Nulo (Lift) | Lectura |
|---|---|---|---|
| `BREAKOUT_HL` | `33,5%` vs `12,0%` (**2,80×**) | `22,5%` vs `18,1%` (**1,25×**) | Enriquecido en 2/2 |
| `BB_BAND` | `53,0%` vs `31,6%` (**1,68×**) | `42,5%` vs `37,4%` (**1,14×**) | Enriquecido en 2/2 |
| `MACD` | `25,0%` vs `19,9%` (**1,25×**) | `21,0%` vs `14,6%` (**1,44×**) | Enriquecido en 2/2 |
| Volatilidad (`ATR` / `RANGE_EXP`) | `ATR 68,5%` vs `32,0%` (**2,14×**) | `RANGE_EXP 35,0%` vs `16,5%` (**2,13×**) | Expansión de vol/rango en 2/2 |
| `MA_TREND` | `3,0%` vs `23,5%` (**0,13×**) | `18,5%` vs `24,4%` (**0,76×**) | Rechazado en 2/2 (domina en nulos) |
| `OSC_RSI` | `0,0%` vs `1,0%` (**0,00×**) | `1,0%` vs `2,6%` (**0,39×**) | Rechazado en 2/2 |
| `PSAR` | `4,0%` vs `7,1%` (**0,56×**) | `9,5%` vs `14,5%` (**0,66×**) | Rechazado en 2/2 |
| `PRECIO_PURO` | `0,0%` vs `4,3%` (**0,00×**) | `0,5%` vs `5,8%` (**0,09×**) | Rechazado en 2/2 |

### Firmas combinadas con mayor enriquecimiento (`REAL` vs `NULOS`)
- **`EURUSD`:**
  - `STOP | ATR + BB_BAND + BREAKOUT_HL | TP_AMPLIO`: **lift `140,0×`** (`7,0%` vs `0,1%`, `n=14`)
  - `STOP | ATR + BREAKOUT_HL + MACD | TP_AMPLIO`: **lift `70,0×`** (`n=7`)
  - `STOP | ATR + BREAKOUT_HL + KC_CHANNEL | TRAILING`: **lift `40,0×`** (`n=6`)
- **`USDJPY`:**
  - `STOP | BREAKOUT_HL + RANGE_EXP | TP_AMPLIO`: **lift `20,25×`** (`13,5%` vs `0,7%`, `n=27`)
  - `STOP | BB_BAND + MACD | TP_AMPLIO`: **lift `12,0×`** (`6,0%` vs `0,5%`, `n=12`)
  - `STOP | BREAKOUT_HL + RANGE_EXP | TRAILING`: **lift `6,56×`** (`n=7`)

**Conclusión estructural:** sobre datos reales (`2003–2011`), SQX converge a **rupturas con orden `STOP` (`BREAKOUT_HL` + `BB_BAND`/`KC_CHANNEL` + expansión de volatilidad/rango + `MACD`) con `TP_AMPLIO` o `TRAILING`**, y descarta cruces de medias (`MA_TREND`) y osciladores simples (`RSI`, `PSAR`), que son lo que elige sobre ruido.

---

## 2. Auditoría de `AlgoCloud Building Blocks` (`233` bloques + `43` grupos) y `MNQ_RTH_Gap_ATR_Template.sqx`

- **Causalidad verificada:** en `CustomBlocksImport.xml`, `591/591` referencias a `Shift` están en `1` (`0` bloques con `Shift=0`). En `MNQ_RTH_Gap_ATR_Template.sqx`, `0` referencias a `Shift=0`.
- **Tipo de arquitectura (`strategyType="AWCloud"`):** el paquete está diseñado para **AlgoCloud (portafolios diarios de acciones/ETFs cross-sectional)**, no para intradía FX/Futuros directo sin adaptación.
- **Qué sirve y qué descartar según las leyes empíricas de EdgeLab:**
  - **Alto valor (rescatables para Mini-Builder / MetaSimu / SQX futuro):**
    - `ORDERS` (`24` bloques: `12` `Price level` + `12` `Value` en `ORDERS STOP` / `ORDERS LIMIT`): niveles `Breakout High/Low`, `High + ATR`, `Low - ATR`, `Close ± Offset`, `BB Upper/Lower`, `KC Upper/Lower`. **Alineado 100% con lo que SQX enriquece en `REAL` vs `NULOS`.**
    - `SCORES` (`22` bloques: `Score ROC`, `Neg RSI`, `Rel Strength`, `LinReg Slope`, `ADX`, `Aroon`, `TRIX`, `CCI`): directamente aplicables a **ranking cross-sectional** en `MetaSimu` / ETFs / Cripto.
    - `ENTRY_BO` (`6`) y `ENTRY_VOL` (`5`): `Keltner BO`, `Inside Bar BO`, `NR7 Breakout`, `WR7`, `ATR Expanding`.
    - `FILTER_SEAS` (`4`) y `FILTER_VOL` (`4`): `Seasonal Nov-Apr`, `Turn of Month`, `ATR Ratio`, `Bench VIX Proxy` (auditar `Subchart` antes de usar `FILTER_BENCH`, `15` bloques).
    - `MNQ_RTH_Gap_ATR_Template.sqx`: plantilla con `EnterAtStop` + `SignalTimeRangeFrom/To` + `ExitAtEndOfDay` (`EODExitTime`) + `StopLoss` + `TrailingStop` + `RealisticGapsHandling` — cumple `F-LUCID-SIN-OVERNIGHT` para props de futuros.
  - **Descartar o restringir por evidencia previa:**
    - `EXIT_TREND` (`21`), `EXIT_MOM` (`14`), `EXIT_CDL` (`12`): salidas técnicas por indicador/vela que en EdgeLab regalan ganancia (`F-SALIDA-TECNICA-REGALA-LA-GANANCIA`). Sólo rescatar `Chandelier` (trailing ATR) y `EXIT_MR` (`18`, ej. `RSI OB`) estrictamente para entradas de reversión.
    - `ENTRY_CDL` (`18` patrones de velas genéricos): baja relación señal/ruido en H1/M1; no priorizar.

---

## 3. Blueprint de próximos pasos (sin contaminar `MOTOR_BUILDER` `REP`)

### A. Mini-Builder de Kaggle v3.1 / v4 (`fase2_cpu_numba.py` + `catalogo_bloques_v3.json`)
Hoy ni `v2` ni `v3` tienen órdenes `STOP` (todo entra a mercado en `open[t+1]`). Mejoras propuestas con pre-registro propio:
1. **Agregar ejecución por orden `STOP` intrabarra** en `fase2_cpu_numba.py` (`entrada = max(open[t+1], nivel_stop)` en largos si `high[t+1] >= nivel_stop`, análogo en cortos; respeta K28/K40 y brechas).
2. **Niveles `STOP` tomados de SQX + AlgoCloud `ORDERS STOP`:** `Breakout High/Low (N)`, `High + k·ATR / Low - k·ATR`, `BB Upper/Lower`, `KC Upper/Lower`, combinados con contexto de expansión (`ATR` / `RANGE_EXP` / `NR7`) y salidas `SAL_SL_TP_ATR_DIR` (TP amplio) y `SAL_TRAILING_ATR_DIR`.
3. **Correr el catálogo v3 nativo** (`GAT_IBS_DIARIO_LONG`, `GAT_TOM_VENTANA_LONG`, `SAL_N_SESIONES`, sin cortos de tendencia en índices alcistas).
4. **Reemplazar selección por `t` crudo** por **estabilidad por sub-períodos/años + filtro contra nulos internos**, corrigiendo la falla de `MOTOR_MINI_BUILDER_INTRADIA`.

### B. `MetaSimu V3-T` en Futuros D1 puro (sin H1)
- Repetir `METASIMU_FUTUROS` eliminando el pool H1 (que tenía Sharpe mediano `-0,61` a `-2,52` por fricción) y dejando sólo **D1 con roll ajustado (K68)** + primas con ventaja propia (Carril 2 en índices, `TSMOM` semanal en metales/energía, fin de mes en `ZN/ZF`, `IBS` diario nativo) + opción de incorporar ranking cross-sectional (`SCORES` de AlgoCloud) en una fase posterior.

### C. Cierre limpio de `MOTOR_BUILDER` (SQX)
- Mantener **cero lectura de `REP` (`2012+`)** hasta completar `USDJPY` (`21/21`) y `XAUUSD` (`21/21`).
- Agregar adenda corta en [PREREGISTRO.md](PREREGISTRO.md) documentando la baja de `NQ_M1_dukas` (sin datos pre-2012) y la composición `b1..b5 + s6..s20` de `EURUSD` antes de ejecutar la lectura única Fisher.
