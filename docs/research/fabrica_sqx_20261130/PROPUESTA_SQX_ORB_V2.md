# Propuesta SQX ORB-V2 (2026-12-01) — Tanda Complementaria para Claude

Estado: LISTO PARA CORRER EN SQX LOCAL
Pre-registro hermano (Kaggle): [`docs/research/orb_v2_multiclase_20261201/PREREGISTRO.md`](../orb_v2_multiclase_20261201/PREREGISTRO.md)
Plan de corrida: [`PLAN_ORB_V2.csv`](PLAN_ORB_V2.csv) (48 estrategias, 5 familias `K01`–`K05`, 12 instrumentos EST+07)

---

## 1. Por qué esta tanda existe y qué corrige del historial ORB

Toda campaña ORB anterior falló por causas ya diagnosticadas en `FACTORES.jsonl`:
- `F-ORB5-BRUTO-ESTABLE` (`[NO_REPETIR]`): stop en la mecha opuesta de 5 minutos (`~3–10 pts`) producía `0,37–0,53 R` de fricción relativa y esperanza neta negativa incluso donde el bruto era positivo.
- `F-ORB-EMA20-NQ-STOP-OPUESTO` y `F-REELS-20261108` (`[NO_REPETIR]`): ORB desnudo o pullback M15 sin filtro ni ancla diaria (`-0,26 R` neto).
- `F-SALIDA-TECNICA-REGALA-LA-GANANCIA` y `F-PRERANGO-0812`: salidas técnicas tempranas devolvían la cola derecha de los días tendenciales; probar sólo índices de renta variable US (`rho = 0,871`) privaba de potencia estadística (`K49`).

**Diseño unificado con `ORB-V2-MC` (Kaggle):**
1. **Piso estructural de stop:** todas las familias `K01`–`K05` colocan `StopLoss` usando `ATR(20)` del gráfico `D1` cerrado (`Chart 1, Shift1`) con multiplicador `>= 0,70` (`0,75` en `K01/K02/K05`, `0,70` en `K03/K04`), garantizando fricción `<= 0,08 R` en todos los activos.
2. **Salida fija al cierre de la sesión nativa (sin TP temprano):** se captura la cola de tendencia hasta el cierre (`15:55 NY` EQ, `16:30 NY` metales/energía/FX).
3. **Aperturas nativas reales (en reloj de datos EST+07 = NY + 7h):**
   - **Índices US** (`NQ, ES, YM, RTY` -> `FUT_*_EST7`): apertura `09:30 NY` (`16:30`), evaluación +30m `10:00 NY` (`17:00`), cierre `15:55 NY` (`22:55`).
   - **Metales** (`GC, SI, HG` -> `XAUUSD_M1_dukas`, `XAGUSD_EST7`, `COPPERCMDUSD_EST7`): apertura `08:20 NY` (`15:20`), evaluación +30m `08:50 NY` (`15:50`), cierre `16:30 NY` (`23:30`).
   - **Energía** (`CL, NG` -> `LIGHTCMDUSD_EST7`, `GASCMDUSD_EST7`): apertura `09:00 NY` (`16:00`), evaluación +30m `09:30 NY` (`16:30`), cierre `16:30 NY` (`23:30`).
   - **Divisas Londres+NY** (`EURUSD, GBPUSD, USDJPY` -> `*_M1_dukas`): apertura `03:00 NY` (`10:00`), evaluación +30m `03:30 NY` (`10:30`), cierre `16:30 NY` (`23:30`). (En Fase 0, `USDJPY` falló `G2` arrancando recién a las `08:00 NY` y pasó desde `03:00 NY`).
