# Auditoría forense de la sesión Claude 2026-11-30 → 2026-12-01 (Antigravity)

Estado: VIGENTE — auditoría cruzada solicitada por Nico sobre `docs/research/AUDITORIA_SESION_20261130_20261201.md`, `motor_v3_20261130`, `metasimu_v2_holdout`, `generador_viable` y `fabrica_sqx` (commits `2417bd33..6c8a46a3`).

**Custodia respetada al 100%:** cero lecturas de `TERMINAL >= 2026-10-01`, cero aperturas o modificaciones en `docs/research/HOLDOUT_VENTANAS.jsonl`, y cero lecturas de `REP` o `HOLDOUT` de `FABRICA_SQX` (`OPS.csv.gz` leído exclusivamente en `bloque == "DESC"`).

---

## §1. Balance honesto: dónde Claude acertó de lleno
Antes de enumerar los bugs encontrados, varias piezas de la iteración `2026-11-29..12-01` son aportes de primer nivel:
1. **Error K66 (financiación de ETF apalancados):** haber detectado que `SHY` a `2,5×` inflaba un tercio del Sharpe (`1,38 → 0,84`) en `HOLDOUT A5` y remedir `Macro RP` (`0,38 → 0,29`) y `MVC1` (`0,43 → 0,24`) es auditoría científica real.
2. **Guardas K28 en `cartera_operativa`:** la calibración determinista en `tests/research/test_cartera_operativa_k28_calibracion.py` cerró el rojo de CI limpiamente.
3. **Realismo en Prop / FTMO (`ftmo_swap_20261130`):** demostrar que el swap CFD anula a Carril 2 en FTMO Swing evita pagar una cuenta condenada.
4. **A20 como cobertura (`-38%` de caída máxima)**, **salida por hora `fin_t`** en `ejecucion.py`, **fix del slug multi-instrumento** en `tablas.py`, **cambio de `G2 ≥ 3×` a `edge_requerido ≤ 0,07`** en `generador_viable.py`, y **paso de CFDs a futuros reales de NT8 (`FUT_*_EST7`)** en Tanda 4 de SQX.
5. **Revisión de `emitir_espaciadas` (pendiente §9 de Claude):** auditamos por `git grep` los 24 archivos de `edgelab/research/estrategias/` que usan `emitir_espaciadas` — todas las campañas nuevas (`gaussian_h4_sin_forward.py`) ya aplicaron el escalado contra precios bajos; sólo quedaría afectando si alguna estrategia externa previa se aplicara directo sobre FX/plata/gas sin factor de escala.

---

## §2. Bug crítico #1 — Error recíproco de `10,000×` en fricción de `6J` / `USDJPY`
En `config/costos/costos_canonicos.json`, el futuro CME **`6J`** cotiza en **USD por JPY** (`tick_size = 5e-7`, `friccion_rt_puntos("6J") = 0.00000191 USD/JPY`, ≈ `23,87 USD` RT). En cambio, la serie **Dukascopy `USDJPY`** (usada tanto en `edgelab/metasimu` como en SQX) cotiza en **JPY por USD (`~100–155`)**, el recíproco `1 / 6J`.

### A. Impacto en `edgelab/metasimu/{datos,datos_v2}.py` (`pts / c` en vez de `pts * c`)
Al dividir `1.91e-6 / 115`, `USDJPY_H1` recibía **`0.00017 bps` (`1.73e-8`)** en lugar de **`2.11 bps` (`2.11e-4`)**: una ventaja falsa de `~12,000×` más barato. Recalculado sobre las reglas H1 en `DESC+REP`:

| Regla `USDJPY_H1` | `Sh_DR` (con bug `pts/c`) | `Sh_DR` (`6J` corregido `pts*c`) |
|---|---:|---:|
| `H1_TSMOM24_LS__USDJPY_H1` | **`+1.025`** | **`-0.273`** |
| `H1_EMA24_96_LS__USDJPY_H1` | `+0.374` | `+0.197` |
| `H1_DONCH48_LS__USDJPY_H1` | `+0.261` | `+0.109` |
| `H1_OVN_L__USDJPY_H1` | `-0.110` | **`-0.910`** |
| `H1_RTH_NY_L__USDJPY_H1` | `+0.110` | **`-1.051`** |

