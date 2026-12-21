Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Estrategia y Resultados Coordinados (Astra · Claude · Gemini, 2026-12-20)

> [!NOTE]
> Aislamiento respetado: **cero escrituras** en `E:\EdgeLab-rev1206`, `C:\Users\Usuario\.codex\worktrees\astra-componentes` ni `C:\Users\Usuario\.codex\worktrees\ipc-l2-repo-audit`. **Cero lecturas** de `REP`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`.
> Fuentes generadas en esta sesión:
> - [auditoria_cobertura_relevo_es_nq_desc.json](auditoria_cobertura_relevo_es_nq_desc.json)
> - [auditoria_relevo_pares_2022_2026_desc.json](auditoria_relevo_pares_2022_2026_desc.json)
> - [triage_desc_swing_top8_20261220.json](triage_desc_swing_top8_20261220.json)

---

## 1. Diagnóstico 100 % *target-free* para `relevo_intra.py` de Astra (M1 `DESC`, K68)

Probamos el disparador `base` de [relevo_intra.py](relevo_intra.py) (`|l[t-1]| >= 2`, líder conserva `>= 50 %`, seguidor `< 1` en 2 minutos, escala causal 20 sesiones previas) **sin mirar ningún retorno futuro**:

| Par (`Líder → Seguidor`) | RTH `DESC` (`ev/mes`) | `2022–2026` (`ev/sesión RTH`) | Factor vs `ES → NQ` (`2022–2026`) | Lectura operativa / costo real |
|---|---:|---:|---:|---|
| **`ES → NQ`** | `13.2` | **`0.22`** *(cayó desde `0.92` en `2006–14`)* | `1.0×` | Casi arbitrado `< 1 min` por HFT |
| **`NQ → ES`** | `22.9` | **`0.54`** *(cayó desde `1.34` en `2006–14`)* | `2.5×` | Aún viable si el filtro de libro retiene ≥ 25% |
| **`NQ → YM`** | `36.7` | **`2.27`** | **`10.3×`** | **Top #1 candidato** (`YM 0.99 pb` / `MYM 1.47 pb`) |
| **`NQ → RTY`** | `55.9` | **`2.20`** | **`10.0×`** | **Top #2 candidato** (`RTY 1.63 pb` / `M2K 2.12 pb`) |
| **`ZN → ZB`** | `43.0` | **`2.06`** | **`9.4×`** | Spread `1.00 t` en ambos; probar si el eco cubre `9.4 pb` de `ZB` |
| **`GC → SI`** | `44.5` | **`1.62`** | **`7.4×`** | Metales (`SI` RTH `2.37 t / 3.75 pb`) |
| **`ES → RTY`** | `37.0` | **`1.46`** | **`6.6×`** | Buen respaldo sin depender de `NQ` |
| `CL → NG` | `226.5` | `10.32` | `46.9×` | Costo `NG 11.5–12.6 pb` RT probablemente ahoga el eco M1 |

**Inventario de ticks pre-holdout (`< 2026-10-01`) disponible en `E:\DatosNT8\tick_history\`:**
- `ES_09-26`: `67` archivos · `ES_12-26`: `43` archivos
- `NQ_09-26`: `72` archivos · `NQ_12-26`: `44` archivos
- Además: `m1_history\ES_03-15..ES_12-26` (`~48` contratos trimestrales) listo para la hipótesis #3 de Astra (*Migración entre vencimientos*).
- *(Para probar `NQ → YM` y `NQ → RTY` con libro/flujo real en `relevo_intra.py`, habría que bajar ~60 días coincidentes de `YM`/`RTY` con `EdgeLabTickHistory.cs` pre-holdout.)*

---

## 2. Triage `DESC`-only de 8 ideas Swing / ETF (`Darwinex Zero` / `IBKR`)

Ejecutado estrictamente en `blq == "DESC"`, rezago K61, roll ajustado K68, costos canónicos y exceso K66:

| Idea | `ops/mes` reales (`DESC`) | `ops REP` est. `42m` | `encaje` real | `R/op` neto | Sharpe mensual | `p` mensual | `p` signo | `Ret/MDD` | Por activo / veredicto |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|
| **`ID08_VOL_DECOMPRESSION_4D`** (`ratio_9d_vix >1.10 -> <1.00`) | `0.69` | `29` | `NO_ENCAJA` *(baja frec. sola)* | **`+0.2673`** | `0.382` | `0.0933` | **`0.0133`** | **`2.11`** | **4/4+**: `ES +0.20, NQ +0.38, RTY +0.22, YM +0.24` → **no descartar la señal; agrupar en canasta de estrés CBOE** |
| **`ID10_VVIX_DURATION_5D`** (`VVIX>115 + slope_3m_6m<0`) | `0.40` | `17` | `NO_ENCAJA` *(baja frec. sola)* | **`+0.3453`** | `0.254` | `0.1843` | `0.1296` | `1.37` | **2/2+**: `ZB +0.38, ZN +0.31` → **cobertura de crisis; agrupar en canasta de estrés** |
| **`ID11_HGGC_ROTATION_5D`** (`HG/GC z10 -> ZN,ZB,6E,6B`) | **`4.09`** | **`172`** | **`ENCAJA`** | `+0.0650` | `0.217` | `0.2274` | `0.1429` | `0.71` | **4/4+**: `6B +0.071, 6E +0.067, ZB +0.069, ZN +0.053` → señal homogénea débil; no prioritaria sola |
| `ID09_DIX_ACCUM_5D` | `2.50` | `105` | `NO_ENCAJA` | `+0.0478` | `0.094` | `0.4026` | `0.3355` | `0.46` | Descartar (ruido) |
| `ID12_VOL_SQUEEZE_6NOEQ_8D` | `0.24` | `10` | `NO_ENCAJA` | `-0.0585` | `-0.059` | `0.5881` | `0.6047` | `-0.17` | Descartar |
| `ID14_FX_G10_XSMOM_20D_WEEKLY` | `6.61` | `278` | `ENCAJA` | `—` (`-0.73%/a`) | `-0.156` | `0.7102` | `0.7143` | `-0.36` | Descartar |
| `ID22_CREDIT_LEAD_LAG_5D` | `2.33` | `98` | `NO_ENCAJA` | `-0.0448` | `-0.138` | `0.6869` | `0.7010` | `-0.53` | Descartar |
| `ID23_SECTOR_XSMOM_11ETF_WEEKLY` | `15.89` | `667` | `ENCAJA` | `—` (`-0.88%/a`) | `-0.137` | `0.6727` | `0.6645` | `-0.49` | Descartar |

> [!TIP]
> **Patrón empírico repetido (misma ley que en `IBS`):**
> Tanto en intradía como en swing, las **únicas** señales nuevas con consistencia 100% entre activos (`4/4` en `ID08`, `2/2` en `ID10`, `4/4` en `ID11`) vienen de **variables de estado externas** (superficie de volatilidad CBOE `VIX9D/VIX`, `VVIX/VIX3M/VIX6M`, ratio macro `HG/GC`), **no** de indicadores técnicos ni momentum transversal simple (`ID14`, `ID23`, `ID12`).

---

## 3. Nota técnica para V7 de Astra (falso positivo de nivel `82 → 91`) y datos pendientes

1. **Cómo cortar el falso positivo de *"mejorar una estrategia perdedora sin volverla rentable"* (`82 → 91` en [LOCALIZAR_V6_MEDIDO.md](LOCALIZAR_V6_MEDIDO.md)):**
   - La causa matemática es el test de intersección (`nivel > 0 AND delta > 0`) donde se usa la misma muestra para calibrar/evaluar ambos o se confía en un `p` marginal sobre el gemelo: si el nivel base es `-0.05` y `delta = +0.06`, un error estándar moderado dispara `nivel > 0` con `delta` altamente significativo.
   - **Fix concreto para V7:** exigir **dos compuertas asimétricas independientes** (o *conditional intersection-union*):
     1. *Compuerta de nivel absoluto con margen económico:* Límite inferior del IC95 del neto absoluto del gemelo **> 0 (o > costo extra)** medido en un fold/split disjunto al que detecta `delta`.
     2. *Descomposición de varianza con `model-X knockoff` / copia espejo del componente:* para el eje evaluado (dirección / entrada / salida), fabricar la copia del componente con igual correlación pero independencia del outcome — si `delta` sólo mejora una perdedora, el nivel neto del gemelo sigue sin superar el umbral absoluto independiente.
2. **Mecanismos fuera de catálogo (`39/96` base vs `2/96` compresión; `18/20` confirmada pero no identificada):**
   - El generador V7 no debe buscar reglas desde cero en un diccionario cerrado: debe **generar pares/hipótesis desde estados externos + `relevo_intra`** y permitir la etiqueta explícita **`FUERA_DEL_MENU`** antes de forzar una atribución.
3. **Pendiente externo de datos (`FRED`):**
   - `fred.stlouisfed.org` dio timeout desde esta PC (`curl --max-time 8` exit 1). No bloquea nada inmediato; si se necesita `HY_OAS` / `T10Y2Y` / `NFCI`, se puede bajar en Kaggle o vía navegador.
4. **Pendiente tuyo para Astra (`LucidFlex`):**
   - Pasarle cuánto pagás realmente por las cuentas **LucidFlex 25K / 50K / 150K con descuento** y si contratás el **DLL opcional**, así termina el simulador intradía de retiros incrementales (`primer_limite`).