4. **Cobertura exclusiva de SQX + réplica cross-engine:**
   - **4 activos ortogonales no incluidos en Kaggle `ORB-V2-MC`:** `SI` (Plata), `HG` (Cobre), `NG` (Gas Natural) y `GBPUSD` (Libra).
   - **8 réplicas cross-engine** contra Kaggle (`NQ, ES, YM, RTY, GC, CL, EURUSD, USDJPY`), usando futuros reales NT8 (`FUT_*_EST7`) para índices US.
   - **Fase 2 opcional (`ZB` / Bonos 30Y):** `USTBONDTRUSD` está en `tools/sqx_plantillas.py` en UTC sin sufijo `_EST7`; si se clona a `USTBONDTRUSD_EST7` (EST+07) como se hizo en Tanda 4, agregar `"ZB": "ZB_EST7"` en `CLAVE` y sumar filas a un `PLAN_ORB_V2_BONOS.csv`.

---

## 2. Las 5 familias (`K01`–`K05`, 48 estrategias)

| Familia | Arquetipo | Lógica causal (`Chart 1 D1 Shift1` + `Chart 0 M1 Shift0/Shift1`) | Parámetros | N inst |
| --- | --- | --- | --- | ---: |
| `K01` | `APERTURA` | Impulso +30m desde `Open` nativo `> u·ATR20_D1[1]` -> entra en dirección del impulso; `SL = 0,75·ATR20_D1[1]`; salida cierre | `u=0,20`, `stop=0,75` | 12 |
| `K02` | `APERTURA_VOL` | Mismo disparo de apertura +30m condicionado a compresión semanal `ATR5_D1[1] < comp·ATR20_D1[1]`; `SL = 0,75·ATR20_D1[1]` | `u=0,15`, `comp=0,85`, `stop=0,75` | 12 |
| `K03` | `RUPTURA` | Ruptura tipo Dual Thrust: primera vela M1 tras apertura (`open+1h .. cierre-2h`) con `Close[1] - Open_ses > ±k·ATR20_D1[1]`; `SL = 0,70·ATR20_D1[1]` | `k=0,60`, `stop=0,70` | 8 |
| `K04` | `APERTURA_GAP` | Alineación Gap diario causal (`Open_ses - Close_D1[1]`) + impulso +30m en la misma dirección (`>= g,u·ATR20_D1[1]`); `SL = 0,70·ATR20_D1[1]` | `g=0,15`, `u=0,15`, `stop=0,70` | 8 |
| `K05` | `REVERSION_APERTURA` | Fade de extensión exhausta a +30m (`\|Close[1] - Close_D1[1]\| > ext·ATR20_D1[1]`) hacia cierre previo; `SL = 0,75·ATR20_D1[1]` | `ext=0,90`, `stop=0,75` | 8 |

---

## 3. Cómo la corre Claude en SQX local

1. Generar las 48 estrategias reales y sus 48 contrapartes `NULO_` en `SQX_DIR/user/mcp-work/fabrica/<FAM>/`:
   ```powershell
   python tools/sqx_tanda_orb_v2.py generar
   ```
   (Equivale a correr `python tools/sqx_plantillas_orb_v2.py <FAM> user/mcp-work/fabrica/<FAM>` y con prefijo `NULO_` para `K01`–`K05`).
2. Correr el backtest histórico completo (`2003.6.1` -> tope pre-holdout, custodia A5 `< 2026-10-01`) por símbolo:
   ```powershell
   python tools/sqx_tanda_orb_v2.py ORB2
   ```
3. Correr los placebos permutados (`barras`, 10 semillas `1..10`) sobre los mismos lotes:
   ```powershell
   python tools/sqx_tanda_orb_v2.py placebos 1 10
   ```
4. Criterio de pase antes de cualquier consideración operativa:
   - `t` neto positivo en `DESC` y `REP` con ventaja real sobre su placebo `NULO_`.
   - Sobrevive costo base + estrés `adverso` y aporta en activos ortogonales (`SI, HG, NG, GBPUSD, GC, CL, EURUSD, USDJPY`), no sólo en `NQ/ES/YM/RTY`.
   - Comparación directa contra la corrida paralela `ORB-V2-MC` de Kaggle.