Consecuencia sobre todo el Meta-Simulador (`16` orígenes `2010–2025`, `144` meses `DESC+REP`, exceso de caja K66):
- **`V2_ref`:** cae de `Sh = +0.558 (t = +1.93)` a **`Sh = +0.334 (t = +1.16)`**.
- **`V3-T` (con topes):** cae de `Sh = +0.663 (t = +2.30)` a **`Sh = +0.452 (t = +1.57)`**.
- **`V3-X` (sel por exceso):** **`Sh = +0.123 (t = +0.43)`**.
- **`V3-T` SOLO `D1` (sin H1):** idéntico (`Sh = +0.452, t = +1.57, Timing_neto = +0.238`) → **las reglas H1 no aportan nada limpio al motor una vez corregido `6J`.**
- **Cartera vigente `V3-T 2026`:** **`H1_TSMOM24_LS__USDJPY_H1` queda expulsada** y su lugar entra **`RSI2_L__NQ`** (o `TSMOM126_LS__UUP` / `FXE` según topes/neto).
- **Alerta sobre `HOLDOUT A5` V2 (`0,84`, `t = 1,73`):** dado que `H1_TSMOM24_LS__USDJPY_H1` también entraba en orígenes de V2 con costos prácticamente nulos, el `0,84` publicado en HOLDOUT A5 sobreestima la contribución de yen H1 (no se re-abre el HOLDOUT aquí por protocolo, pero debe declararse como nota de sesgo conocido).

### B. Impacto en `tools/fabrica_sqx.py` (`OPS.csv.gz` bloque `DESC`)
`ingerir()` restaba `fr = 0.00000191 JPY` a un P&L bruto en `JPY` (`ratio_mov_friccion = 253,569.5` en `F15`). La fricción exacta en `JPY` es `fr_jpy = f6j_pts * openPrice * closePrice ≈ 0.02525 JPY` (`px=115`) a `0.03480 JPY` (`px=135`):
- **`F15__USDJPY__e0300` (Gotobi 03:00 JST, `468` ops):** `t_ops` pasa de `+4.79` a **`+2.73` (`px=115`, `+0.0334 JPY/op`) / `+1.95` (`px=135`, `+0.0238 JPY/op`)**. **Sigue siendo una ventaja real fuerte aún pagando la fricción correcta `6J`!**
- **`F15__USDJPY__e0700` (`579` ops):** pasa de `+4.36` a `+1.33` (`px=115`) / `+0.18` (`px=135`).
- **`G07__USDJPY__k0.25`:** invierte signo de `+0.45` a **`-2.91` / `-4.19`**; `G07__k0.5` de `+0.11` a **`-1.65` / `-2.31`**.
- **`H03__USDJPY`:** de `+0.15` a **`-0.08` / `-0.17`**; `H04__USDJPY`: de `+1.09` a `+0.86` / `+0.77`.

---

## §3. Bug crítico #2 — `V3-M` (`Timing = 1,29`) es un artefacto de cancelación de fricciones + `np.roll` no causal
En `tools/motor_v3_20261130.py`, Claude observó `V3-M` (`RX = 0,20`, `RT = 1,29, t = 4,47`) y propuso `MOTOR_V4` ("operar la señal desmediada"). El resultado es un **artefacto triple**:

1. **Cancelación algebraica del 100% de costos en `nulo_timing.py`:**
   $$R_{\text{timing}} = R_{\text{neto, real}} - E[R_{\text{neto, despl}}] = (G_{\text{real}} - C) - (E[G_{\text{despl}}] - C) = G_{\text{real}} - E[G_{\text{despl}}]$$
   Como los desplazamientos circulares conservan exactamente la rotación `C`, **`r_timing` mide timing BRUTO (cero fricciones)**!
2. **Descomposición exacta medida en `V3-M` (`16` orígenes `DESC+REP`):**
   - `RX` (exceso neto real): `Sh = +0.198 (t = +0.69)`, `+0.47%/año`.
   - `RT` (timing bruto sin fricción): `Sh = +1.291 (t = +4.47)`, `+2.97%/año`.
   - **`COST1` cancelada (`R1 - R2`):** **`+2.63%/año` (89% del `RT` aparente!)**.
   - **`RT_NET = RT - COST1` (timing neto operable):** **`Sh = +0.147 (t = +0.51)`, `+0.34%/año`**.
