# QA Técnico `L2 ES` y Dictamen de Viabilidad `DeepLOB` vs Filtros Livianos de Riesgo

Estado: `VIGENTE` (**QA técnico estricto: CERO retornos, CERO PnL, CERO etiquetas**; `research_allowed: false` preservado hasta autorización explícita de Nico).
Fecha: `2026-12-31`
Artefacto crudo: [SESIONES_LIMPIAS_L2_ES.json](SESIONES_LIMPIAS_L2_ES.json) · Script reproducible: [colab_l2_es_qa_tecnico.py](colab_l2_es_qa_tecnico.py).
Dataset auditado: `nicolasbuttaro/edgelab-l2-es-20261015` (`177` sesiones, `708` archivos, esquema `L2_FAST_BOOK_V1`).

---

## 1. Resolución de los 4 bloqueadores técnicos

| Bloqueador | Veredicto | Evidencia exacta (`SESIONES_LIMPIAS_L2_ES.json`) |
| --- | --- | --- |
| **1. Integridad SHA-256 y esquema** | **`PASS` (`0` fallos)** | `aggregates/*.npz`: **`177/177`** OK · `conversion_manifests`: **`6/6`** OK · `l2_depth` muestra estratificada: **`4/4`** OK (`1 475 329` filas en `20260628`) · `l1_quotes` muestra estratificada: **`4/4`** OK (`1 177 490` filas en `20260628`). Esquema `L2_FAST_BOOK_V1`: snapshots `1 s` MBP10 (`tick`/`size` shape `(N, 2, 11)` + `trades_cells`). |
| **2. Corrimiento de reloj (`P84`)** | **`RESUELTO` (hallazgo crítico)** | Los timestamps vienen guardados en **ART (`UTC-3`) etiquetado como UTC**: correlación mediana vs perfil de volumen `ES_M1` = **`1,0000`** interpretando `ART-as-UTC` vs **`0,0614`** como UTC crudo. Además se detectaron **`9` sesiones desplazadas** (`lag_art_min` entre `-69` y `-359 min`: `ES_09-26 20260913` y `8` sesiones de `ES_12-26`: `20260629`, `20260707`, `20260727`, `20260803`, `20260811`, `20260814`, `20260817`, `20260824`). Sin esta corrección, cualquier estudio `L2` desalinearía señales `3–6` horas. |
| **3. Sesiones marcadas / corruptas** | **`PASS`** | Confirmadas las `3` sesiones marcadas conocidas: `ES_09-26 20260811` (`ABSTAIN_CROSSED_BOOK`, `crossed_ratio 0,999988`), `ES_12-26 20260717` (`ABSTAIN_INVALID_LEVEL`, `7` snapshots), `ES_12-26 20260811` (`ABSTAIN_CROSSED_BOOK`, `crossed_ratio 0,994697`). **`0` sesiones hábiles corruptas adicionales.** |
| **4. Solape de contratos y frontera `HOLDOUT_SELLADO`** | **`RESUELTO`** | `177` entradas totales, `102` fechas únicas (`2026-06-28 .. 2026-10-14`), `75` fechas solapadas (`ES_09-26` + `ES_12-26`). Fecha de cambio causal `ES_09-26 → ES_12-26`: **`2026-08-08`**. Quedan **`64` sesiones hábiles limpias `<= 2026-09-30`** (pre-sello) y `10` sesiones `>= 2026-10-01` (**selladas, no leer**). |

---

## 2. Métricas reales de tamaño y cobertura (`64` sesiones limpias `<= 2026-09-30`)

- **Eventos `L2` crudos:** **`474 843 956`**
- **Snapshots `1 s`:** **`4 483 162`** (total sesión)
  - Ventana apertura `09:30–11:30 NY`: **`458 717`** snapshots → tensor `100×40 float32` = **`6,84 GB`** (cabe en Colab `L4`/`T4`/`G4` o RAM alta).
  - Ventana cierre `15:50–16:00 NY`: **`37 025`** snapshots.
  - Sesión completa `24 h`: tensor `100×40 float32` = **`66,8 GB`** (requiere *streaming* / memmap, no entra en VRAM).

---

## 3. Dictamen: ¿Conviene entrenar un `DeepLOB` en Colab o usar filtros livianos de riesgo de ejecución?

### Veredicto: **NO entrenar `DeepLOB` completo ahora; priorizar compuertas livianas de riesgo de ejecución (`L1/L2`) sin parámetros o con pocos parámetros.**

**Por qué `DeepLOB` (~60k–150k parámetros) NO es la mejor opción con estos datos:**
1. **Bajo tamaño efectivo por sesión (`N = 64` días hábiles en un único trimestre de verano, jul–sep 2026):** aunque haya `458 717` snapshots en `09:30–11:30 NY`, están fuertemente autocorrelacionados en `1 s` y cubren un solo régimen macro. Un modelo profundo de decenas de miles de parámetros tiene **alto riesgo de sobreajustar la microestructura de esos 64 días** (un `split` honesto dejaría `~40` días de entrenamiento y `~24` de validación).
2. **Descalce de símbolo (`ES` vs `NQ`):** las estrategias intradía vivas principales (`T`, `R`, `Z`, `ORB_NQ`, `RUPTURA_PREVIA`) operan **`NQ`/`MNQ`/`NDX100`**, no `ES`. No es razonable asumir que un `DeepLOB` sobre `ES` prediga el timing fino de ejecución en `NQ` sin validar antes el traslado cross-symbol.
3. **Resolución `1 s` MBP10 vs tick-a-tick `L3`:** los papers originales de `DeepLOB` predicen micro-movimientos a horizontes de `10–100` eventos con orden-por-orden. Re-muestreado a `1 s`, la señal direccional pura desaparece frente al spread/comisión.

**Qué SÍ aporta valor inmediato — alineado con mitigar riesgos no considerados en vivo ([RIESGOS_NO_CONSIDERADOS_Y_MITIGACIONES.md](../../cartera/RIESGOS_NO_CONSIDERADOS_Y_MITIGACIONES.md)):**
- Si Nico autoriza abrir investigación `DESC` sobre estas `64` sesiones limpias, empezar por **compuertas simples de riesgo de ejecución** (0 o pocos parámetros, verificables contra *slippage* adverso):
  1. **Detector de libro delgado / pre-noticia:** caída brusca de profundidad agregada `L1–L5` o `spread > 2,5 × mediana` antes de disparar entrada (mitiga directamente el riesgo de noticias barriendo stops y deslizamientos extremos).
  2. **Veto de selección adversa (`OBI` L1/L5 y `microprice − mid`):** medir si retrasar o cancelar una entrada cuando el desequilibrio de libro va fuertemente en contra reduce el `MAE` inicial o el *slippage* real.
  3. **Baseline tabular regularizado (`regresión logística` / `LightGBM` poco profundo):** sólo después de medir los 2 puntos anteriores y si hay una señal medible fuera de muestra en `ES`, recién entonces evaluar una `1D-CNN` chica — nunca `DeepLOB` profundo de entrada.

---

## 4. Gobernanza y estado del sello

- **`research_allowed` sigue en `false`**: en esta etapa **no se calculó ni un retorno, PnL ni etiqueta**.
- Las `10` sesiones `>= 2026-10-01` pertenecen a `HOLDOUT_SELLADO` y **no deben abrirse**.
- Siguiente paso sujeto a OK explícito de Nico: habilitar `DESC` en las `64` sesiones `<= 2026-09-30` (corrigiendo `ART-as-UTC` y los `9` `lag_art_min` detectados) para medir **compuertas livianas de liquidez/spread/OBI** contra *slippage* y *adverse selection*.
