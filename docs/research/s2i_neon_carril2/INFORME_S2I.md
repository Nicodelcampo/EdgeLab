# Informe Final — Conversión Swing-to-Intraday Prop de las Patas No-IBS de `CARRIL2` (`S2I_NEON_CARRIL2`)

**Estado:** EXPLORACIÓN MASIVA CONCLUIDA (**SÓLO `A5 DESC` `< 2026-10-01`**; `REP`, `HOLDOUT`, `EMBARGO` y `TERMINAL` **100% vírgenes / nunca leídos**).  
**Cómputo:** Kernel privado Kaggle [`nicolasbuttaro/s2i-neon-carril2-20261221`](https://www.kaggle.com/code/nicolasbuttaro/s2i-neon-carril2-20261221) (v2 `COMPLETE`, `72,1 s`, validado con `puerta_kernel.validar_script_kernel == []`, dataset `nicolasbuttaro/edgelab-nt8-m1-futuros`).  
**Universo evaluado:** `ES, NQ, YM, RTY, GC` (`144` meses `A5 DESC`, `20060105–20260731`), exclusión estricta de empalmes `K68`, **100% flat antes de `16:40 ET`**, fricción canónica micro (`base`) y **fricción real ajustada por spread horario (`hourly`)** de `MEDICION.md`.  
**Artefactos:** [RAZONAMIENTO.md](RAZONAMIENTO.md), [RESULTADOS_KAGGLE.json](RESULTADOS_KAGGLE.json), [RESULTADOS_KAGGLE.csv](RESULTADOS_KAGGLE.csv), [analizar_resultados.py](analizar_resultados.py), [kaggle_kernel/s2i_neon_carril2_kernel.py](kaggle_kernel/s2i_neon_carril2_kernel.py).

---

## 1. Veredicto Ejecutivo Honesto

**Veredicto general:** **RESCATE SELECTIVO — SÓLO UNA PATA SOBREVIVE DE FORMA LIMPIA Y CONTUNDENTE (`ID08` Descompresión `VIX9D/VIX` en `D1–D3`), MIENTRAS `Double7`, `VBB`, `Turnaround Tuesday` (aislada) Y `ROT ES/GC` MUEREN EN DÍAS SIN `IBS10` BAJO SPREAD HORARIO REAL.**

1. **Verificación de paridad del motor:** Nuestro motor Kaggle replicó al tercer decimal el benchmark oficial de EdgeLab `IBS10` (`18:05–16:35` sin stop, `4IDX_EQ`): `2,22 d/m`, neto base **`+0,1384 R/op`**, Sharpe base **`0,824`** (vs `+0,138 R/op` y `Sh 0,82` en `docs/research/carril2_neteada_20261221/TABLA.md`). Con spread horario real, `IBS10 18:05` cae de `Sh 0,824 → 0,760`, y moverlo a `18:30` lo sube a **`Sh 0,816` (`+0,1711 R/m`)**.
2. **Realidad estadística brutal (`BH FDR` sobre `N_trials = 846`):**
   - Se evaluaron **`879`** combinaciones estructuradas (`846` pruebas válidas no-benchmark en 4 bloques).
   - **0 / 846** superan Benjamini-Hochberg `q <= 0,10` global (`q_bh_boot` mínimo `0,4658`; `q_bh_placebo` mínimo `0,2528`).
   - Por lo tanto, **ninguna variante está estadísticamente confirmada** en este barrido masivo. Lo que sí entrega el barrido es una **radiografía forense de mesetas** que separa sin ambigüedad los mecanismos con estructura económica real e independiente de `IBS10` frente a los espejismos que vivían del solapamiento con `IBS10`.
3. **El único motor genuinamente vivo e independiente de `IBS10`: `ID08_D1_3` (`VIX9D/VIX` cruza `< 1,00` tras `>= 1,10` en 10 sesiones, operado en sesiones 1 a 3):**
   - **Meseta perfecta del `100%` (`33/33` variantes):** `100%` Sharpe horario `>= +0,30` (mediana **`+0,514`**), `100%` Sharpe en días **SIN `IBS10`** `>= +0,30` (mediana **`+0,495`**), y `100%` positivas en **`2022–2026`** tanto global como en `NO_IBS10`.
   - **Cero solapamiento con `IBS10` (`8,5%` días en común; correlación mensual `-0,038` a `-0,057`).** Al sumarla a `IBS10` con tope estricto de `1 R/día`, **sube el Sharpe de la cartera en `+0,20` a `+0,24` puntos (`0,82 → 1,05`)**.
   - **Configuración prop más limpia (1 disparo fijo, 4/4 mercados positivos, flat a las `15:55 ET`):** `ID08_D1_3__W1830_1555__ST10__4IDX_EQ`: `0,85 d/m`, neto horario **`+0,1213 R/op`** (aguanta `1,5×` costo adverso: **`+0,0975 R/op`**), `Sh_h = +0,54` (`no3 = +0,41`, `2018+ = +0,71`, `2022+ = +0,28`), **en días SIN `IBS10`: `ni_sh = +0,60`, `ni_no3 = +0,45`, `ni_2022 = +0,42`**, `p_placebo = 0,025`, peor día `-1,08 R`, peor mes `-1,35 R`, MDD mensual `2,75 R`. Con `18:30–16:35 ST125`, `2022+` sube a `+0,69` (`ni_2022 = +0,77`), `ni_sh = +0,54`, `4/4` mercados (`ES +0,100`, `NQ +0,102`, `YM +0,113`, `RTY +0,114`). Incluso **RTH puro (`09:30–15:55 ST10`)** sobrevive (`Sh_h +0,46`, `ni_sh +0,48`, `2022+ +0,93`, `4/4` mercados).
   - *Nota estructural:* como `VIX9D` existe desde enero 2011 (`109` meses DESC vs `144` totales `2006–2026`), los años `2006–2010` aportaron ceros; evaluado estrictamente en su era activa `2011–2026`, `R/mes` real es ~`1,32×` mayor (`~+0,117 R/m`) y el Sharpe es aún más alto.
4. **Canasta ortogonal de mayor frecuencia (`VZ_OR_ID08` y `VZ_ID08_TT`, `3,7–5,1 d/m`):**
   - `C2_VZ` sola sufre mucho al pasar de spread canónico a **spread horario real** (`costo 0,037 → 0,048 R/op` a las `18:05`), donde `YM` y `RTY` quedan negativos y el margen en `ES/NQ` queda fino (`+0,033–0,068 R/op`, apenas `+0,007 R/op` a `1,5×` costo).
   - Al combinarla con `ID08_D1_3` (`VZ_OR_ID08__W1830_1635__ST075` o `ST10`) o con `ID08 + TT` (`VZ_ID08_TT__W1830_1635__ST125`), el combo alcanza `3,7–5,1 d/m`, `Sh_h = +0,54–0,58`, **`ni_sh = +0,53–0,63` (`ni_no3 = +0,39–0,51`, `ni_2022 = +0,40–0,59`)**, `4/4` mercados positivos, `p_placebo = 0,042–0,050`, y suma `Delta Sh +0,13 a +0,15` sobre `IBS10`. **Advertencia crítica:** el margen por operación (`+0,036–0,065 R/op`; `+0,017–0,035 R/op` bajo `1,5×` costo) es 3× menor que el de `ID08_D1_3` sola (`+0,121 R/op`).
5. **Descartes definitivos (`NO_REPETIR` para prop intradía):**
   - **`Double7` (`D7_D1`, `D7_ALL`, `D7_SWING_HOLD`, `D7_D1_NOCRASH`)**: espejismo total. Aunque `Day 1` (`Sh +0,37`) mejora sobre `SWING_HOLD` (`Sh -0,10`), el `30,3%` se solapa con `IBS10`; **sin `IBS10` pierde dinero (`ni_sh = -0,06` a `-0,22`)** y en **`2022–2026` colapsa en `62/62` variantes (`Sh_2022 = -0,45` a `-0,61`; `ni_2022 = -0,90` a `-0,98`)**. El filtro `VIX < 35` no lo salva (`0/18` positivas en `2022+`).
   - **`VBB` (`VIX > SMA20 + 2σ`)**: `VBB_D1` es negativo sin `IBS10` (`ni_sh = -0,10` a `-0,16` — cuchillo cayendo); `VBB_ALL` vive del `30%` de solapamiento con `IBS10` (`ni_sh = +0,09–0,18`, `ni_no3 = -0,13`). Económicamente, esperar a que la tensión descomprima (`ID08`) domina por completo a comprar el pico inicial (`VBB`).
   - **`Turnaround Tuesday` (`TT_STD`, `TT_DEEP`) aislada**: sin `IBS10` es esencialmente plana en 20 años (`ni_sh = +0,03` a `+0,06`, `ni_no3 = -0,20`), aunque curiosamente mostró vida en `2022+` (`ni_2022 = +0,53–0,63`). No justifica operar sola.
   - **`ROT ES/GC` y `GC` en sesión diaria**: muerto en todas las formas (`ROT_ALL`: `0/9` positivas, mediana `Sh = -0,42`; `GC_ONLY` en `D7`: `Sh = -0,66`; `ROT` como filtro macro empeora `D7`, `TT` y `VBB`, mejorando sólo marginalmente `C2_VZ`).

---

## 2. Mapa de Mesetas por Señal (`846` Pruebas No-Benchmark, Spread Horario Real)

Ordenado por mediana de Sharpe en días **estrictamente SIN `IBS10` (`med_ni_sh`)**:

| Señal | Variantes OK | % `Sh_h > 0` | % `Sh_h ≥ 0,30` | % `NI_Sh > 0` | % `NI_Sh ≥ 0,30` | % `NI 2022+ > 0` | Mediana `Sh_h` | Mediana `NI_Sh` | Máx `NI_Sh` | Lectura |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`ID08_D1_3`** | **33** | **100%** | **100%** | **100%** | **100%** | **100%** | **+0,514** | **+0,495** | **+0,609** | **MESETA PERFECTA — PISTA VIVA** |
| **`ID08_D1`** | 43 | 100% | 88% | 100% | 79% | 51% | +0,428 | +0,398 | +0,686 | Fuerte pero muy baja frec. (`0,26 d/m`) |
| **`ID08_D1_4`** | 18 | 100% | 78% | 100% | 78% | 100% | +0,377 | +0,398 | +0,473 | Comienza dilución vs `D1_3` |
| **`VZ_ID08_TT`** | 18 | 78% | 72% | 78% | 61% | 78% | +0,418 | +0,342 | +0,541 | Combo frecuente (`5,1 d/m`), margen fino |
| **`VZ_OR_ID08`** | 58 | 66% | 48% | 69% | 53% | 62% | +0,265 | +0,323 | +0,630 | Fuerte sólo en `18:30–16:35` (muere en RTH) |
| `VZ_ID08_ROT` | 6 | 100% | 67% | 100% | 67% | 83% | +0,309 | +0,311 | +0,484 | Recorta días sin superar a `ID08` |
| `CONF_GE2_D1` | 18 | 100% | 78% | 100% | 44% | 83% | +0,405 | +0,292 | +0,451 | Funciona en `ES/NQ`, cae en `YM/RTY` |
| `VBB_OR_ID08` | 18 | 100% | 67% | 100% | 22% | 100% | +0,347 | +0,257 | +0,351 | `VBB` diluye a `ID08` |
| `CONF_GE2_NOIBS` | 18 | 78% | 22% | 78% | 11% | 83% | +0,221 | +0,144 | +0,406 | Sólo decente en `ES_ONLY` (`+0,41`) |
| `C2_VZ_ALL` | 58 | 53% | 3% | 59% | 12% | 62% | +0,047 | +0,107 | +0,359 | Fina bajo spread horario (`YM/RTY < 0`) |
| `VBB_ALL` | 18 | 100% | 61% | 89% | 0% | 78% | +0,374 | +0,114 | +0,207 | 30% solapamiento IBS10; `ni_no3 < 0` |
| `UNION_D1` | 37 | 78% | 49% | 51% | 0% | 16% | +0,295 | +0,006 | +0,245 | Sin `IBS10` = cero (`+0,006`) |
| `TT_STD` | 58 | 81% | 0% | 45% | 0% | 91% | +0,117 | −0,022 | +0,152 | Plana 20 años sin `IBS10` |
| `VBB_D1` | 58 | 57% | 2% | 5% | 0% | 40% | +0,022 | −0,166 | +0,081 | **NO_REPETIR** (cuchillo cayendo) |
| `D7_D1` | 62 | 84% | 21% | 8% | 0% | 2% | +0,207 | −0,237 | +0,213 | **NO_REPETIR** (espejismo IBS10 + 0% en 22+) |
| `D7_SWING_HOLD` | 22 | 9% | 0% | 0% | 0% | 5% | −0,134 | −0,264 | −0,137 | **NO_REPETIR** (confirma muerte de hold rancio) |
| `ROT_ALL` | 9 | 0% | 0% | 0% | 0% | 11% | −0,422 | −0,398 | −0,288 | **NO_REPETIR** (destrucción por fricción) |

---

## 3. Análisis de los 5 Mecanismos de Rescate (H1–H5)

### H1 — Concentración en Día 1 (*Day-1 Front-Loading*) vs Tenencia Multi-Día
- **Confirmado mecánicamente en `Double7`:** `D7_SWING_HOLD` (`6,66 d/m`, `Sh_h -0,10`) → `D7_ALL` (`2,92 d/m`, `Sh_h +0,16`) → `D7_D1` (`2,08 d/m`, `Sh_h +0,37`). Sin embargo, **incluso en Día 1 el edge proviene íntegramente de los días `IBS10` (`30,3%`)** y del período pre-2022 (`ni_sh = -0,06`, `2022+ = -0,45`, `ni_2022 = -0,90`). El filtro de crash `VIX < 35` (`D7_D1_NOCRASH`) tampoco rescata `2022+` (`Sh_2022 = -0,45`).
- **Dinámica inversa en estrés de volatilidad (`VBB` vs `ID08`):** Entrar el Día 1 de un pico de VIX (`VBB_D1`) es prematuro (`ni_sh = -0,16`); el rebote aparece cuando el estrés de corto plazo comienza a ceder (`VBB_D1_2` `ni_sh +0,16`, y sobre todo **`ID08_D1_3`** cuando `VIX9D/VIX` vuelve `< 1,00`: **`ni_sh = +0,54` a `+0,60`**). En `ID08`, el horizonte óptimo es **`D1–D3` (3 sesiones)**: `D1` sola es demasiado rara (`0,26 d/m`), `D1–D3` maximiza Sharpe y estabilidad (`0,85 d/m`, `med_ni_sh +0,495`), y `D1–D4` empieza a diluirse (`+0,398`).

### H2 — Confluencia No-IBS y Canastas Ortogonales (`NO_IBS10` Control)
- **Confluencia `>= 2` señales (`CONF_GE2_D1` / `CONF_GE2_NOIBS`):** En `4IDX_EQ` pierde fuerza al quitar `IBS10` (`ni_sh +0,28–0,33`, `ni_no3 +0,04–0,09`) porque `YM` (`+0,0065` / `-0,0599`) y `RTY` (`-0,0208` / `-0,0025`) son nulos/negativos. En **`ES_ONLY` (`W1830_1555__ST10`)**, `CONF_GE2_D1` rinde `0,88 d/m`, `neto_h +0,1352 R/op`, `Sh_h +0,48`, **`ni_sh +0,45`, `ni_2022 +0,75`, `p_pl = 0,022`**, y `NQ` también es positivo (`+0,1188`). Sin embargo, al no funcionar en 4/4 mercados y tener `MDD 8,17 R` y `ni_no3 +0,25`, es claramente inferior a `ID08_D1_3`.
- **Unión Día 1 (`UNION_D1`, `6,19 d/m`):** Rescata parcialmente el desastre de `Idea 73` (`Sh 0,05 → +0,43` con `ST10`), **pero vuelve a fallar el control crítico:** en días sin `IBS10` cae a `ni_sh = +0,21` (`ni_no3 = +0,05`, `2022+ = -0,10`).
- **Canastas ortogonales de volatilidad (`ID08_D1_3`, `VZ_OR_ID08`, `VZ_ID08_TT`):** Son las **únicas** que combinan baja correlación con `IBS10` (`-0,05` a `+0,15`), `4/4` mercados positivos, `ni_sh > +0,50`, `ni_no3 > +0,38`, `ni_2022 > +0,40` y **`Delta Sharpe +0,13 a +0,24` sobre `IBS10`**.

### H3 — Microestructura Real: `18:30 ET`, `15:55 ET`, `ES_WGT` y Eliminación de `GC`
Promedio exacto a través de las **24 señales núcleo no-benchmark (`A_CORE`)**:

| Ventana / Universo (`ST10`) | Costo canónico | Costo horario real | Neto horario | `Sh_base` | **`Sh_horario`** | **`NI_Sh`** | `2022+ Sh` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `18:05–16:35` (`4IDX_EQ`) | `0,0416` | `0,0535` (+29%) | `+0,0358` | `+0,293` | `+0,214` | `+0,148` | — |
| **`18:30–16:35` (`4IDX_EQ`)** | `0,0416` | **`0,0493`** | **`+0,0513`** | `+0,327` | **`+0,279`** | **`+0,167`** | `-0,032` |
| **`18:30–16:35` (`ES_WGT`)** | `0,0416` | **`0,0493`** | **`+0,0513`** | — | **`+0,309`** | **`+0,199`** | **`+0,048`** |
| `18:30–16:35` (`ES_ONLY`) | `0,0568` | `0,0580` | `+0,0524` | — | `+0,246` | `+0,176` | `+0,024` |
| `18:30–15:55` (`4IDX_EQ`) | `0,0428` | `0,0490` | `+0,0351` | `+0,226` | `+0,184` | `+0,114` | `-0,118` |
| `09:30–15:55` (`4IDX_EQ`) | `0,0433` | `0,0453` | `+0,0017` | `-0,081` | **`-0,097`** | **`-0,206`** | — |

**Conclusiones microestructurales contundentes:**
1. **Entrar a las `18:30 ET` en vez de `18:05 ET` es ganancia gratis estructural:** recorta el costo horario y eleva el Sharpe medio en **`+30%`** (`+0,214 → +0,279`) y el neto en **`+43%`**.
2. **`ES_WGT` (`50% ES, 20% NQ, 15% YM, 15% RTY`) domina a `4IDX_EQ` y a `ES_ONLY`** en promedio (`Sh +0,309`, `ni_sh +0,199`, `2022+ +0,048`).
3. **Salir `15:55` vs `16:35` depende del mecanismo:** mejora `ID08_D1_3` (`ni_sh +0,596 vs +0,538`, menor MDD) pero **destruye `C2_VZ`** (`Sh +0,227 → -0,029`) porque `C2_VZ` captura deriva del cierre `15:55–16:35` y nocturna (`RTH 09:30–15:55` es `-0,81` en `C2_VZ`!).
4. **`GC` en reapertura diaria es tóxico** en toda variante (`D7 GC -0,66`, `ROT GC -0,46`, `UNION GC -0,24`). Confirmado `F-ORO-GOLDMAN-NKD-VOLSURFACE-SESION-NO`.

### H4 — Palanca Prop de Reentrada Ciega (`REENT_0m` / `REENT_30m` vs `FIXED`)
- **Replicado en `IBS10` (`18:30–16:35 ST10`):** `FIXED` `Sh 0,394` (`0,086 ATR/m`) → `RE0m_3S` **`Sh 0,718` (`0,156 ATR/m`, +82%)**.
- **En las patas no-IBS, la reentrada ciega NO es universal:**
  - En **`C2_VZ_ALL`**, **destruye** el desempeño (`FIXED ST075 Sh +0,301 / ni +0,355` → `RE0m_3S_ST075 Sh +0,066 / ni +0,123`; `FIXED ST10 Sh +0,227` → `RE0m_3S Sh +0,127`). Explicación económica clara: `C2_VZ` apuesta a calma/compresión de volatilidad; si salta un stop de `0,75–1,0 ATR`, la hipótesis se invalidó y reentrar compra un quiebre de régimen.
  - En **`ID08_D1_3`**, `RE30m_2S_ST125` sube `2022+` (`+0,69 → +0,89`) y `Sh_h` (`+0,54 → +0,59`), pero **empeora la cola diaria** (`peor día -1,06 → -1,94 R`, y con `RE0m_3S_ST10` pasa de `-1,08 → -2,81 R`). Para cuentas prop con límites diarios estrictos, **1 disparo fijo (`ST10` o `ST125`) en `ID08_D1_3` es superior en perfil riesgo/retorno (`peor día -1,08 R`, `peor mes -1,35 R`)**.

### H5 — Disparadores Intradía Causales (`Block C`) y `ROT ES/GC` (`Block D`)
- **Disparadores causales (`barrida`, `falla_de_rango`, `vwap_reclamo`, `giro`, `climax`) en 8 señales de Día 1:**
  - Mediana de Sharpe a través de todo el Bloque C: `falla_de_rango` `+0,163` (`ni_sh +0,080`), `barrida` `+0,107` (`ni_sh +0,012`), `vwap_reclamo` `-0,009`, `giro` `-0,027`, `climax` `-0,103`.
  - **No crean alfa donde no lo hay.** Las únicas celdas altas aparecen sobre `ID08_D1` (`falla_de_rango` RTH `Sh 0,760`, `giro` `Sh 0,666–0,716`), pero con apenas **`33–40` días en 20 años (`0,24–0,29 d/m`)** — muestra insuficiente para justificar la complejidad extra frente a entrada fija en `ID08_D1_3` (`112` días no-IBS). Un punto interesante menor: `VZ_OR_ID08` + `falla_de_rango 3S ST075` (`3,67 d/m`, `fill 98,7%`) logra `Sh 0,501`, `ni_sh 0,546`, `ni_2022 +0,554`, `peor mes -2,33 R` (mejorando `2022+` vs entrada fija `ST075` `+0,14 → +0,46`), aunque sin pasar BH FDR.
- **`ROT ES/GC` (`Block D`):** Muere tanto sola (`ROT_ALL` `0/9` positivas, `ROT_M1_3` ruido `-0,064`) como de filtro macro en reversión (`D7_TT_ROT`, `TT_ROT`, `VBB_ROT` todas negativas). Única excepción débil: `VZ_ROT ST10` (`Sh +0,23 → +0,36`, `2022+ -0,02 → +0,70`, `p_pl = 0,16`).

---

## 4. Tabla de Candidatos Prop Sobrevivientes (Control `NO_IBS10` + Costo `1,5×` Adverso)

Comparativa directa contra el benchmark `IBS10` (todos 100% flat `< 16:40 ET`, `A5 DESC`, spread horario real):

| Candidato (ID) | d/m | Neto Horario | Neto `1,5×` Adv | `Sh_h` | `Sh_no3` | `18+ Sh` | `22+ Sh` | **`NI_Sh`** | **`NI_no3`** | **`NI_22`** | Corr IBS | `ΔSh` c/IBS | `p_pl` | `q_pl` (846) | Peor Día / Mes | MDD Mes | Mkts + |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| *Ref: `BENCH_IBS10 18:30 NOSTOP 4IDX`* | *2,22* | *+0,135* | *+0,113* | *0,82* | *0,61* | *+0,29* | *+0,13* | *—* | *—* | *—* | *1,00* | *—* | *0,015* | *—* | *-1,82 / -2,56* | *5,86* | *4/4* |
| *Ref: `BENCH_IBS10 18:30 RE0m_3S ST10`* | *2,22* | *+0,124* | *+0,096* | *0,72* | *0,52* | *+0,21* | *+0,04* | *—* | *—* | *—* | *1,00* | *—* | *0,015* | *—* | *-1,63 / -3,37* | *6,92* | *4/4* |
| **`ID08_D1_3 18:30–15:55 ST10 4IDX`** | **0,85** | **+0,121** | **+0,098** | **0,54** | **0,41** | **+0,71** | **+0,28** | **+0,60** | **+0,45** | **+0,42** | **-0,04** | **+0,23** | **0,025** | 0,253 | **-1,08 / -1,35** | **2,75** | **4/4** |
| **`ID08_D1_3 18:30–16:35 ST125 4IDX`** | **0,81** | **+0,106** | **+0,087** | **0,54** | **0,40** | **+0,89** | **+0,69** | **+0,54** | **+0,38** | **+0,77** | **-0,06** | **+0,21** | **0,045** | 0,253 | **-1,06 / -1,36** | **2,82** | **4/4** |
| **`ID08_D1_3 18:30–15:55 NOSTOP 4IDX`** | 0,85 | +0,150 | +0,126 | 0,63 | 0,53 | +0,98 | +0,83 | +0,59 | +0,45 | +0,66 | -0,05 | +0,24 | 0,013 | 0,253 | -2,55 / -2,08 | 2,77 | 4/4 |
| **`ID08_D1_3 09:30–15:55 ST10 4IDX`** *(RTH)* | 0,85 | +0,079 | +0,057 | 0,46 | 0,27 | +0,96 | +0,93 | +0,48 | +0,31 | +0,84 | -0,07 | +0,18 | 0,035 | 0,253 | -1,07 / -1,19 | 2,19 | 4/4 |
| `VZ_OR_ID08 18:30–16:35 ST075 4IDX` | 3,70 | +0,065 | +0,035 | 0,54 | 0,41 | +0,70 | +0,14 | +0,63 | +0,51 | +0,45 | +0,07 | +0,15 | 0,042 | 0,253 | -1,11 / -2,96 | 6,33 | 4/4 |
| `VZ_ID08_TT 18:30–16:35 ST125 4IDX` | 5,06 | +0,036 | +0,017 | 0,57 | 0,44 | +0,99 | +0,51 | +0,54 | +0,39 | +0,59 | +0,15 | +0,15 | 0,047 | 0,253 | -1,06 / -1,81 | 5,70 | 4/4 |
| `CONF_GE2_D1 18:30–15:55 ST10 ES_ONLY` | 0,88 | +0,135 | +0,106 | 0,48 | 0,29 | +0,61 | +0,43 | +0,45 | +0,25 | +0,75 | +0,22 | +0,09 | 0,022 | 0,253 | -1,09 / -2,45 | 8,17 | 1/1* |

*\*Nota: En `CONF_GE2_D1`, `ES (+0,135)` y `NQ (+0,119)` son positivos, pero `YM (+0,007)` y `RTY (-0,021)` no acompañan.*

---

## 5. Recomendación Operativa y Próximos Pasos (Sin Tocar `REP`/`HOLDOUT`)

1. **Pista Viva Principal Candidata a Pre-Registro Único (`REP` futura):**  
   **`ID08_D1_3`** (descompresión `VIX9D/VIX` cruzando `< 1,00` tras pico `>= 1,10` en 10 sesiones, operada 3 sesiones en `ES/NQ/YM/RTY`), en versión prop limpia y sin sobreajuste:
   - **Primaria 1:** `18:30–15:55 ET`, stop fijo `1,0 ATR` (`1` disparo) — o `18:30–16:35 ET`, stop fijo `1,25 ATR` (`1` disparo).
   - **Primaria 2 (opcional RTH puro):** `09:30–15:55 ET`, stop fijo `1,0 ATR` (cero riesgo nocturno, `2022+ Sh +0,93`).
   - **Por qué merece una lectura congelada:** `100%` de meseta (`33/33` variantes), `4/4` mercados con neto idéntico (`+0,10` a `+0,15 R/op`), sobrevive `1,5×` spread horario real (`+0,087–0,098 R/op`), correlación nula/negativa con `IBS10` (`-0,04` a `-0,06`), añade **`+0,21` a `+0,23` de Sharpe** a `IBS10` con peor día `-1,08 R` y peor mes `-1,35 R`, y **mejora en `2018+` y `2022–2026`**.
   - **Riesgo principal a vigilar en `REP`:** baja frecuencia (`~0,85 d/m`, ~35 días en 42 meses de `REP`), por lo que la potencia estadística en `REP` será limitada (K49) y debe evaluarse junto a su aporte de cartera (`IBS10 + ID08_D1_3`, o `IBS10 + FED_UNIFICADA + ID08_D1_3`).
2. **Pista Secundaria Condicional (`VZ_OR_ID08` / `C2_VZ` sólo `ES/NQ`):**  
   No incluir `YM` ni `RTY` en `C2_VZ` bajo spread horario real; su margen es delgado (`+0,03–0,06 R/op`) y muere fuera de `18:30–16:35`. Sólo considerar `VZ_OR_ID08` (`18:30–16:35`, stop fijo `0,75–1,0 ATR`, sin reentrada) si se prioriza frecuencia (`3,7 d/m`) aceptando menor robustez frente a slippage adverso.
3. **Cerrar definitivamente en `DESC` (`NO_REPETIR` para prop intradía):**  
   - `Double7` (Día 1, multi-día, con o sin `VIX < 35`, con o sin reentrada/disparadores)
   - `VBB` aislada (Día 1 o todos los días)
   - `Turnaround Tuesday` aislada
   - `ROT ES/GC` (directa o como filtro de reversión) y cualquier inclusión de `GC` en reapertura diaria
   - Reentrada ciega sobre `C2_VZ` y disparadores intradía (`barrida`, `vwap_reclamo`, `climax`) sobre patas no-IBS.