3. **No causalidad en `motor_v3_20261130.py`:** `RT` en `universo_v2.npz` fue calculado con `np.roll` circular sobre toda la historia `2006–2026`, por lo que usar `Msel = RT` en `seleccionar_con_topes(..., org)` mezcla perfiles de exposición de años futuros en la selección IS.
4. **Prueba directa de la hipótesis `MOTOR_V4` (con `6J` corregido, `16` orígenes):**
   - Seleccionar por `R_alpha` causal (señal desmediada): `RX = +0.160 (t = +0.55)`, `Alpha_desmed = +0.191 (t = +0.66)`, `RT_net = +0.211 (t = +0.73)`.
   - Seleccionar por `RT_NET`: `RX = +0.171 (t = +0.59)`, `Alpha_desmed = +0.144 (t = +0.50)`, `RT_net = +0.194 (t = +0.67)`.
   - **Conclusión:** **`V3-T` (`RX = +0.452, t = +1.57`) supera ampliamente a cualquier selector por timing o señal desmediada.** Se recomienda **descartar `MOTOR_V4`**.

---

## §4. Resolución de los pendientes M6 y M8 de Claude (`SHY` / bonos)
1. **M6 (`DESPL_MIN` en reglas lentas de `SHY`, `DESC+REP`):** medido en `60, 126, 252, 504` días:
   - `SHY_EMA20_100_LS`: `d60 = +0.41, d126 = +0.42, d252 = +0.45, d504 = +0.45`.
   - `SHY_TSMOM126_LS`: `d60 = +0.33, d126 = +0.36, d252 = +0.40, d504 = +0.39`.
   - `SHY_DONCH50_C_LS`: `d60 = +0.37, d126 = +0.38, d252 = +0.37, d504 = +0.41`.
   - `SHY_TOM_L`: `d60 = +0.85, d126 = +0.87, d252 = +0.90, d504 = +0.85`.
   → **`DESPL_MIN = 60` NO infló el timing de `SHY`** (en todo caso lo subestimaba en `0.03–0.06` Sharpe).
2. **M8 (efecto fin de mes en exceso de caja `K66`, solo `DESC+REP`):** en días `29..31` del mes el exceso diario escala monótonamente con la duración del bono:
   - `SHY`: **`+1.95 bps/d` (`t = +3.82`)** vs resto `4..24`: `-0.16 bps/d` (`t = -0.86`).
   - `IEI`: **`+5.73 bps/d` (`t = +3.97`)**.
   - `IEF`: **`+6.92 bps/d` (`t = +2.97`)**.
   - `TLT`: **`+10.73 bps/d` (`t = +2.17`)**.
   Es un patrón económico real de extensión de duración a fin de mes, operable directo en futuros `ZT/ZF/ZN/ZB` (familia `J07` de Tanda 5).

---

## §5. Bugs encontrados en `generador_viable.py` y `fabrica_sqx.py` (corregidos en este commit)
1. **Custodia fail-open en `edgelab/research/generador_viable.py:198` (`blo = np.where(u > FIN_ANALISIS, "DESC", blo)`):** convertía silenciosamente fechas `HOLDOUT` y `TERMINAL` en `"DESC"` si se llamaba `eventos_de()` con un dataset completo fuera de calibración. **Corregido:** ahora bloquea siempre `>= HOLDOUT_PRIMERA_SESION_INT` (`TERMINAL`) y sólo admite calibración `(20250731, 20260331]` cuando `calibracion=True` o la ventana recibida está contenida allí.
2. **Mecha de 1 vela en `falso_quiebre` (`generador_viable.py:180-182`):** `h[q] > Hr` y `Lr < c[q] < Hr` disparaban en la misma vela M1 `q`, inflando la frecuencia artificial de `AFS` a `4.596` eventos (`2,67` índices/día). **Corregido:** exige cierre de reentrada en una vela posterior (`q > q_out`).
3. **Tope `1.0 R` artificial en `viabilidad` (`generador_viable.py:275`):** truncaba `mov/r` a `1.0 R` aun en salidas por hora sin TP fijo (`objetivo=None`). **Corregido:** usa `objetivo` cuando existe y `5.0 R` en salidas por hora.
4. **`V2` obsoleta en `tools/fabrica_sqx.py`:** seguía marcando `viable` con `ratio >= 3,0` (`edge_req <= 0,33`). **Corregido sin romper `ADENDA_V3`:** se exponen columnas diagnósticas `edge_requerido` y `V2_honesta` (`<= 0,07`) en `viabilidad()`.

---

## §6. Por qué falló `G4` en `GEN-SESION2` y cómo lo resuelve el diseño multi-clase
En `GEN-SESION2`, las `9` plantillas se evaluaron sobre 4 clones de índices US (`NQ, ES, YM, RTY`, correlación de mercado **`ρ = 0,87`**), colapsando `4` mercados a **`N_eff ≈ 1,11`**. Proyectando las mismas reglas a **10 futuros multi-clase descorrelacionados** (`ρ = 0,15`):
- `AFS` pasa de `N_eff = 1.877 (MDE = 0.0299 > 0.0223)` a **`N_eff = 7.181 (MDE = 0.0153 ≤ 0.0223)` → PASA `G4` AGRUPADO**.
- Para las demás (`VCS`, `NDR`, `LNR`), el `MDE` se parte casi a la mitad (`0.066 → 0.035`), permitiendo alcanzar potencia con `K = 6–10` estrategias combinadas en canasta.

---

## §7. Validación histórica de procesos (`tools/validar_proceso_pasado.py`)
Medición causal por orígenes anuales (`DESC` estrictamente para SQX, `DESC+REP` con fix `6J` y K66 para Meta-Simulador):

| Proceso evaluado | Ventana / orígenes | Sharpe OOS (`exceso`) | `t` (`p 1c`) | `% orígenes +` | `Bayes P(Sh>0)` | Placebo (`10` sem.) | Veredicto compuerta |
|---|---|---:|---:|---:|---:|---:|---|
| **`V2_ref` (fix `6J`)** | `DESC+REP` (`16` orig, `144m`) | `0.334` | `1.16` (`0.124`) | `75.0%` | `0.814` | — | `PILOTO_CHICO` (`t < 1.645`) |
| **`V3-T` (fix `6J`, D1+H1)** | `DESC+REP` (`16` orig, `144m`) | `0.452` | `1.57` (`0.059`) | **`87.5%`** | `0.887` | — | `PILOTO_CHICO` (`t = 1.57 < 1.645`) |
| **`V3-T` SOLO `D1` (fix `6J`)** | `DESC+REP` (`16` orig, `144m`) | `0.452` | `1.57` (`0.059`) | **`87.5%`** | `0.887` | — | `PILOTO_CHICO` (idéntico a D1+H1!) |
| **`V3-X` (sel `RX`, fix `6J`)** | `DESC+REP` (`16` orig, `144m`) | `0.123` | `0.43` (`0.335`) | `62.5%` | `0.629` | — | `NO_LANZAR` |
| **`V3-M` (sel `RT_NET`, fix `6J`)** | `DESC+REP` (`16` orig, `144m`) | `0.171` | `0.59` (`0.277`) | `50.0%` | `0.664` | — | `NO_LANZAR` |
| **SQX T1–T3 (placebo emparejado, `edge <= 0.07`)** | `DESC` (`11` orig `2015..25`, `77m`, `92` estr.) | **`0.845`** | **`2.14`** (`0.016`) | **`90.9%`** (`10/11`) | **`0.922`** | **`P100` (`10/10` ganadas)** | **`APROBADO_LANZAR`** (cautela: `3.6` activos medios) |
| **SQX T1–T4 (`edge <= 0.07`, placebo pendiente T4)** | `DESC` (`11` orig `2015..25`, `77m`, `140` estr.) | `0.785` | `1.99` (`0.023`) | `72.7%` | `0.907` | Pendiente T4 | `APROBADO_LANZAR` (condicionado a placebos T4) |
| **SQX T1–T4 (sin filtro `edge <= 0.07`)** | `DESC` (`11` orig `2015..25`, `77m`) | `0.623` | `1.58` (`0.057`) | `72.7%` | `0.853` | — | `PILOTO_CHICO` |

**Lectura central:** el simulador histórico confirma cuantitativamente que **el proceso SQX filtrado por `edge_requerido <= 0,07` + topes (`≤ 2` activo, `≤ 4` arquetipo) + filtro `|corr| ≤ 0,50` + re-selección anual causal supera 10 de 10 semillas placebo emparejadas (`Sh = 0,845`, `t = 2,14`, `10/11` años OOS positivos)** aun cuando ninguna estrategia individual de SQX alcanzaba potencia estática en `DESC`. El siguiente salto lógico es completar los placebos de T4 y lanzar **Tanda 5 (`PROPUESTA_TANDA_5_ANTIGRAVITY.md`)** para expandir `activos_distintos_medio` de `3,6` a `7–9` sin perder control de costos.
