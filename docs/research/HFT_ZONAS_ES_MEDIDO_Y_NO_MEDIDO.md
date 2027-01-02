# Zonas HFT sobre ES — qué está medido y qué NO

> Pedido de Nico, 2026-08-20: *«hay que dejar bien claro y registrado lo que NO probamos,
> para no confundirnos y darlo por probado».*
>
> Este archivo se actualiza **en el mismo commit** que cualquier medición nueva sobre esta
> familia. Un resultado que no aparece acá no está medido, por más que alguien lo recuerde.

**Población de referencia**: oráculo `HFTZonesESPureV2Flat`, ES 03-26, 62 sesiones
pre-firewall (2025-12-22 → 2026-03-19), 9.486 zonas, 51,8 % bajistas / 48,2 % alcistas.
Snapshot congelado `runs/oraculo_espurev2flat_ES_snapshot.sqlite`, sha256 `a7dec2ee382c32ea`.

---

## MEDIDO — y muerto

| qué | resultado | alcance exacto |
|---|---|---|
| **Soporte / resistencia** | ~96 % de ruptura, invariante a los 12 parámetros | 6E, no ES |
| **Imán de zona / revisita** | cerrado en F2.7–F2.10 | 6E, 201 sesiones, 15.947 zonas |
| **Retorno a la zona** | pasa el 99,7 % de las veces; **control inválido** | ES Flat — ver retractación |
| **Tasa de volumen dentro → excursión** | ρ ≈ 0 dentro de sesión, terciles sin ordenar | ES V2 (población sesgada) |
| **Costo de cruce borde a borde** | **EQUIVALENCIA DECLARADA** por R3: +0,583 `ticks/ancho`, IC95 [0,000 · 6,250], IC90 dentro de ±7,91 | ES Flat, 7.058 pares, 62 sesiones. **Alcance: sólo el soporte común** — no cubre zonas anchas ni Asia/Europa (R2) |

### Retractación vigente (2026-08-20)
El control **«espejo»** de *retorno a la zona* y de *tasa de volumen* está **degenerado**.
Se construía a la misma distancia del precio de creación, del otro lado — pero la zona
*es* el rango del barrido que la crea, y el barrido termina adentro. Esa distancia tiene
mediana **1 tick** y el **39 %** de las zonas la tiene en **cero**: el espejo cae encima de
la zona. 630 de 1.601 pares daban valores idénticos.

**El «contraste ≈ 0» de esas dos mediciones no es evidencia de ausencia de efecto.**
Está garantizado por construcción. Ambas quedan **retractadas, no muertas**: hay que
re-medirlas con el control casi-zona.

Lo que **no** se retracta: el ρ ≈ 0 de la tasa de volumen se sostiene sobre la zona misma;
y el hallazgo de que una ventana de outcome de largo variable fabrica correlación con
cualquier variable de tendencia intradiaria no dependía del control.

### Retractación adicional — memoria de nivel (commit 59a9f28)
El «p<0,05 en el 71 % de las sesiones» del censo de contextos (`be21d35`) fue causado por
un bug de redondeo asimétrico: `np.round(mid)` colapsaba medios ticks sobre enteros en el
observado pero no en el nulo. Con el nulo corregido (`memoria_nivel_nulo_correcto`), la
fracción baja a **31 %** (18/59 sesiones). **El 71 % se retracta.**
Ver `docs/research/memoria_nivel_nulo_correcto.json`.

### Segunda retractación, del estimador — `RETRACTED_INVALID_ESTIMATOR_COUNT_OVER_B`
Entre `59a9f28` y el sellado de R1 circuló **p mediana 0,1775**. Ese número salía del
nulo corregido pero con el estimador `p = count/B`, que publica **p = 0,0 en 5 de 59
sesiones** — imposible con B remuestreos, donde el mínimo es `1/(B+1) = 0,00249`. Con
`(1 + count)/(B + 1)` (North et al. 2002) el valor sellado es **0,1796**. El 0,1775 se
conserva acá porque llegó a citarse en docs; **no se usa**.

---

## MEDIDO — e inconcluso

| qué | resultado | alcance exacto |
|---|---|---|
| **Memoria de nivel** `MEASURED_COMMITTED` | **p mediana 0,1796**, p<0,05 en **31 %** de las sesiones (18/59), contra el 5 % esperado. Enriquecimiento 6×, pero **sin estadístico global ni distribución nula conjunta**. **Pendiente: ni efecto ni nulo.** | ES Flat. Universo 62 → procesadas 62 → **elegibles 59** (3 excluidas: 20260216, 20260317, 20260319, todas con <10 zonas de ancho > 0). B=400, seed 20260820, `run_id 0e16a11b81dcb865`, código `056618f`, rerun limpio desde worktree detached |

**Denominadores, separados (ATJ-15).** El estadístico de números redondos usa las **62**
sesiones procesadas; el de memoria usa las **59** elegibles. No son el mismo denominador y
el artefacto ya no los colapsa en un único `n_sesiones`.

**Números redondos en ES** `MEASURED_COMMITTED`: por resto módulo 4, 0,2579 / 0,2465 /
0,2484 / 0,2473. El punto entero se lleva 25,79 % contra 25,00 % de la uniforme — exceso de
**0,79 pp**. El clustering masivo que la literatura documenta para otros índices **no está en
ES**, así que no es confundidor de la memoria de nivel. Verificado sobre el dato, no citado.

---

## R2 — el emparejamiento no es neutral `MEASURED_COMMITTED`

`docs/research/r2_matchability_es.json` · 9.235 zonas, 334.924 casi-zonas, 62 sesiones,
`run_id` en el artefacto. **Target-free: no mira outcomes.**

**El 18,3 % que no consigue control no es una muestra al azar.** Es sistemáticamente
distinto, y en la dimensión que más importa:

| covariable | matched | unmatched | SMD | KS |
|---|---|---|---|---|
| **ancho (ticks)** | 3,28 | **7,76** | **−1,067** | 0,546 |
| pasos | 181,5 | 298,0 | −0,841 | 0,392 |
| valid_steps | 176,4 | 289,1 | −0,837 | 0,388 |
| volumen total | 342,1 | 514,7 | −0,553 | 0,301 |
| ticks previos 5 min | 18.965 | 12.913 | +0,507 | 0,274 |

**13 de 17 covariables quedan fuera de |SMD| < 0,10.** El emparejamiento por ancho exacto
descarta preferentemente las zonas **anchas, largas y de mucho volumen**, porque una zona
ancha tiene pocas casi-zonas de su mismo ancho (1.020 candidatos de mediana contra 34).

**Y eso se proyecta sobre la fase**, porque en Asia/Europa las zonas son anchas:

| fase | cobertura | peso en matched | peso en unmatched |
|---|---|---|---|
| **asia** | **0,448** | 0,018 | **0,100** |
| **europa** | **0,531** | 0,026 | **0,102** |
| premarket | 0,719 | 0,037 | 0,065 |
| cierre | 0,736 | 0,045 | 0,073 |
| rth_pm | 0,849 | 0,496 | 0,394 |
| rth_am | 0,863 | 0,377 | 0,267 |

Asia pierde **más de la mitad** de sus zonas y pesa 5,5× más entre las descartadas.

### Tres propiedades del emparejamiento, medidas en vez de asumidas

| propiedad | resultado |
|---|---|
| **inestabilidad del greedy** | invirtiendo el orden cambia el **38,1 %** de las asignaciones; con permutación aleatoria, el **27,1 %** |
| **controles del futuro** | el **60,9 %** de los controles es POSTERIOR a su zona (el criterio usa \|Δt\|) |
| **sin reemplazo** | cuesta 525 pares (8.068 → 7.543); reutilización máxima 11 |

Separación temporal: p50 16,6 s · p95 **17,2 min** · máximo 30 min (el tope).
Sin candidato de su ancho: 215 zonas (2,3 %).

### Consecuencia, y no es menor

**El nulo agregado de H-ES-CRUCE-1 no representa a las zonas anchas ni a Asia/Europa.**
No demuestra que ahí haya efecto — obliga a **redefinir el soporte o limitar el estimando**.

Y golpea de lleno al borrador `H-ES-CTX-1`: su contexto primario `C1: RTH vs FUERA` se
justificaba porque fuera de RTH las zonas son más anchas. **Es exactamente la celda donde
el emparejamiento falla más, y falla por ancho.** Medir esa celda con este control sería
medir su cola angosta. `H-ES-CTX-1` sigue en `DRAFT_NOT_FROZEN`; esto agrega una razón
independiente a las cinco de la auditoría.

---

## R3 — el costo de cruce queda cerrado por equivalencia `MEASURED_COMMITTED`

`docs/research/r3_inferencia_cruce_es.json` · protocolo congelado **antes** de correr
(`R3_INFERENCIA_CLUSTERIZADA_PROTOCOLO.md`). Bootstrap de **sesiones completas**,
B = 10.000, seed 20260821, 7.058 pares en 62 sesiones.

| | valor |
|---|---|
| punto (`ticks_por_ancho`) | **+0,583** |
| IC 95 % | [+0,000 · +6,250] — **cruza cero** |
| sesión-ponderada | +1,650 — **mismo signo** |
| margen declarado | ±7,91 (5 % de la mediana del control) |
| IC 90 % | [+0,000 · +5,500] |
| **TOST** | ✅ **equivalencia** — el IC entra entero |

Es la primera vez en esta familia que un nulo se afirma **con margen** en vez de por
ausencia de significancia. Secundarias, todas cruzando cero: `ticks` +1,00 [0 · 14],
`ms` +0,00 [0 · 106], `volumen` +4,50 [0 · 22], `vol_por_ancho` +2,00 [0 · 11].

### Las cuatro sensibilidades, y la que hay que mirar

| variante | punto | IC 95 % | n |
|---|---|---|---|
| S1 orden inverso | +0,000 | [+0,000 · +4,550] | 7.083 |
| S1 permutado | +0,000 | [+0,000 · +5,167] | 7.063 |
| **S2 sólo controles anteriores** | +0,000 | **[−4,000 · +0,000]** | **2.778** |
| S3 con reemplazo | +0,000 | [+0,000 · +3,535] | 7.524 |
| S4 separación ≤ 5 min | +0,000 | [+0,000 · +3,500] | 6.043 |

**S2 es la que merece atención.** Restringir a controles **causales** —anteriores a su
zona— deja sólo 2.778 pares, porque el 60,9 % de los controles venía del futuro, y el
intervalo se **da vuelta**: pasa de [0 · +6,25] a [−4,00 · 0]. Los dos contienen cero y
los dos puntos son 0, así que el signo no cambia formalmente — pero la asimetría es
real y queda registrada. **Si alguna vez se quiere una versión live-compatible de esta
medición, S2 es la única admisible**, y sobre ella la evidencia es más débil.

### Tres límites que viajan con el resultado

1. **El soporte.** Sólo zonas con control: 81,7 %, ancho mediano 3,28 contra 7,76 de las
   excluidas. **No dice nada sobre zonas anchas ni sobre Asia/Europa.**
2. **El margen no es económico.** `ticks_por_ancho` cuenta operaciones por unidad de
   ancho, no dinero. Es relevancia práctica, no rentabilidad. Un margen económico exige
   reglas de entrada/salida, sizing, fricción estimada **para ES** y fills — nada existe.
3. **Procedencia.** El artefacto declara `arbol_limpio: false` con 20 archivos sucios:
   son **`.md` ajenos con diferencias sólo de fin de línea** (CRLF↔LF), verificado con
   `--ignore-cr-at-eol`. **Ningún `.py` entre ellos.** Se publica el hecho en vez de
   maquillarlo.

---

## Atlas F1 — construido `MEASURED_COMMITTED`

`docs/research/atlas_hft_es.json` · parquet `data/atlas/atlas_hft_es_full.parquet`,
22,3 MB, sha256 `fc5451704dee58e3…` (gitignorado: es dato, el hash lo hace trazable).

**370.631 filas, tres poblaciones con las mismas 39 columnas**, todas `PRE` o
`AT_EVENT`. Ninguna `POST`: no hay excursión, retorno, cruce, MAE/MFE ni P&L.

| grupo | n | ancho mediano | RV previa | dist. VWAP |
|---|---|---|---|---|
| ZONA | 9.231 | 3 | 36,1 | 68,1 |
| CASI | 334.915 | 1 | 32,4 | 62,8 |
| **S1_1MIN** | 26.485 | **9** | **20,7** | 47,9 |

**Observación que hay que registrar antes de usar S1 como control**: `S1_1MIN` es
estructuralmente distinto — **9 ticks de ancho mediano contra 3 de la zona**, y RV
previa **casi la mitad**. O sea que aparece en condiciones más calmas y con geometría
más grande. Usarlo como control sin emparejar repetiría el error que R2 acaba de medir
en el control casi-zona. **El emparejamiento de S1 es trabajo pendiente, no resuelto.**

Percentiles **expansivos** (bucket de 15 min, sólo historia previa, sin incluirse a sí
mismos): disponibles en el 99,7 % / 99,6 % / 98,2 % de las filas.

Declarado como no implementado, en vez de inventado: `scheduled_news`
**NOT_AVAILABLE** (falta calendario oficial), spread/depth/OFI y queue imbalance
**DEFERRED** (requieren BBO/L2), columnas BigTrap **BLOCKED** (no hay paridad sobre ES).

---

## H-ES-CTX-2 — el contexto no rescata la familia, y dos celdas quedan sin potencia

`docs/research/h_es_ctx2_condicionado.json` · `run_id fe483af4ad20e31a` ·
pre-registro congelado **antes** de correr. 7.057 pares, 62 sesiones, B = 10.000.

| celda | n | ses | punto | IC 95 % | **MDE** | p (Holm) | equivalencia |
|---|---|---|---|---|---|---|---|
| `pct_rv` bajo | 883 | 57 | +3,500 | [0,000 · +20,250] | **14,47** | 1,00 | ❌ sin potencia |
| `pct_rv` medio | 1.807 | 56 | +0,000 | [−2,667 · +0,667] | 2,38 | 1,00 | ✅ |
| `pct_rv` alto | 3.561 | 58 | +4,500 | [0,000 · +13,400] | **9,58** | 1,00 | ❌ sin potencia |
| primera 5 s | 4.767 | 62 | +2,500 | [0,000 · +9,750] | 6,97 | — | ❌ sin potencia |
| no primera | 2.290 | 59 | +0,000 | [0,000 · +5,000] | 3,57 | — | ✅ |
| TODAS | 7.057 | 62 | +0,667 | [0,000 · +6,250] | 4,47 | — | ✅ |

**Ningún contexto muestra efecto**: `p` de Holm = 1,00 en los tres terciles.

### Lo que el MDE evitó

Sin el MDE publicado antes, `bajo +3,500` y `alto +4,500` se leerían como *«hay algo
en los extremos»* y arrancaría una cacería. El MDE dice lo contrario: en esas celdas
**no se puede ver nada menor a 14,5 y 9,6**, contra un margen de 7,91. Los puntos no
son un hallazgo — son ruido dentro de un intervalo demasiado ancho.

La causa no es sólo el n: `alto` tiene 3.561 pares y aun así MDE 9,58. **Es
dispersión**: cuando el mercado está agitado, el costo de cruzar varía mucho más.

### La condición de cierre NO se cumplió

El pre-registro decía: *«los tres terciles dan equivalencia dentro de ±7,91 → el
contexto no separa nada y la familia queda cerrada»*. **Sólo uno de tres la alcanzó.**

Entonces, en estricto rigor: **la familia no cierra formalmente.** Tampoco muestra
nada. El estado correcto es **«sin efecto detectado, con dos celdas sin potencia
suficiente para afirmar equivalencia»**.

Cerrarla del todo exigiría **más sesiones** — es decir, otra exportación de oráculo
desde NT8. Es la restricción que P-53 ya había nombrado: **el límite es N, no el
modelo.**

---

## MEDIDO — y vivo
- **HFT-REV-EXP cortes (MNQ 09-25, 2026-09-26, exploratorio).** Exceso difuso de +1 a +3 pp en casi todos los cortes;
  ningún contexto concentra el efecto. **Replicado en 12-25 y 03-26:** los 9 cortes sostienen, pero son el exceso difuso de +1–3 pp, sin concentración.
  Ver `docs/research/HANDOFF_2026-09-26_HFT_REV_Y_ESPEJO.md`.
- **ESPEJO-SIM (MNQ 09-25, familia TBZX, exploratorio).** Con `minW` = 17, las vueltas parecidas al impulso completan el
  espejo +1,5 a +4,9 pp más que las poco parecidas (FDR de grilla). **Replicado en MNQ 12-25 y 03-26 (43/52; commit
  `079d2bd`, corrección 28/09: esta línea decía «sin replicar»).** El contraste parecidas − poco parecidas no depende del
  nulo; el «exceso sobre f» (+1–3 pp) sí, y f está sesgado +1 a +5 pp (Entrada 057): ese exceso no se sostiene. No operable en esa escala
  (costo/W ≈ 14 pp). Nulo al extremo de la vela sesgado: se usa el del cierre (enmienda 1).

- **HFT-REV-EXP (MNQ 09-25, otra familia, no ES — registrado acá por visibilidad, 2026-09-26).** Primer retorno a zonas
  `HFTZonesNQPureV4` `SCALED_FUNNEL_V1`: 29.635 zonas, 36 sesiones. Revierte 40 t el 26 % de las que vuelven, contra 25 %
  de la caminata aleatoria. Exceso sobre el control de nivel de +1 a +2,5 pp (IC excluye 0 en D ≥ 20; MDE ≈ 1,5 pp).
  Penetración mediana 6 t (≈ 50 % de W). Exploratorio, sin P&L. `docs/research/HFT_REVERSION_EXPLORATORIA_MNQ_20260926.md`.

| qué | resultado |
|---|---|
| **Paridad NT8 → Python** | 9.481/9.486 zonas EXACT (**99,95 %**); el residual son claves `start_ts` en ms degeneradas dentro de ráfagas de hasta 182 ticks en el mismo milisegundo |
| **El bug `isDown`-first** | confirmado y corregido: 8,1 % → 48,2 % de zonas alcistas |
| **El algoritmo corre sobre 1 tick** | `AddDataSeries(Tick, 1)`; el gráfico de 25 Tick es sólo dibujo |

---

## NO MEDIDO — y por qué importa decirlo

### Cosas que suenan medidas pero no lo están

1. **El estimando del costo de cruce sobre soporte completo.** R2 midió que el control sólo
   existe para el 81,7 %, sesgado a zonas angostas. Falta decidir entre: (a) restringir el
   estimando al soporte común y declararlo, (b) emparejar por ancho con tolerancia, o
   (c) usar un control distinto para zonas anchas. **No medido.**
2. **Retorno y costo de cruce CONDICIONADOS a contexto.** Todo lo medido es agregado sobre
   la población entera. La dispersión pareada del costo de cruce es enorme (p25 −704 /
   p75 +881 ticks) con mediana cero: la firma que P-55 describe como *dos efectos opuestos
   cancelándose*. **Un nulo agregado no es un nulo condicional.** El costo de cruce agregado
   es nulo sobre 7.542 pares, pero sin CI ni test formal de equivalencia. Pendiente:
   CI cluster-bootstrap con sesión como unidad y margen de equivalencia declarado.
3. **Cualquier cosa direccional sobre la población V2 original.** El 92 % bajista era el
   orden de dos `if`. Todo estadístico direccional calculado antes del parche mide eso.
4. **Los otros instrumentos.** Todo esto es ES 03-26. **Nada** se transporta a 6E, NQ o YM
   — ni el resultado, ni los costos, ni el presupuesto de multiplicidad.
5. **El holdout.** 2026-07-01 → 2026-12-31 intacto. Ninguna medición de esta familia lo tocó.

### Cosas que nadie intentó todavía

6. **Combinación con otros indicadores.** Hay catálogo (`aVolClusterPOI` con paridad
   medida, BigTrap2, TRAPs) pero **nunca se midió co-ocurrencia** con las zonas HFT.
   Distinción que hay que sostener: **co-ocurrencia** (¿pisan el mismo terreno?) es
   target-free y se puede medir ya; **«se complementan para atraer al precio»** es un
   outcome y va después, con contexto declarado.
7. **Zonas de otros parámetros.** Todo corre con los `SetDefaults` del `.cs`. No hay
   barrido de `MinPasos`, `MinSweepTicks`, `MaxPausaMs` ni ninguno de los otros.
8. **El lado de la zona.** Se mide la banda entera. Nunca se separó qué pasa al tocar el
   borde superior contra el inferior, ni contra la dirección del barrido que la creó.
9. **Ejecutabilidad.** Cero. No hay reglas de entrada/salida, ni sizing, ni fricción
   estimada para ES, ni fills. La cadena `geometría → información → P&L bruto → edge neto`
   está frenada en el primer eslabón.
10. **`aVolCellPOI2`**: paridad en FAIL (P-42), aparcada. No usar hasta resolverla.
11. **Zonas vivas al cruzar el firewall**: 0 en este oráculo, verificado. Pero si se
    regenera el oráculo con otra ventana, hay que volver a verificar.

### Cosas que el censo descriptivo SÍ está midiendo ahora (target-free, sin outcomes)

Tasa normalizada por actividad · fase de sesión con DST real · solapamiento ·
agrupamiento (Fano) · posición en el rango del día · régimen de volatilidad previo ·
distancia a VWAP/SMA20/SMA50/EMA9/EMA21 · persistencia entre sesiones.

**Memoria de nivel**: ya tiene resultado (inconcluso, ver «MEDIDO — e inconcluso» arriba).
No es target-free puro: el estadístico de concentración depende de la especificación del
nulo. La versión corregida (commit 59a9f28) condiciona por ancho y precios operados reales,
pero no por fase de sesión ni posición temporal.

**Ninguno de esos mira qué pasó después.** Ese es el punto: describir dónde la población
varía, para que los contextos se declaren informados y no a ciegas. En el momento en que
una de esas dimensiones se cruce con «y después el precio…», ese corte tiene que estar
**declarado antes**.

---

## Números que circulan y NO corresponden a esta población

Cuidado con estos, que vienen del censo sobre el oráculo **V2 original con el bug**
(23.863 zonas, 8,1 % alcistas) y **no describen** la población corregida:

- «202 zonas/sesión mediana»
- «54,4 % concentrado en 3 bloques horarios»
- «solape 1,6 %»
- «duración mediana 108 ms», «altura mediana 3 ticks»

La población Flat tiene **9.486 zonas en 62 sesiones**. Cualquier comparación contra
aquellos números compara dos poblaciones distintas.

## Anexo 2026-09-24: costo de ejecución condicionado al libro (EXEC-QI; no es HFTZones, se registra acá por la regla del mismo commit)

- **MEDIDO:** ahorro de orden pasiva frente a agresiva, por tercil de QI, T ∈ {5, 30, 120} s, en NQ, ES, GC y 6E L2 de julio y agosto, sobre una grilla uniforme de 1 s. Ver `MANIFIESTO_EJECUCION_QI_L2_20260924.md` §10.
- **NO MEDIDO:**
  - el ahorro en instantes de señal de una estrategia;
  - fills reales (sim de NT8);
  - liquidez oculta y cola real;
  - la confirmación en `P-NQL2-CONF` y en el holdout L2.

## Anexo 2026-09-24 (2): MM-QI y validación del agresor

- **MEDIDO:** provisión pasiva de liquidez con filtro de QI en NQ, GC, ES y 6E: **muerta** (24 variantes negativas, 0 % de sesiones positivas). Ver `MANIFIESTO_MM_QI_L2_20260924.md` §7.
- **MEDIDO:** agresor de `research-v2` contra el L2, en el solapamiento de junio. **NQ: 99 %** de acuerdo. **ES: 78–81 %**: no pasa el umbral del 90 %, porque la cotización pegada es posterior a que el trade consumiera el nivel. Ver `artifacts/aggressor_validation.json`.
- **NO MEDIDO:**
  - una corrección del agresor de ES que llegue al 90 % (se probaron la cotización del trade anterior y la anterior a la ráfaga; ninguna mejora);
  - market making con información adicional.

## Anexo 2026-09-25: TREND-MICRO

- **MEDIDO:** rupturas B1, B2 y B3 × filtros F0 y F3 (y F1/F2 en NQ) × 2R/4R, en ES y NQ, jul-2025 a mar-2026. **0 sugerencias.** Ver `MANIFIESTO_TREND_MICRO_20260924.md` §8.
- **MEDIDO:** la continuación de una expansión (B3) llega al target menos que un camino aleatorio (ES −3,4 pts, NQ −6,2 pts).
- **NO MEDIDO:** F1/F2 con muestra suficiente; ES con agresor válido; la pista NQ B2 F3 pre-registrada sola.

## Anexo 2026-09-25 (2): AGOT-EXT

- **MEDIDO:** divergencia de RSI (y de delta en NQ) en extremos de pivote, ES y NQ, 24 celdas: **0 sugerencias**. En la ruptura la divergencia **empeora** ir contra el extremo; en la confirmación no agrega nada. Ver `MANIFIESTO_AGOTAMIENTO_EN_EXTREMO_20260925.md` §10.
- **MEDIDO (lateral):** ir contra un extremo nuevo confirmado acierta menos que el azar en ES y NQ (persistencia a la escala del pivote).
- **NO MEDIDO:** la divergencia como salida o como filtro de otra familia; la pista "comprar el retroceso tras un máximo confirmado" pre-registrada sola.

## Anexo 2026-09-25 (3): TBZ-E2 en ES

- **MEDIDO:** la franja de expansión como área de patinaje (E0–E3 × 4 detecciones × target A/HVN; hacia B como secundaria) en ES, 181 sesiones: **0 sugerencias**. El acierto hacia A queda levemente **por debajo** de la geometría sola, y las franjas TBZ se revierten menos que un tramo común. Ver `TBZ_E2_PARAMETRIZACION_HOLISTICA_20260924.md` §8.
- **NO MEDIDO:** detectores por velocidad y volumen relativo como detección primaria; descriptores G2–G5 como filtros pre-registrados; L2 (G7); MES (en curso).

## Anexo 2026-09-25 (4): TBZX (impulsos por velas y distancia, afuera y reingreso) en ES

- **MEDIDO (exploración, 181 sesiones, 12 configuraciones, dos nulos):** el tiempo y el volumen afuera de la franja no se distinguen del nulo con la misma actividad previa (N-VOL). La excursión afuera, la penetración al reingresar, su velocidad y la llegada al borde opuesto A sí: en la configuración de Nico, 0,152 contra 0,094 llegan a A. Contra el fantasma a la misma hora el efecto era el doble: la mitad era volatilidad posterior al impulso. Más fuerte con estiramiento extremo respecto de las medias, poco volumen por tick y fuera de RTH (descriptivo). `docs/research/MANIFIESTO_TBZX_ESPEJO_20260925.md` §7.
- **NO MEDIDO:** nulo con el mismo estado de reversión; cortes emparejados por estiramiento; NQ; reserva abr–jun; ejecución.
- **MEDIDO (iteración 2, 25/09):** con los nulos N-REV (tramo del mismo tamaño que recién dio la vuelta) y N-VOLSTR (actividad y estiramiento) y la réplica en NQ. La llegada a A es robusta a la actividad en ES y NQ, y al estado de reversión sólo en ES (NQ: −0,007). El contexto de estiramiento no es propio de la franja (desaparece con el nulo emparejado). §9 del manifiesto.
- **NO MEDIDO:** selección de contrato canónica (`contract_regime`; difiere en 3 sesiones de ES y 2 de NQ); reserva abr–jun; ejecución.
- **MEDIDO (25/09, N-REVVOL, primario):** contra un tramo del mismo tamaño que recién dio la vuelta **y** con la misma actividad, la franja TBZX llega a A **menos** (−3,5 pts, sesiones positivas 26 %). El «espejo» era actividad más reversión. **Hipótesis muerta** en ES, exploración, con este detector.

## Anexo 2026-09-26: EVX (cruces EMA × VWAP) en MYM, YM, ES y NQ
- **MEDIDO:** E0 y E1. 0 de 448 celdas con información direccional frente al control de mismo estado (MDE ~0,5 ATR). El embudo se detiene en E1. `docs/research/MANIFIESTO_EVX_E0_E1_20260926.md` §6.
- **NO MEDIDO:** estado continuo «EMA de un lado» (en lugar del cruce); otras resoluciones (1 min); efectos menores que el MDE.
- **MEDIDO (26/09, VREV E1):** reversión al VWAP entrando en el **primer** alejamiento ≥ X ATR de vela de 25 ticks (X 2–6), con 4 confirmaciones y 2 stops, en MYM/YM/ES/NQ: llega al VWAP **menos** que el control de mismo estado (96/128 INFO−). **Alcance:** sólo esa variante. **NO MEDIDO:** reversión con alejamiento en escala diaria o por bandas σ, VWAP anclado, entrada tras agotamiento, confirmaciones de flujo/L2, velas de tiempo, filtros de régimen. Ver `MANIFIESTO_VREV_E1_20260926.md` §5–§6.
- **MEDIDO (26/09, VREV-A y VCONT E1):**
  - **Reversión al VWAP tras 4 disparos de agotamiento:** 0/96 INFO+.
  - **Continuación tras el primer alejamiento:** 8/96 INFO+, todas en el Dow (MYM/YM) con X = 6, pero con neto de costo negativo.
  - **Alcance por celda.**
- **NO MEDIDO:** agotamiento por flujo/L2, escala diaria, geometrías de más recorrido. `MANIFIESTO_VREVA_VCONT_E1_20260926.md` §6.
- **MEDIDO (26/09, AXF etapa A, NQ):** agotamiento por delta → barrido → reversión confirmada (256 detecciones × 3 filtros de tendencia × 2 horizontes). Rinde **menos** que el control de misma inercia (240 INFO− de 246 con evidencia; las 6 INFO+ son 50 eventos de una sola mitad). **NO MEDIDO:** absorción con eventos suficientes, L2, otras ventanas, ES y otros activos, salidas (etapa B no corrida por protocolo). `MANIFIESTO_AXF_NQ_20260926.md` §6.

## Anexo 2026-09-26 (2): IPC macro (acumulaciones de picos como imán) en ES 500t
- **MEDIDO:** etapa A, 28 celdas (alejamiento con momento temprano/tardío, regreso a zona virgen; k 2 y 4; dos detectores), contra C-SZ y C-SW. Reporte sha `59f9d855deff`, manifiesto `MANIFIESTO_IPC_MACRO_ES_500T_20260926.md`.
- **Estado:** 28/28 **SIN_POTENCIA** (519 eventos en 181 sesiones). Lo visible en las 5 celdas medibles: +0,09 contra nivel sin zona que se anula contra pico reciente; el regreso va en contra (−0,16 contra C-SW en la estricta). No hay candidato para B.
- **NO MEDIDO:** RTH vs ETH, otras escalas (2000t, tiempo), zonas entre sesiones, otros activos, primer pico.

## Anexo 2026-09-26 (3): IPC 25t (acumulaciones de picos como imán) en ES y NQ
- **MEDIDO:** etapa A, 144 celdas, contra C-SZ (nivel sin zona) y C-SW (pico reciente no superado, sin acumulación). Reporte sha `ff25451223b2`. Corrida anterior con fuga (`daa3b0f3bbd3`) invalidada.
- **Estado:** 32 INFO+, 23 pasan a B. El efecto sobrevive al pico reciente: ES k 4 último pico +0,155 [+0,12, +0,19] con n 1.335.
- **NO MEDIDO:** economía (B), estado continuo, banda completa, otros activos, holdout.

## Anexo 2026-09-28: IPC 25t, prueba de robustez (auditoría 046)
- **MEDIDO:** las 23 celdas de la etapa A + 5 D4 con zonas as-of, midquote, C-SW emparejado, volumen causal (reporte `f8e68b1a404b`). **0/23 sostienen: NO_ROBUSTO.** La corrección de controles con zonas futuras baja el efecto principal de +0,20 a +0,06; sobre midquote contra el pico reciente emparejado queda en −0,04.
- **NO MEDIDO (sigue abierto):** el resto del abanico IPC (otros eventos, objetivo sin barrera, penetración, estado continuo, escalas, IPC como componente o imán en espejos). Pista débil: ES k 8 último pico (+0,08 en midquote, no significativa).

### Anexo 28/09 — nulo del espejo y contextos L2 NQ
- **MEDIDO (sintético, target-free):** P(completar)=f **no** es el nulo correcto con velas 100t, toque por mecha y horizonte
  censurado: sesgo sobre resueltas de +1 a +25 pp (`tools/espejo_nulo_sintetico.py`). Nulo retirado del pre-registro
  ESPEJO-NICO-100T; su reemplazo es decisión de Nico. Entrada 057.
- **Corregido (integridad, no resultado):** extractor L2 NQ con 0 minutos elegibles por cruce transitorio intra-lote.
  20260626: 1021/1381 minutos elegibles tras el fix. **NO MEDIDO todavía:** los climas L2 NQ (extracción en curso).
- **Decisiones de Nico 28/09:** (1) nulo del espejo = simulado (enmienda N1, `edgelab/research/espejo_nulo.py`, 5 tests
  con probabilidades conocidas); **NO MEDIDO** sobre datos reales, el pre-registro sigue en STOP. (2) NT8 canónico
  prospectivo (`DECISION_PROVEEDOR_CANONICO_NT8_20260928.md`); lo medido con Lucid queda etiquetado Lucid.
  (3) libro L2: un cruce (preapertura CME) ya no vacía el libro; 20260626 pasa de 1021 a 1371/1381 minutos elegibles.
- **MEDIDO 28/09 — ESPEJO-NICO-100T descubrimiento (ES, 181 sesiones, 1.942 eventos, nulo N1, midquote):** 0/8 pruebas
  sobreviven; P2 negativa en 3/4 celdas; MDE 0,07–0,16. Sin replicación. `RESULTADO_ESPEJO_NICO_100T_DESCUBRIMIENTO_20260928.md`.
- **PROVISIONAL 28/09 — ESPEJO-VOLLIMP-100T (ES, 3.863 eventos, 24 pruebas):** 0/24 sobreviven BH; la de p menor (R-VL x=0,75
  otros, −0,12, p 0,038) va en contra. **Ambas corridas del espejo usaron un pool del nulo que incluía la vela del evento
  (auditoría 059)**: son descriptivas hasta re-correr con el pool corregido (decisión de Nico).
- **Re-corrida 28/09 con pool del nulo corregido (OK de Nico):** ESPEJO-NICO 0/8 (árbol limpio, cambios ≤ 0,002);
  VOLLIMP 0/24 (menor p: R-VL x=0,75 otros −0,12, p 0,042, en contra; árbol marcado dirty sólo por `tools/ipc_nivel.py`
  sin trackear, no importado). Las dos dejan de ser provisionales: **sin efecto detectado**, con el alcance de sus actas.
- **IPC-NIVEL v2 (target-free, 28/09):** ≥ 3 visitas separadas por salidas ≥ 14 t; **picos monótonos** (un piso no hace
  mínimos más bajos que el anterior, un techo no hace máximos más altos; los 10 grupos de Nico lo cumplen sin excepción);
  paso ≤ 2 t contra el pico anterior (3 t desde la 3.ª visita); zigzag fino R = 6 t; ≤ 200 velas entre picos; misma sesión.
  Cubre 9/10, precisión 18 % → tanda ✓/✗ en MES feb-2026. **NO MEDIDO:** ningún desenlace.
- **IPC-NIVEL v2 validada por juicio (28/09):** Nico juzgó 121 detecciones de MES feb-2026 (fuera de la muestra de
  ajuste): 99 ✓ / 22 ✗ = **82 % de acuerdo**. Los ✗ tienen menos picos (mediana 3 vs 4) y duran menos (110 vs 165 velas);
  salida y deriva no distinguen. Variante estricta **IPC-N4** (≥ 4 picos): 90 % (70 ✓ / 8 ✗), pierde 29 ✓.
  Definición congelada: v2 como principal, N4 como variante. **NO MEDIDO:** ningún desenlace.
- **MEDIDO 28/09 — IPC-NIVEL-MES descubrimiento (MES 25t, 171 sesiones, 3.381 zonas, árbol limpio):** 1/8 sobrevive y
  va **contra el imán**: el techo v2 se barre 6,2 pp menos que un pivote suelto emparejado (IC 90 % [−8,8; −3,5]).
  Pivotes sueltos se barren ~5 pp más que el azar; las zonas no. Candidato a confirmación abr–jun (Lucid) en ese sentido.
  `RESULTADO_IPC_NIVEL_MES_DESCUBRIMIENTO_20260928.md`.
- **MEDIDO 28/09 — IPC-NIVEL-REGRESO (MES, 2.214 regresos vírgenes):** 1/36 sobrevive (piso, cerca + poco volumen: −6,8 pp
  vs pivote suelto); techo igual −7,2 (p 0,008, no pasa BH). Lejos + mucho volumen: sin diferencia. No hay imán.
  `RESULTADO_IPC_NIVEL_REGRESO_MES_20260928.md`.
- **MEDIDO 28/09 — IPC-NIVEL × densidad HFT (MES):** 0/16; la cercanía/densidad de zonas HFTZonesNQPureV4 (sin paridad
  validada) no discrimina barrido vs resistencia del nivel. `RESULTADO_IPC_NIVEL_HFT_MES_20260928.md`.
  Con desgaste por comercio del visor (umbral 100; sensibilidad 35 y 500): también 0/16 en las tres.
  **Estado: exploratorio, diseño a revisar con Nico en el visor. No es una muerte del cruce IPC × HFT.**
- **MEDIDO 28/09 — PIVOTES-BARRIDO-MES (censo, 272.331 pivotes):** en la confirmación los pivotes se barren **como el azar**
  (techo −0,8 pp, piso +0,2). El +5 pp del control C-PIV del IPC-NIVEL era selección del evento de control. Sólo la
  distancia separa (+1,7 a +2,6 pp, sin relevancia económica). **Corrige LES-PIVOT-SWEPT-20260928.**
  `RESULTADO_PIVOTES_BARRIDO_MES_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-CONT-100T ES (Kaggle, Lucid, nulo corregido):** 0/1.035 celdas; exceso ≈ 0 en todos los niveles.
  El R bruto negativo de la continuación es mecánica de entrada (toque por mecha), no reversión. Corrige la lectura de
  CONT-TPSL ES 25t. `RESULTADO_ESPEJO_CONT_100T_ES_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-CONT-100T YM:** 7/1.050 sobreviven, todas TP/SL 0,25/0,25 W con VWAP/EMA a favor: exceso +1,2–1,7 % W,
  R bruto negativo (−0,025 W). Pista chica, no rentable. `RESULTADO_ESPEJO_CONT_100T_YM_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-CONT-100T NQ:** 71/1.050 sobreviven, todas TP 0,25 W en casi cualquier filtro; R bruto negativo.
  Sospecha de residuo del nulo en TP chicos (también en YM): pendiente control empírico. `RESULTADO_ESPEJO_CONT_100T_NQ_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-CONT-100T MES (NT8):** 4/1.020 sobreviven, todas negativas (nivel 5, VWAP en contra / ineficiente).
  Igual que ES: la continuación no supera al azar. `RESULTADO_ESPEJO_CONT_100T_MES_20260928.md`.
- **MEDIDO 28/09 — Contextos L2 NQ: PASS** (cobertura 100 %, semillas ≥ 0,958, sin concentración horaria; hora sola no
  predice el clima). Deriva en el roll a vigilar. Habilitados como filtro en jul–sep (desarrollo), confirmación oct+.
  `RESULTADO_CONTEXTOS_L2_NQ_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-REV-100T ES:** el cruce hacia B llega MENOS que el azar (−1 a −4 pp), sobre todo con overshoot
  bajo; TP/SL de reversión R bruto negativo. Contrario a NQ parcial. `RESULTADO_ESPEJO_REV_100T_ES_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-REV-100T GC (sin feb-2026):** cruce hacia B sin efecto; **TP/SL de reversión 2 W / 1 W: R bruto
  +0,026 W (≈ +3,6 t), exceso +0,106, sobrevive** (n 2.103). Primer R bruto positivo que sobrevive. Candidato a
  confirmación abr–jun con fricción GC propia. `RESULTADO_ESPEJO_REV_100T_GC_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-CONT-100T MYM (NT8):** 41/1.050; TP 0,25 positivos en cualquier filtro (patrón sospechoso del nulo)
  y contra-tendencia negativa; R bruto negativo. `RESULTADO_ESPEJO_CONT_100T_MYM_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-CONT-100T MNQ (NT8):** 1/1.050 (VWAP a favor, TP 0,25), R bruto negativo. **Continuación tras el
  espejo cerrada como edge en 6 instrumentos y 2 proveedores.** `RESULTADO_ESPEJO_CONT_100T_MNQ_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-REV-100T YM:** 0 sobreviven; cruce y reversión en el azar. `RESULTADO_ESPEJO_REV_100T_YM_20260928.md`.
- **MEDIDO 28/09 — ESPEJO-REV-100T NQ, re-corrida con sesiones sorteadas (disjunta de la primera):** el primer 25 % del cruce
  hacia B vuelve a superar al azar (+2,2 a +2,9 pp; overshoot medio +3,7 a +4,6 pp); 75–100 % en el azar. Se repite en
  dos muestras sin sesiones en común. Opuesto a ES; nulo en GC y YM.
- **MEDIDO 28/09 — Control empírico GC reversión:** TP 2 W / SL 1 W, R espejo +0,023 vs R azar −0,055 → exceso empírico
  **+0,078 W [+0,042; +0,119]**. El candidato sobrevive; el nulo sobreestimaba (+0,101). Siguiente: fricción GC y confirmación.
- **MEDIDO 28/09 — Control empírico NQ continuación:** el nulo simulado está sesgado +1,2 % de W en TP 0,25 (también en velas
  al azar) y −2 % en TP amplios. Las celdas «sobrevivientes» de TP 0,25 en NQ/YM/MYM/MNQ son mayormente sesgo del nulo.
  El exceso se lee contra el control empírico.
- **MEDIDO 28/09 — Control empírico ES continuación:** exceso empírico ≈ 0 en todas las celdas (cierre confirmado); el nulo
  simulado sesgado hasta +0,108 W en TP 2/SL 1 en ES (−0,02 en NQ, +0,025 en GC): el sesgo depende del instrumento.
- **MEDIDO 29/09 — GC P1/P2:** control emparejado +0,080 W [+0,035; +0,123] pero **no sobrevive max-T de 30 celdas**
  (t 2,93 < 3,09); llenado tick a tick degrada −0,034 W por trade → R neto esperado ≈ −0,01 W. **No pasa a confirmación.**
  Bid/ask de Lucid en GC sospechoso (spread mediano 4 t). `RESULTADO_GC_P1_P2_20260929.md`.
- **MEDIDO 29/09 — NQ-CRUCE25-CLIMA (desarrollo A3, NT8 jul–sep, 35/40 sesiones de evaluación con velas):** cruce al 25 %
  con entrada al cierre de señal vs control del mismo clima: **0/12 celdas sobreviven max-T** (t crít 3,17). *calm* −1,7 pp
  (t ≈ −1,9), *toxic* +7 a +9 pp (MDE 0,125), global −1 a −2 pp: el +2–4,6 pp de Lucid no aparece con esta convención.
  **NO MEDIDO:** 10/09 y 15–18/09 (sin ticks NT8), deriva de roll (sólo 3 sesiones post-roll). `RESULTADO_NQ_CRUCE25_POR_CLIMA_L2_20260929.md`.
- **MEDIDO 29/09 — Contextos L2 ES (NT8 jul–sep, 16+32 sesiones):** **STOP** por inestabilidad de semillas (0,61 global;
  normal 0,21, volatile 0,05). Cobertura 100 %, no es sólo-hora. ES queda sin climas. Etiquetas de diagnóstico publicadas.
  `RESULTADO_CONTEXTOS_L2_ES_20260929.md`. **NO MEDIDO:** dos regímenes (calm/toxic) como hipótesis propia.


## Anexo 29/09 — IB→VWAP / PMH-PML en NQ (no HFTZones; registrado por visibilidad)

- **MEDIDO:** sandbox, NQ NT8 v1 Q3, 56 sesiones catalogadas, reglas congeladas sin L2. IB→VWAP: 5 trades, +0,7211 R después de 2 ticks, antes de comisión: **INCONCLUSA por muestra**. PMH/PML: 36 trades, −0,0687 R; media observada negativa, no significancia demostrada.
- **NO MEDIDO:** inferencia max-T conjunta (gate previo exige ≥30 trades en ambas y falla IB), fills/latencia/comisiones reales, confirmación, otras reglas y filtros. No decir “0/2 sobreviven”: no hubo test familiar calculado.
- Acta: `RESULTADO_IB_VWAP_PMH_PML_NQ_20260929.md`; código/preflight previo `01dd9a5…`, 41 ejecuciones auditadas independientemente contra raw ticks. Holdout intacto.
- **MEDIDO 29/09 — TOXIC-ES-1 (capa toxic de ES, target-free):** **FAIL por deriva** (13,3 % → 8,4 % entre mitades de
  evaluación, IC excluye 0; semana 37 al 4,5 %). Persistencia, hora, concentración y nivel vs entrenamiento: PASS.
  La capa no se usa. `RESULTADO_TOXIC_ES_1_20260929.md`. **NO MEDIDO:** si la caída es mercado o deriva del score.


## Anexo 29/09 — revisión ES/NQ L2 y nueva idea espejo × IPC (sin nuevos outcomes)

- **MEDIDO target-free:** auditoría de 1.509 intervalos ES; 48 sesiones, 65.134 minutos; evaluación 32 sesiones y 43.238 minutos, reconciliados contra gate report. Toxic: 402 rachas y 4.666 minutos en evaluación. Sin solapamientos; 7 huecos internos conservados.
- **AUDITADO en código:** la compuerta de semillas compara argmax HMM base, antes de sticky/overlay. Toxic es un overlay de estrés independiente de la semilla HMM. Su determinismo no prueba utilidad ni estabilidad temporal. El STOP ES cuatro climas NO se levanta; calm no equivale a no-toxic.
- **NO MEDIDO:** validación temporal del overlay aislado, costo/riesgo incremental, nuevos outcomes ES/NQ, espejo × IPC y veto imbalance. NQ 0/12 max-T conserva alcance de cruce25/entrada al cierre/control del mismo clima.
- **DISEÑO PARA NICO:** `INVESTIGACION_ES_NQ_L2_ESPEJO_IPC_20260929.md`; revisión anotable de la captura (sin precios/timestamps, no tanda ciega certificada) en plantilla `viewer/nt8_bridge/reviews/espejo_ipc_capture_review.html`. No sustituye al visor único; IPC antes de A, entradas parciales online, imbalance por definir.
- Evidencia reproducible: `artifacts/es_nq_ipc_review_20260929/evidence.json`, herramienta `tools/diagnose_es_context_intervals_20260929.py`. Holdout intacto.
- **MEDIDO 29/09 — CLIMA-NQ-EST-1 (estabilidad temporal de los climas L2 de NQ, target-free):** calm/normal/volatile
  **FAIL** (calm 15 % en W31 → 91 % en W39; normal y volatile colapsan); **toxic PASS** (9,9 % vs 9,5 % entre mitades).
  El modelo de 4 climas NQ no es usable; sólo el binario toxic/no-toxic. La lectura por calm/normal/volatile de
  NQ-CRUCE25-CLIMA queda sin sentido. `RESULTADO_CLIMAS_NQ_ESTABILIDAD_20260929.md`.


## Anexo 29/09 — IPC híbrido MNQ v0.1 (borrador geométrico; no HFTZones)

- **LEÍDO:** IPC NQ de `tools/ipc.py`/`peaks_rule.py` y familia IPC-NIVEL de `tools/ipc_nivel.py` (referencia MES; no confundir con calibración MNQ). Originales y parámetros congelados sin cambios.
- **IMPLEMENTADO, SIN CALIBRAR:** detector MNQ con evidencia `picos + 2*(visitas-1) >= 6`, al menos 3 picos: 6/1 densa, 4/2 mixta, 3/3 separada. IDs independientes; varias zonas pueden coexistir. `docs/research/IPC_MNQ_HYBRID_DRAFT_20260929.md` y JSON.
- **MEDIDO sólo en sintético:** 18/18 pruebas PASS en sandbox y disposición del repo; invariancia de eventos por prefijos, confirmación tardía, cortes de sesión/huecos, ancho limitado, simetría, dos niveles activos simultáneos, bundle intacto e índices fuente. `artifacts/ipc_mnq_hybrid_20260929/evidence.json`.
- **NO MEDIDO:** censo real MNQ y cantidad de zonas por sesión, acuerdo con Nico, sensibilidad, paridad visual causal, espejo × IPC, imbalance, imán y rentabilidad. No hay bundle canónico MNQ en este sandbox; no se reemplaza con NQ. Holdout intacto, outcomes_computed=false.
- **LÍMITE:** eventos CREATE/UPDATE/CLOSE registran disponibilidad causal; snapshot final de zonas sólo para revisar geometría. No usarlo para afirmar IPC antes de A. Replay causal del visor único pendiente; ejecución local target-free documentada para Antigravity.
- **NO MEDIDO 29/09 — IDEA IPC-DIRECCIÓN (MNQ híbrido v0.1):** la escalera de picos anticiparía la dirección de salida.
  Registrada, no ejecutada; requiere bajar densidad (≈ 700 zonas/sesión) y pre-registro. `IDEA_IPC_DIRECCION_ESCALERA_20260929.md`.
- **NO MEDIDO 29/09 — IDEA ES-ESCALONADAS (3–4 picos) + entrada en retroceso:** geometría de 45 marcas de Nico y
  detector ajustado (F1 0,49), pendiente de juicio ✓/✗. Sin outcomes causales. `IDEA_ES_ESCALONADAS_ENTRADA_RETROCESO_20260929.md`.


## Anexo 29/09 — ES-ESCALONADAS: auditoría de precongelamiento (sin retornos)

- **SNAPSHOT, NO CONGELAMIENTO OPERATIVO:** PLANAS/EMPINADAS v2 y confirmación por precio 2 ticks registrados con hash de parámetros y de `escalonadas_det.py`/`peaks_rule.py` en `ES_ESCALONADAS_SNAPSHOT_PRECONGELAMIENTO_20260929.json`; originales y visor intactos.
- **MEDIDO sólo sintético:** 128 caminos (64 semillas × 2 familias), 101 detecciones, 0 discrepancias de campos de detección frente a sus prefijos. Referencia AST sin JIT; no certifica CLI completo, precio intravela ni fills. `artifacts/es_escalonadas_audit_20260929/synthetic_evidence.json`.
- **BLOQUEOS:** `det_t` copia `candles.time` sin contrato de apertura/cierre ni timestamp del cruce; `det_precio` es umbral, no fill; geometría final no es estado al disparo. Faltan bundle/ticks fuente, proveedor, sesiones canónicas, versión por tanda de juicios y paridad detector/visor. `AUDITORIA_PRECONGELAMIENTO_ES_ESCALONADAS_20260929.md`.
- **NO MEDIDO:** retornos, costos, MDE/test familiar, réplica, defensa L2. Manifiesto + OK de Nico siguen obligatorios. No se publicaron capas ni resultados derivados de geometrías con proveedor sin verificar; sólo código/configuración existente y sintético. Holdout intacto.
- **MEDIDO 30/09 — ES-ESCALONADAS feb-2026 (32 celdas, replay tick a tick):** R neto y bruto negativos en las 32.
  Contra control: velas 0/16; precio 6/16 sobre max-T, atribuibles a la mecánica de entrada stop (el control entraba a
  mercado: falla de diseño). Sin edge; réplica de marzo no abierta. `RESULTADO_ES_ESCALONADAS_202602_20260930.md`.
  **NO MEDIDO:** control con misma mecánica stop; filtro de tendencia; defensa L2 (sólo jul–sep).
- **MEDIDO 30/09 — ES-ESCALONADAS v2 ene-2026 (180 celdas: stops amplios, V-shape, BE, tendencia; control misma
  mecánica):** **0/180 sobre max-T**; el filtro de tendencia empeora todo. **Familia cerrada en ES** con ese alcance.
  `RESULTADO_ES_ESCALONADAS_V2_202601_20260930.md`. **NO MEDIDO:** marzo (no abierto), defensa L2, otros activos.
- **MEDIDO 30/09 — MNQ escalonadas (ES ×4,5, confirmación por precio) · posición visual SL 5 t / TP 10R / BE 2R, feb-2026
  (1.720 zonas; caso elegido mirando el gráfico, sin control):** velas como el visor +0,487 R/op (réplica exacta del
  tablero); ticks sin costos +0,371; ticks con bid/ask sin comisión −0,226; con comisión 1,5 t −0,526; con 3 t −0,826.
  El spread solo se come ≈ 0,6 R con un stop de 5 ticks. `tools/escalonadas_posicion_visual.py`, `es_escalonadas/posicion_visual_MNQ_*`.
- **MEDIDO 30/09 — MNQ escalonadas a otras escalas (exploración, feb-2026, sin control, SL escalado del caso visual,
  TP 10R, BE 2R, comisión 3 t):** 150t (185 zonas, SL 14): velas +1,05 · ticks sin costos +0,88 · **con costos +0,25 R/op**
  (PF 1,29, DD 26 R). 500t (51 zonas, SL 26): +0,28 · +0,06 · **−0,37** (deslizamiento de entrada ≈ 3 ticks). Primera
  variante con neto > 0, pero elegida mirando febrero, n chico y sin control: **no es evidencia**; va a la grilla
  pre-registrada (descubrimiento enero, réplica marzo).
- **MEDIDO 30/09 — MNQ-ESCALONADAS-ESCALAS (648 celdas: 6 entradas × 3 escalas × SL/TP/BE; ago-2025..ene-2026, 175
  sesiones, tick a tick con costos y control):** **0/648 sobre max-T**. 25t negativo en todo; 150t ≈ 0 neto; 500t sin
  potencia. Marzo no abierto. `RESULTADO_MNQ_ESCALONADAS_ESCALAS_20260930.md`. **NO MEDIDO:** defensa L2 (jul–sep),
  marcas propias de MNQ, filtros.
- **MEDIDO 30/09 (exploratorio) — espejo × picos antes de A, ES ene-2026, 80 espejos juzgados a ciegas por Nico:**
  continuación más allá de A: «con picos» (25) peor que «sin picos» (55) en las 4 celdas (−0,20 a −0,83 R).
  `IDEA_ESPEJO_X_PICOS_ES_20260930.md`.
- **MEDIDO 30/09 — Contextos L2 MES y MNQ:** ambos **STOP** por semillas (MES 0,56; MNQ 0,71 con calm 0,98 y
  normal/volatile 0,45/0,31). Sin climas de 4 estados en ES, MES ni MNQ. `RESULTADO_CONTEXTOS_L2_MES_MNQ_20260930.md`.
  **NO MEDIDO:** estabilidad temporal de *toxic* en MES/MNQ.


### GC L2 a precio fijo — piloto P0, 30/09/2026 (R02 / I-3)

- **MEDIDO (mecánico, sin retornos):** dos ejemplos privados GC NT8 de Kaggle v2,
  cuatro parquet reconciliados. 863.066 caídas netas de tamaño a precio fijo; 39.020
  con prints compatibles previos; 14.100 recuperaciones observadas en ≤5 s y hasta
  ≥70 % del tamaño previo. Son episodios compatibles, **NO icebergs ni absorción
  confirmada**. Publicación causal al observar recuperación; no backdating.
- **MEDIDO (QA):** 12/12 unit tests del tracker; sin errores de grilla/filas/reloj
  relativo en los cuatro archivos. 34 grupos de inicialización inválidos excluidos
  antes del primer LAST del archivo corto. Conteos y censuras reconciliados.
- **NO MEDIDO:** utilidad como filtro, controles negativos emparejados, defensa
  efectiva, transferibilidad ES/MNQ, cola/fills, retornos y costos. MBP no proporciona
  IDs de orden; reloj absoluto de estos manifiestos sin certificar. No se rescatan
  climas STOP ni se modifica la validación MNQ en curso. Holdout intacto.
- Plan, código, evidencia y acta: `PLAN_GC_L2_PRECIO_FIJO_P0_20260930.md`,
  `tools/gc_l2_fixed_price_probe.py`,
  `artifacts/gc_l2_fixed_price_p0_20260930/evidence.json`,
  `RESULTADO_GC_L2_PRECIO_FIJO_P0_20260930.md`. Raw y episodios con precios quedan
  privados. Retornos requieren manifiesto/pre-registro + OK de Nico.


### GC L2 P1 — controles históricos y traspaso local, 30/09/2026

- **MEDIDO (descriptivo mecánico, continuación P0 R02/I-3):** controles históricos
  1:1 sin reemplazo ni selección por desenlace, mismo lado y bandas de profundidad,
  tamaño, caída y actividad. 3.992 y 31.577 pares;
  recuperación observada / todos los pares: 29,5 % vs
  37,0 % y 38,0 % vs
  45,5 % (positivos con prints vs control sin prints).
  **No mayor recuperación con prints**, no inferencia causal/predictiva, censuras incluidas.
- **MEDIDO (QA):** reproducción exacta P0; 12 tests nuevos, dos prefijos reales
  invariantes y balances independientes. Pérdida puntual de diez niveles visibles
  [10,5] cerró 15 episodios no positivos en 20260615, sin alterar los eventos P0.
- **MEDIDO (feature descriptiva):** recuperación previa al mismo precio en 60 s:
  127/1.282 y 3.347/12.818. No significa iceberg ni defensa efectiva.
- **NO MEDIDO:** persistencia/defensa incremental, utilidad en señales, ES/MNQ,
  retorno/fills/costos. Controles P0 antes pendientes quedan medidos aquí bajo
  este alcance; no confirmación independiente (mismos dos ejemplos).
- Acta `RESULTADO_GC_L2_CONTROLES_P1_20260930.md`; plan homónimo; código
  `tools/gc_l2_historical_controls.py`; evidencia `artifacts/gc_l2_controls_p1_20260930/`.
  Visor, datos y adapter propios ES/MNQ pendientes para Claude local:
  `HANDOFF_LOCAL_CLAUDE_GC_L2_P1_20260930.md`. No se lanzó otra sesión.
  Nada de retornos sin manifiesto + OK; nada de raw público; holdout intacto.


### MNQ escalonadas × L2 — preparación nube, 30/09/2026

- **PREPARADO / NO MEDIDO EN MNQ REAL:** emisor incremental de PLANAS150t,
  confirmación precio ES×12,42 (X25/max_step25/min_pull62), cierre de vela/grupo
  como disponibilidad conservadora; distinto del fill intrabar previo.
- **MEDIDO (QA técnica):** 19 tests, paridad geométrica por prefijos sintéticos;
  exporter smoke GC9.000 grupos, 7 velas150t y0 señales (NO evidencia MNQ).
  Schema nativo sin price, hashes, overlap/reset, features null y landmarks causales.
- **NO MEDIDO:** utilidad/filter support de MNQ, fills/costos/retornos, persistencia
  de defensa. Raw L2 MNQ no encontrado en Kaggle conectado; está en la PC.
  Exporter `tools/mnq_l2_prepare.py` + handoff de UN comando; no trabajo de diseño
  pendiente para Claude. Nuevo filtro2 recoveries10s es propuesta, no validado.
- **BORRADOR, requiere OK antes de outcomes:**
  `BORRADOR_MNQ_ESCALONADAS_L2_20260930.md`; preparación
  `PREPARACION_MNQ_ESCALONADAS_L2_20260930.md`;
  `HANDOFF_MNQ_L2_UN_COMANDO_LOCAL_20260930.md`. No hay runner financiero aprobado.
- **IDEA separada / NO MEDIDA:** segundo impulso B→A, landmark50 % con L2;
  helper `tools/mirror_landmark.py` no detecta A/B ni predice precio.
  Todos los intentos, no sólo espejos completos;
  `IDEA_ESPEJO_L2_LANDMARK_50_20260930.md`. Semántica por confirmar.
- Climas STOP no rescatados; visor/raw no modificados; nada de retornos ni holdout.


### MNQ primera sesión L2 + requisito de potencia + GC pendiente, 30/09/2026

- **MEDIDO (QA target-free MNQ real, 20260629):** procedencia adjunto/código CRLF exacta, 19.569 velas150 y31 señales reproducidas. Raw hashes sólo recibo local, no rehash independiente de raw en nube.
- **MEDIDO (soporte propuesto en decisión V1):** 26 nivel fuera top10, 3 visible false, 1 visible true, 1 libro no disponible =31. 27 máscaras null; NO false. Libro válido18.870/19.569 velas; 699 ausentes, causa por racha pendiente.
- **STOP V1 PUBLICACIÓN LIVE:** reconoce fin de grupo al observar fila siguiente pero etiqueta disponibilidad al grupo viejo. No seguir52 ni calcular fills/outcomes así. V1 congelado; V2 candidato separa snapshot/publicación/observación pre-pico y asociación posterior, requiere opt-in explícito.
- **MEDIDO QA V2:** 5 tests; smoke GC9.000 grupos/7velas/0señales, prefijo4velas publicadas idéntico. NO validación V2 MNQ ni adaptación GC.
- **NO MEDIDO:** persistencia útil, retorno/costos, potencia económica/MDE, soporte de V2 en MNQ. Nico exige suficientes señales OBSERVABLES e independientes; no ajustar por ganancias.
- **GC PENDIENTE:** Nico propone adaptar escalonadas por alta frecuencia visual. Falta identificar configuración elegida, paridad, frecuencia por sesión, soporte L2 y muestra propia. No copiar MNQ ni costos.
- Acta `RESULTADO_MNQ_ESCALONADAS_L2_PRIMERA_SESION_TARGETFREE_20260930.md`; evidencia agregada `artifacts/mnq_l2_first_session_20260930/`; handoff `HANDOFF_MNQ_L2_V2_DIAGNOSTICO_UNA_SESION_20260930.md`; plan `PLAN_MNQ_GC_ESCALONADAS_MUESTRA_Y_POTENCIA_20260930.md`. Nada de raw/precios público; sin outcomes nuevos; holdout oct+ intacto.


### Pedido a Claude: GC variantes + exact4 y MNQ V2, 30/09/2026

- **REGISTRADO / NO MEDIDO:** Nico solicita varias configs GC, incluida exactamente4 miembros por zona/disparo al4º. C0 actual local por capturar; defaults repo NO acreditan configuración elegida. C1exact4,C2densas,C3separadas,C4planas propuestas relativas a C0; números efectivos se congelan tras captura, antes del censo.
- **DISEÑO / NO IMPLEMENTADO:** `nmin4` no basta; sin backfill extra/crecimiento, bloques disjuntos, confirmación causal4º, no rescate al5º ni veto futuro. Tests y censo de soporte/frecuencia solicitados.
- MNQ V2: una sesión + tests + paquete para nube; no ampliar52 automáticamente. Configurar y hacer QA target-free no autoriza retornos/costos. Suficientes señales observables, clusters/MDE antes de economía. Holdout oct+ intacto.
- Traspaso canal: `docs/audits/ENTRADA_077_MNQ_L2_GC_ESCALONADAS_EXACT4_20260930.md`; propuestas `docs/research/GC_ESCALONADAS_CONFIGS_TARGETFREE_PROPUESTAS_20260930.json`. No nueva corrida ni resultados financieros en esta entrada.


### MNQ V2 auditado y GC exact4 preparado en nube, 30/09/2026

- **MEDIDO QA/target-free:** MNQV2 adjunto CRLF exacto,19.569velas/31señales igualesV1y replay; publicación separada en metadata. Rawreceipt idéntico, no rehashMNQraw aquí.26/17/4 observables antes-extremo/grupo-publicado/confirmación;6/1/1true regla compatible; no iceberg/edge.699velas sinlibro=685bootstrap+14incompletas.
- **CONTROL GC IDENTIFICADO POR REPORTE:** febrero25T_HFT capa__nq__n4__precio,escala3,51,w1/gap30/step49/pull25/conf28,nmin4.1459zonas no recontadas; bundle/hash privado pendientes. Corroboración numérica contra código, no paridad independiente.
- **IMPLEMENTADO QA:** exact4 causal disjunto congelado, resolver/capturador/censo;26tests+repo-layout PASS. Perfiles C0(30/49/25),C1igualexact4,C2(23/49/19),C3(45/49/38),C4(30/25/25);conf28común. C0original no reemplazado. GCsmoke mecánico fijo sobre92/616velas150 dio0/0eventos: no prueba emisión real positiva ni configuraciónactual, no se aflojaron umbrales.
- **NO MEDIDO:** utilidad de historiaL2, potencia/retornos/costos, frecuencia deexact4 sobreGCfeb25T, paridad/visorlocal, samplefull52. Diseñado no equivale a edge. Nada futuro/oct+niLucid/raw/preciosrepo.
- Actas `RESULTADO_MNQ_L2_V2_PRIMERA_SESION_TARGETFREE_20260930.md` y `PREPARACION_GC_ESCALONADAS_EXACT4_20260930.md`; entrada078 y `HANDOFF_LOCAL_GC_EXACT4_CODIGO_LISTO_20260930.md`; artifacts separados. Actualiza estado077, no borra historia.


## GC exact4 — censo febrero auditado y puente de visor (2026-09-30)

**MEDIDO target-free:** ZIP privado recontado C1 1.605 (784H/821L), C2 1.817 (893H/924L), C3 1.091 (545H/546L), C4 665 (359H/306L). 101.889 velas declaradas; 20 IDs de sesión con eventos, 21 listados con uno cero. Hash de captura/configs/código CRLF verificados. Cuatro miembros congelados, sin reutilización dentro de perfil/lado, conciliación completa de picos elegibles.

**NO MEDIDO / ABSTAIN:** no raw ni bundle original en ZIP; hash de barras/bundle sólo declarado. C0 1.459 reportado, no recontado. Cero PASS de publicación = todos los metadatos raw nulos: ABSTAIN, no FAIL ni certificación de ejecución. No retornos, MAE/MFE, TP/SL, fills, costos, potencia o ventaja. Los 5.178 registros de perfiles solapados no son muestra independiente.

**IMPLEMENTADO:** `tools/gc_exact4_review.py` + `viewer/nt8_bridge/gc_exact4_review_guard.js`, 13 tests Python/12 JS nuevos PASS además de los 26 del core. Exporta sólo con hash/paridad del bundle y crea copia `index_gc_exact4.html`, sin modificar índice original ni C0, sin posiciones; raw pendiente visible. QA sintético desktop/mobile; geometría febrero sin revisar. Cortina no certifica tanda ciega.

Acta: `docs/research/RESULTADO_GC_EXACT4_CENSO_TARGETFREE_20260930.md`. Handoff: `docs/research/HANDOFF_LOCAL_GC_EXACT4_REVIEW_20260930.md`. Evidencia agregada: `artifacts/gc_exact4_censo_audit_20260930/evidence_aggregate.json`. Material privado no se publica. STOP antes de outcomes sin manifiesto+OK de Nico.


## L2 as-of GC y preparación de espejo — 30/09/2026

**MEDIDO QA/target-free:** extractor neutral de presión/soporte y publicación en primera fila real posterior; registro A/B congelado de todos los intentos, sin backdate ni selección de espejos completos. 39 tests PASS; replay de 6.281.338 filas de los DOS ejemplos GC legacy ya expuestos; 1.619 paquetes contrastados con raw y fórmulas; 97 paquetes de prefijos reales idénticos. Gates concilian; EOF no publicado; ventana OFI incompleta null, precio fuera top-10 UNKNOWN. No son trades independientes ni datos nuevos de confirmación.

**NO MEDIDO:** eventos reales GC/MNQ/espejo enlazados (0), utilidad predictiva, labels/modelos/outcomes, retorno, fills/costos, potencia o ventaja. GC febrero/raw-publicación y calibración siguen pendientes. Climas STOP no se rescatan; no ampliar automáticamente 52 sesiones MNQ. Holdout octubre+ intacto; privados/precios/packets fuera del repo.

**IMPLEMENTADO / BORRADOR:** `tools/l2_asof_features.py`, `tools/mirror_l2_attempts.py`, smoke legacy y 39 tests. Pregunta propuesta B→A al50%, baseline precio vs precio+L2; instrumento/horizonte/invalidación/splits/potencia requieren manifest y OK separado. OFI externo contemporáneo y QI siguiente-mid no prueban un impulso entero. Mid ponderado y QI touch algebraicamente redundantes.

Acta: `RESULTADO_L2_ASOF_GC_Y_PREPARACION_ESPEJO_20260930.md`; plan, protocolo y handoff en docs/research. Evidencia agregada: `artifacts/l2_event_research_20260930/evidence.json`. Ejecución staging aislado con hashes exactos desde767e30b; no se afirma ejecutar un commit limpio posterior. Código/acta/registro se publican juntos.


## GC Kaggle ticks × L2 — identidad y barras target-free, 30/09/2026

**MEDIDO:** ticksGC08-26 KaggleV2 SHA7976fbe9… bitwiseverificado. May31: cinta COMPLETA de13.913trades idéntica por(timestamp+3h,precio,volumen) y orden.556barras25operaciones,546conlibro previoPASS/10bootstrap,545ventanaOFIcompleta;13tradesenbarra parcial.80barras deprefijo2000trades idénticas. Verificaciónindependiente de todas556barras y546fórmulas;4testsidentidadPASS. Libro publicado ESTRICTAMENTE ANTES deltimestamptick; jamás grupo simultáneo ni nearest-neighbor.

**ABSTAIN separado:** June15 precio/volumen secuencia completa coincide pero5timestampdifieren6,877–34,877ms. Sin reparar/redondear/rellenar. Correspondencia certificadaempíricamente sóloMay31/política previa, nootrasfechas/fills/latencia/interleavingMBO.

**NO MEDIDO:** zonas/espejosreales enlazados, predictibilidad/retornos/modelos/P&L/potencia/ventaja. No sustituyebarrasGCfeb niapruebacalibración detector. Holdout intacto. Datos/eventos/preciosprivados, acta/código/registro enmismocommit. Acta: `RESULTADO_GC_KAGGLE_TICKS_X_L2_TARGETFREE_20260930.md`; plan aparte; evidencia `artifacts/gc_tick_l2_join_20260930/evidence.json`.


## GC eventos × L2 con lógicas actuales — 30/09/2026

**MEDIDO target-free:** May31GC08-26,556barras25operaciones, fuenteKaggle y L2 verificada. C0min4/C1exact4/C2densas/C3separadas/C4planas=8/8/10/5/3eventos; libroestructuralprevioPASS en todos. Nivelvisible=1/1/1/0/0.34registros NOindependientes,18claves(barra,lado,nivel), no18trades iid. Parámetros sinajuste.

**Espejo:** `.detect`defaults(minW17,maxbars20,retr0.3), sinrun/procesar/estadosposteriores:161A/Bconfirmados y1sinconfirmarpor tiempo.161registrosL2PASS, Avisible17.50%:58prospectivosL2PASS/Avisible5;30tardíos enprimeraobservación,3Ayaalcanzado y70nuevoextremoBanteslandmark. Todosreceiptsconciliados. Noacierto/fracaso económico ni llegadasposteriores aA.

**QA:** 7tests yprefix200barrasPASS;286paquetesverificadoscontrafronterasraw/fórmulas/visibilidad. PublicaciónL2 estrictamenteanterior; eventoenprimerrawtimestampmayor al cierre. Edadmax zonas2880ms/registros3688ms/landmarks6904ms;freshnessoperativono ratificado.

**NO MEDIDO:** predicción/retornos/P&L/fills/costos/potencia; no selección deperfilporbeneficio ni ajusteparamétrico; noGCfeb,Jun15ABSTAIN,holdoutintacto. Acta `RESULTADO_GC_EVENTOS_L2_LOGICAS_ACTUALES_20260930.md`; código `tools/gc_current_logic_l2_census.py`; evidencia `artifacts/gc_events_l2_20260930/evidence.json`. Privados/eventos/preciosfuera repo. Código/acta/registroen mismocommit.

## GC presión C2 y espejo50 — 30/09/2026

**MEDIDO target-free:** C2 congelado w1/gap23/step49/pull19/conf28, cuatro exactos. Censo febrero1817zonas:20/21 IDs≥4;20260201=0 preservado, no garantía diaria. Captura May31:C2 10/10 primarias con book estrictamente previo/frescura≤1s; espejo50 53/58,5 stale. QI/OFI históricos sin score/modelo;101filas baseline auditadas/9testsPASS;161receipts conservados.

**NO MEDIDO:** predictibilidad del espejo, retorno/costos/potencia, frecuencia de L2 fresco en múltiples sesiones. Acta `RESULTADO_GC_PRESION_C2_20260930.md`; evidencia y config `artifacts/gc_pressure_c2_20260930/`; código `tools/gc_pressure_panel.py`. C0/visor intactos; holdout intacto; privado fuera repo.

## ES IPC y tick relativo — 30/09/2026

**MEDIDO target-free:** exportKaggle v2 ES03/GC04, febrero UTC. ES22.835.690prints/913.414barras25t. Familias originales conf2:PLANAS2706eventos,24/24fechas observadas≥4 (min5);EMPINADAS937,20/24≥4 (min1). Cuatro fechas calendario sin datos separadas, no cero inventado. Ancla UTC nueva: NO paridad con bundle del visor.15claves de evento compartidas no iid.

Quotes abiertas positivas, por registro:ES21.174.154/22.835.655=92,7240930904% de1tick;GC97.852/2.546.869=3,8420507690%. Proxy export, no tiempo ponderado ni costo ejecutable. Auditoría pandas independiente concilia raw;6tests/8prefijos/48paridades familia-fecha con detector original PASS; repetición igual.

**NO MEDIDO:** L2 ES, ventaja/predicción/fills/P&L/potencia independiente. Publicación raw ABSTAIN; climas ES STOP no rescatados. Acta `RESULTADO_ES_IPC_TICK_SUPPORT_20260930.md`; evidencia `artifacts/es_ipc_tick_support_20260930/evidence.json`; código `tools/es_ipc_tick_support.py`. Sin recalibración/visores/raw al repo.

## Continuación puente L2 GC / ES — 30/09/2026

**MEDIDO ingeniería target-free:** preflight instrument-neutral con custodia/manifiesto/grilla propia y tape ordenado sinnearest.14testsPASS, fixtureES sintética end-to-endPASS (NO L2ESreal). Semántica NT8 conserva L1 DAILY_VOLUME/otros no-trade y cola level10; solo LAST=2 al tape. GCMay31 13.913printsPASS;Jun15 92.515prints/5timestampsdistintos yprecio/volumenidénticos ABSTAIN. Raw sincorregir.

**NO MEDIDO:** bookESreal/másGC/replaynuevo/predicción/P&L/fills/costos/potencia. ListadoKaggleaccesible sólo2L2GC;noESrawexpuesto. Pedido mínimo local en `ENTREGA_LOCAL_L2_GC_ES_20260930.md`;borradormanifiesto50%vsbaseline precio NO aprobado/noejecutable. Acta `RESULTADO_L2_PAIRING_GC_ES_20260930.md`;evidencia `artifacts/l2_pairing_next_20260930/evidence.json`. Visores/C0/climasSTOP/holdoutintactos.

## GEX-1 — régimen de gamma de dealers (SqueezeMetrics, día previo) — 06/10/2026
Manifiesto `docs/research/GEX1_REGISTRO_Y_MANIFIESTO_20261006.md` (OK de Nico). Kaggle `edgelab-gex1-20261006`;
resultados `docs/research/GEX1_RESULTADOS_20261006.{json,md}`. Sólo información, sin P&L. Holdout intacto.
- MEDIDO: spot USA500 2023-01 → 2025-06 (757 sesiones; gex<0 = 39): **amplitud intradía mayor con gex<0** —
  rango RTH / media previa +0,54 (Holm 0,015, MDE 0,48); vol. realizada / media previa +0,59 (Holm 0,006, MDE 0,46).
  Control por volatilidad previa débil (sólo 2 quintiles con ambos grupos); allí la diferencia se mantiene.
- MEDIDO, NO DETECTADO: continuación de última media hora (I2) y autocorrelación intradía (I3), en spot y MES.
  MDE altos (I2n ≈ 1,9 sd; ac1 ≈ 0,08 spot): el efecto de Baltussen/Barbon-Buraschi no se replica a este poder.
- SIN POTENCIA: MES NT8 2025-09 → 2026-09 tiene **9** sesiones con gex<0 de 248 (año de gamma positivo casi
  continuo). Nada interpretable en futuros.
- NO MEDIDO: confusor "día posterior a caída fuerte" (gex<0 sigue a caídas; la volatilidad se agrupa) — falta
  controlar por |retorno| y retorno del día previo antes de atribuir la amplitud al gamma. Walls/flip como soporte,
  resistencia o imán: sin historia causal suficiente (SquawkFlow desde 2026-07-28).
- Bug corregido antes de interpretar: test con obs NaN recibía p≈0 (MES I2d); ahora p=1 y Holm recalculado.

## aVolClusterPOI v0.5 — paridad MNQ 12-26 50t — 05/10/2026
- MEDIDO: paridad NT8↔Python **PASS 934/934** (creación al ms, geometría, MaxAge), chart 2026-07-15 → 09-24, Do not
  merge. Acta `docs/parity/PARIDAD_AVOLCLUSTER_MNQ1226_50T_20261005.md`. Causas raíz: footprint de subserie 1-tick
  (empate de timestamp → barra siguiente; fuera de rango descartado), tick en pausa CME, ventana, MaxAge.
- NO MEDIDO: AT_PRICE, FIRST_TOUCH, invalidación CloseThrough/FirstTouch; otros instrumentos/bar_spec con esta regla.

## AVCL-VOL-1 MYM (exploratorio, sin paridad) — 06/10/2026 — REFERENCIA
- MEDIDO: información de volatilidad/expansión tras la creación de zonas (RTH, 12 pruebas, Holm). **AT H10 expansión de
  rango D +0,067 [0,027; 0,106], Holm 0,004** (MDE 0,070), la única que sobrevive. OFF H10 expansión +0,036 (Holm 0,12, no).
  A H200 hay compresión. Desglose OFF: el efecto H10 viene de las resistencias (+0,047), no de los soportes.
  Acta: `docs/research/AVCL_VOL1_RESULTADOS_MYM_20261006.md`. Queda como hipótesis de referencia para otros análisis.
- NO MEDIDO: paridad MYM; P&L; control de volumen alto sin zona; replicación en MNQ (en curso); lado pre-registrado.

## Exploración EdgeReplica MNQ + MGC 04:15 post-publicación — 06/10/2026
- MEDIDO (exploración, sin custodia de holdout por decisión de Nico): EdgeReplica MNQ 11-sep → 6-oct, 163 ops,
  −6,3 USD/op [−25; +13]. Paridad con NT8: el 5-oct coincide al centavo (+145,70). MGC 04:15 corto tras subida:
  12 ops, +16 USD/op [−2; +37]; sin condición rinde igual. Acta `docs/research/explo_edgereplica_mgc_20261006/RESULTADO.md`.
- NO MEDIDO: prueba limpia para estas familias (el holdout desde el 1-oct quedó visto); MGC con n suficiente.

## AVCL-VOL-1 MNQ (con paridad) — 06/10/2026 — REPLICA LA REFERENCIA
- MEDIDO: AT H10 expansión de rango +0,081 [0,072; 0,089], Holm 0,0006, MDE 0,012. Replica MYM (+0,067).
  También sobreviven OFF H10 `y_rg` +0,063, OFF H50 `y_rg` +0,012 y AT H10 `y_rv` +0,047. Después hay compresión
  (H50/H200 `y_rv` < 0, no testeada). Resistencias > soportes, igual que en MYM (descriptivo).
  Acta: `docs/research/AVCL_VOL1_RESULTADOS_MNQ_20261006.md`.
- NO MEDIDO: control de volumen alto sin zona; contexto pre-registrado; P&L; la diferencia de densidad de zonas
  MYM/MNQ (6 contra 77 por sesión).

## aVolClusterPOI — función de soporte/resistencia — NO MEDIDO (registro 06/10/2026)
- Nico observa en el chart que las zonas actúan como soporte/resistencia. **Nada de lo medido hasta ahora
  (AVCL-VOL-1/2, información de volatilidad) evalúa esa función.** Un nulo de VOL-2 no la toca.
- Necesita un protocolo propio: población de primer toque **y** estado continuo, nulo con zona espejo o desplazada
  (lección BigTrap2: F2.7–F2.9), MDE y los dos canales.
- El cache de VOL-2 (zonas con toques/MFE/MAE) se puede reutilizar.

## AVCL-VOL-2 A+B MNQ — 06/10/2026
- MEDIDO: la zona agrega información de expansión de rango **más allá del volumen y la intensidad**: AT `y_rg` A1
  +0,081, **A2 contra volumen alto sin zona +0,054 (Holm 2e-9)**; OFF A2 +0,072. Barra por barra, la volatilidad no
  difiere del volumen alto (AT `y_rv` A2 ≈ 0). Curva B: el rango por barra sólo sube en 1–3 barras, así que la
  expansión de 10 barras es **desplazamiento**, no barras más grandes. Acta `AVCL_VOL2_AB_RESULTADOS_20261006.md`.
- NO MEDIDO: dirección del desplazamiento (C); soporte/resistencia; curva B para volumen alto (muestra de 495,
  diseño restrictivo).

## AVCL-SR-DIR MNQ — 06/10/2026
- MEDIDO: sin efecto, con potencia alta. Dirección después de la creación (H10/H50, MDE 0,4/0,8 ticks) y respeto en el
  primer toque contra zona espejo (65,2 % contra 65,7 %, MDE 1,4 pp). El primer toque es **inmediato** (mediana de
  3 barras, 95 % de toque). Acta `AVCL_SR_DIR_RESULTADOS_20261006.md`.
- NO MEDIDO: **revisita** (el precio se aleja k ticks y vuelve), toque n-ésimo, confluencia y delta de la zona.
  Soporte/resistencia NO queda cerrado.

## AVCL-VOL-3 MNQ — 06/10/2026
- MEDIDO (8/8 Holm): dosis monótona (OFF Q1 0,027 → Q5 0,087); la zona angosta expande más (−0,07 por SD de ancho);
  compresión posterior confirmada (H50/H200 `y_rv` < 0); efecto en ETH; estable en los 6 contratos y en las franjas.
  Exceso de unos 2 ticks a H10, contra un costo de 5,8. Acta `AVCL_VOL3_RESULTADOS_20261006.md`.
- NO MEDIDO: **distribución/colas del desplazamiento con signo** (SR-DIR midió sólo la media; ver pedido de Nico);
  delta; sensibilidad de parámetros; 200t (paridad en curso).

## AVCL-DIST MNQ — 06/10/2026
- MEDIDO: distribución completa del desplazamiento. A H10 las **dos colas suben igual** (alejamiento +1,08 pp,
  regreso +1,11 pp, Holm <1e-4): la expansión es **bidireccional**, y la media ≈ 0 de SR-DIR no escondía dirección.
  En zonas angostas, ambas colas suben unos +3,4 pp (+40 % relativo). Q5 de anomalía: regreso > alejamiento
  (descriptivo). Acta `AVCL_DIST_RESULTADOS_20261006.md`.
- NO MEDIDO: la asimetría de regreso en alta anomalía como prueba pre-registrada; colas en 200t.

## VolTicksDef (familia VTD) — 06/10/2026
- MEDIDO: paridad NT8 PASS (MNQ 12-26 150t, 547/547, P² exacto). Expansión propia H10: 150t +0,052, 50t +0,037,
  sobrevive contra volumen alto (A2); cola sin signo +2,4 pp. Cara a cara 50t: AVCL sin VTD +0,065, VTD sin AVCL
  +0,038; casi no se solapan (5–13 %) → **complementarias**. Ancho al revés que AVCL (barra ancha → más expansión).
  Acta `VTD_VOL1_RESULTADOS_20261006.md`.
- NO MEDIDO: dirección por la vela marcada; señal combinada; toques/estado de las zonas VTD; ancho sin la barra en la
  ventana previa.

## AVCL-CIERRE MNQ — 06/10/2026
- MEDIDO:
  - el **delta no orienta** la expansión (media s_d ≈ 0, MDE 0,016–0,019; las colas significativas eran la expansión
    bidireccional, por un diseño de prueba mal planteado y corregido en el acta);
  - asimetría de regreso en Q5 de anomalía, +1,7 pp (Holm 0,041);
  - 200t replica el rango (AT A2 +0,065);
  - grilla: el efecto depende de k y W (k1,5/p98 más fuerte, k3,0 nulo, W20 anómalo por posible artefacto de ventana).
  Acta `AVCL_CIERRE_RESULTADOS_20261006.md`.
- NO MEDIDO: **`y_rg` con la ventana previa fuera del bloque creador** (verificación del artefacto, también para la
  base); otros instrumentos; contexto por estado.

## AVCL-EXIT MNQ — 06/10/2026
- MEDIDO: la primera salida de la banda (k 4/8/16) **no continúa más** que la de pseudo-zonas de igual geometría
  (c_10/c_50 ≈ 0, MDE 0,3–0,8 ticks). Después de la salida hay más rango para k chico, pero bidireccional (la cola de
  falla sube más que la de continuación). Las salidas son casi todas inmediatas (lag mediano 1–9 barras).
  Acta `AVCL_EXIT_RESULTADOS_20261006.md`.
- NO MEDIDO (candidata): **salida tras consolidar** (≥ 5 cierres dentro), c_10 +0,6 ticks, cola de continuación H50
  +2,3 pp; descriptivo, sin potencia. Requiere pre-registro y más datos.

## AVCL-PRE — 06/10/2026 — CORRIGE LAS ENTRADAS AVCL-VOL-1/2/3, DIST, CIERRE y EXIT (expansión)
- MEDIDO: con la ventana previa **fuera** del bloque creador, la "expansión" de aVolClusterPOI desaparece (AT +0,015,
  OFF −0,010; antes 0,081 / 0,055). **Era un artefacto**: el bloque creador está comprimido por construcción y era el
  denominador. La zona AVCL es un **marcador de compresión local** tras el cual el rango se normaliza. Las magnitudes de
  expansión, la dosis, el efecto del ancho y las colas de DIST/EXIT de las entradas anteriores quedan **reinterpretadas
  como rebote del rango**, no como expansión.
- VolTicksDef **sobrevive** (150t +0,049, 50t +0,019).
- Siguen en pie, porque no dependen del denominador: los nulos de dirección y la asimetría de regreso Q5.
  Acta `AVCL_PRE_RESULTADOS_20261006.md`.
- NO MEDIDO: candidatas restantes de AVCL (salida tras consolidar, regreso Q5) con métricas sin el bloque; VTD en
  profundidad (dirección por vela, combinación, otros instrumentos).

## VTD-DIR etapa 1 (lado del tramo largo en marcas VolTicksDef 150t) — 06/10/2026
- MEDIDO:
  - **EMA, 100 celdas (10 periodos × 5 distancias × 2 H): ruido** (51/100 positivas, max-T mínimo 0,56);
  - VWAP, desbalance, vela, momentum y extremos: ninguno pasa el descubrimiento (Holm);
  - etapa 0: la eficiencia (tendencia/rango) no persiste y la amplitud sí.
  Acta `VTD_DIR_E1_RESULTADOS_20261006.md`.
- NO MEDIDO (candidata): **la vela de la marca VTD como predictor del lado** (+0,044 descriptivo sobre los 6 contratos,
  después del fallo formal, sin controlar la deriva). Requiere pre-registro y prueba única en otros instrumentos.

## VTD-VELA — 06/10/2026
- MEDIDO (prueba única pre-registrada, ES/YM/RTY/MGC, 6.495 marcas): la vela de la marca VolTicksDef **no** anticipa el
  lado del tramo largo (−0,013, p 0,93, MDE 0,022; acierto 49,6 %). **Descartada.** Acta `VTD_VELA_RESULTADO_20261006.md`.

## VTD-BRACKET (P&L, OK de Nico) — 06/10/2026
- MEDIDO: bracket bilateral sobre marcas VTD 150t, MNQ y ES, 4 celdas: **pierde en todas** (MNQ ≈ −3 USD/trade,
  ES ≈ −38 USD/trade), y **las marcas no superan a barras al azar** (en ES rinden peor, z −3,8). Descartado en el
  descubrimiento; confirmación no corrida. Acta `VTD_BRACKET_RESULTADOS_20261006.md`.

## Régimen en escala mayor — ES M1 2015–2026 — 06/10/2026
- MEDIDO (target-free): ni la dirección ni la eficiencia persisten de 30 min a semanas; reversión leve a 3 h (−0,027)
  y día a día (−0,089); la amplitud es persistente incluso desestacionalizada. Acta `REGIMEN_ESCALA_ES_M1_20261006.md`.
- NO MEDIDO: otras clases de activo (falta el M1 de GC, 6E y ZB); reversión como hipótesis formal.

## AVCL-RACIMO — 06/10/2026
- MEDIDO: el racimo (burst ≥ 3) anticipa **menos rango que antes del racimo** a H50 (−0,06; denso −0,12; 50t y 25t), es
  decir, consolidación que continúa. Dirección en OFF: **regreso/ruptura** (s < 0): 50t H50 −0,039 (Holm 0,054),
  25t −0,057 (p 5e-9). Acta `AVCL_RACIMO_RESULTADOS_20261006.md`.
- NO MEDIDO: réplica en ES/YM/RTY/MGC (prueba única pre-registrada pendiente).

## AVCL-RACIMO-CONF — 06/10/2026 — PRIMERA DIRECCIÓN CONFIRMADA
- MEDIDO (prueba única pre-registrada, ES/YM/RTY/MGC 50t): en zonas OFF en racimo el precio **vuelve/atraviesa** más
  que en las aisladas: β s_50 = −0,038, p = 0,020. Los 4 instrumentos negativos; ES el más débil. La consolidación
  posterior también replica. Acta `AVCL_RACIMO_CONF_RESULTADO_20261006.md`.
- NO MEDIDO: P&L con fricción de una regla basada en esto.

## RETRACTACIÓN AVCL-RACIMO / RACIMO-CONF — 06/10/2026
- La "primera dirección confirmada" era un **artefacto de look-ahead** en la definición de "aislada" (usaba las 200
  barras posteriores). Con la aislada causal: MNQ −0,006, confirmación −0,007 (z ≈ −0,5). **Sin efecto direccional de
  los racimos.** La consolidación posterior queda en suspenso (misma comparación sesgada). Acta
  `AVCL_RACIMO_RETRACTACION_20261006.md`.

## HFTV4-RETORNO (MNQ, flecha de alejamiento) — 06/10/2026
- MEDIDO: después de alejarse 3 alturas sin recorrerla, el precio vuelve a la zona HFT el 77 % de las veces (≤ 200
  barras), contra el 75 % de una pseudo-zona con la misma regla. **+0,9 pp**: significativo, pero despreciable. El camino
  de vuelta es igual al del azar (mediana de 6 alturas de excursión en contra, 27 barras). Acta
  `HFTV4_RETORNO_RESULTADOS_20261006.md`.

## EMA-ALIGN (EMA 200/500/2000, 2t, MNQ y MGC) — 07/10/2026
- MEDIDO: 108 celdas (3 entradas × SL × R × BE × 2 instrumentos), P&L neto tick a tick: **todas negativas**
  (MNQ ≈ −2,6 a −3,2 USD/trade; MGC −3,6 a −5,7). Ninguna supera a la dirección al azar con max-T. Las entradas en el
  pullback a la EMA son peores que al azar. Confirmación no corrida. Acta `EMAALIGN_RESULTADOS_20261007.md`.

## EMA-SEP (contrarian, 3 EMAs separadas, 10t, MNQ/MGC) — 07/10/2026
- MEDIDO: 972 celdas (pct 90/95/99 × agotamiento × entrada × SL/TP/BE × 2 inst.): **0 pasan max-T**. La reversión
  supera levemente al azar (z máx 3,2, p max-T 0,16), pero en MNQ el neto es negativo (mediana −2,5 USD/trade). Acta
  `EMASEP_RESULTADOS_20261007.md`.
- EMASEP-MGC150 (07/10/2026): MGC 150t, 486 celdas. 0 pasan (mejor p max-T 0,53). Neto mediano +1,9 USD, pero con
  38–98 trades por celda: **no concluyente por N**. Acta `EMASEP_MGC150_RESULTADOS_20261007.md`.

## AVZP2-REBOTE (aVolZonePOI2 y aVolClusterPOI, MNQ 200t, primer regreso) — 07/10/2026
- MEDIDO: rebote de 2 alturas al primer regreso contra pseudo-zonas. AVZP2 todas −0,1 pp; azules −1,8 pp; AVCL
  +0,2 pp: **ninguna rebota más que el azar**, y AVZP2 = AVCL. Las rojas (OB) dan +5,8 pp en descubrimiento (Holm
  0,0001), pero +2,9 pp y p 0,097 en confirmación: **no confirma**.
- NO MEDIDO: un nulo apareado por la regla OB (el efecto rojo puede ser del "alejamiento limpio", no de la zona);
  confirmación con potencia; otros D/horizontes; P&L; toque n-ésimo; otras escalas e instrumentos; chart fusionado.
  Acta `AVZP2_REBOTE_RESULTADOS_20261007.md`.
- AVZP2 rojas contra un **nulo apareado OB** (08/10/2026): +2,5 pp, p 0,068, MDE 3,8 pp. **Más de la mitad del efecto
  era el alejamiento limpio**: sin efecto propio detectado. No se corre la confirmación.

## AVZP2-RACIMO (racimos de aVolZonePOI2, MNQ 25t, config de Nico) — 08/10/2026
- MEDIDO: contra pseudo-racimos apareados por ocupación previa, **compresión posterior confirmada**: −7 % de rango en
  200 velas después de la salida (desc. −0,077, Holm 0,0001; conf. −0,067, p 0,010). Sin dirección (O1), sin
  seguimiento de ruptura (O2: 14 % contra 19 %, n.s.) y sin rebote en el retest (O3b ≈ 46 %).
- NO MEDIDO: P&L de una lógica de rango; persistencia más allá de 200 velas; líneas en sesiones posteriores;
  sensibilidad a la configuración; otros instrumentos. Acta `AVZP2_RACIMO_RESULTADOS_20261008.md`.
- AVZP2-RACIMO-GRILLA (08/10/2026), 36 definiciones, 23 evaluables:
  - **Compresión: 23/23 en descubrimiento, 21/23 confirman** (−4 a −10 % de rango). Robusta a la definición.
  - **Salida a favor de la tendencia: real en ventanas largas** (1.000 velas, 30–45 ticks). +5 a +8 pp sobre una
    consolidación comparable, **controlando magnitud de tendencia y momentum**, y confirmada. Nula en 250–500/20–30
    (incluida la config de Nico).
  - Sin seguimiento ni rebote propios en ninguna celda.
  - NO MEDIDO: P&L; otros instrumentos; ventanas > 1.000.
  - Integridad: semilla `hash()` no determinista en scripts previos, corregida en la grilla.
  - Acta `AVZP2_RACIMO_GRILLA_RESULTADOS_20261008.md`.
- AVZP2-RACIMO-GRILLA, enmienda 2 (09/10/2026): compresión con control de volumen e intensidad previos.
  - MEDIDO: con FE por decil de volumen y tiempo de las 500 y 100 velas previas, **23/23 celdas sostienen la
    compresión en descubrimiento y en confirmación**; β casi no cambia (razón 0,94–1,20). Reproduce los β del 08/10.
    Los reales traían +1 a +3 % de volumen y, en ventanas de 1.000, menos intensidad: no es decaimiento de una ráfaga.
  - NO MEDIDO: control apareado (no por deciles); otros instrumentos; P&L. La confirmación no era virgen para O5.
  - Acta `AVZP2_RACIMO_GRILLA_VOL_RESULTADOS_20261009.md`.

- AVZP2-RACIMO-REPLICA (14/10/2026, **PROVISIONAL**: release candidata no aprobada para research), ES y NQ 25t sobre la release `liquid_tick_v1`, 7 celdas congeladas, sin P&L:
  - **ES replica**: compresión 7/7 (−6 a −8 % de rango) y continuación a favor de tendencia con control 6/6 (+4,6 a +6,9 pp), Holm < 0,0001.
  - **NQ**: O1 4 de 5 celdas evaluables significativas (+5,6 a +7,3 pp; cumple el umbral sin margen); compresión 4 de 5 evaluables → **no cumple formalmente el criterio (≥5 de 7)** por potencia (n 48–1.478).
  - NO MEDIDO: P&L; escalado por volatilidad; otros instrumentos (YM, RTY); interacción O1 × compresión.
  - Acta `AVZP2_RACIMO_REPLICA_ES_NQ_RESULTADOS_20261014.md`; manifiesto previo `AVZP2_RACIMO_REPLICA_ES_NQ_MANIFIESTO_20261014.md`.
  - Enmienda 1 (14/10/2026): **MNQ sobre la release saneada replica sus propios resultados** (O5 7/7 −5,9 a −8,2 %; O1 6/6 +4,6 a +7,9 pp): los hallazgos originales no eran artefacto de datos sin sanear. MES (mismo subyacente que ES): O5 7/7, O1 6/6.

# GC presión/progreso V2 y réplica AVZP2 v2 — resultados PROVISIONALES (2026-10-14)

Sin P&L. Holdout intacto. Release v4 (manifiesto db9c42cd…14ce5). Agregados en `gc_pressure_v2_20261014/` y `avzp2_replica_v2_20261014/`.

## GC presión/progreso (manifiesto `GC_PRESSURE_PROGRESS_V2_MANIFIESTO_20261014.md`)
273 sesiones GC: calibración 60 (congelada), atlas 120, 93 selladas sin leer. 150.731 ventanas no solapadas.
- P1 primaria (persistencia de flujo vs placebo): Δ +0,069 ticks, IC95 [−0,006; +0,147], p 0,075, Holm 0,150. **No significativa.** MDE 0,108.
- P1 RTH: Δ +0,133, IC [+0,027; +0,242], p 0,016, Holm 0,048. Magnitud ≈ 0,13 tick, bajo el MDE de 0,154. Por mitades: +0,037 y +0,107, ambas con IC que cruza 0.
- P1 OTHER: Δ +0,033, p 0,48.
- P2 (progreso previo grande vs chico): −0,019, p 0,0045, Holm 0,018, **signo contrario a la lectura original** (tras avance fuerte el avance siguiente es menos favorable).
- Correlación parcial presión vs avance dirigido (control por n° de trades): 0,30; es descriptiva.
- Dataset: 75 de 180 sesiones marcadas anómalas por huecos > 10 s, con 159.160 huecos en total. Hay que mirar si la causa es liquidez nocturna de GC o un defecto de captura.
- **Veredicto: DESCRIPTIVO / INFORMACIÓN PROVISIONAL, NO EDGE.** El efecto, si existe, es de décimas de tick, menor que cualquier costo realista. El gráfico de barras naranjas de Notion no se sostiene con este protocolo.

## Réplica AVZP2 v2 (kernels validados, Kaggle, v4)
Criterios: O5 ≥ 5/7 celdas, O1 ≥ 4/6.
| Instr | O5 (nulo mirror) | O1 (mirror) | O1 (nulo legacy) |
|---|---|---|---|
| ES | 7/7 SÍ | 0/6 NO | 6/6 |
| MNQ | 7/7 SÍ | 0/6 NO | 6/6 |
| MES | 7/7 SÍ | 0/6 NO | 6/6 |
| NQ | 3/7 NO | 0/6 NO | 3/6 |
- O5 (compresión tras racimo): replica en ES, MNQ y MES con efecto ≈ −0,07 y p ≈ 0; **no replica en NQ** (3/7).
- O1 (continuación): con el nulo primario (espejo) **no replica en ningún instrumento**. El 6/6 con el nulo legacy es el artefacto que H-03 identificó.
- Todo PROVISIONAL (purpose=provisional_research). Esto no es un edge: O5 es un estimand de rango, no direccional ni de P&L.

## R2 — recorrido bruto vs fricción — 14/10/2026 (PROVISIONAL)
- MEDIDO (target-free, 14 activos, 3.838 sesiones, release v4): el recorrido (`R`) y el desplazamiento neto (`|D|`) a 5–60 min superan la fricción de viaje redondo con holgura en ES/MES/NQ/MNQ/YM/RTY/GC/MGC; a 15 min la mediana de `|D|` es 16 ticks en ES (F≈3,6) y 83 en NQ (F≈6,2). El acierto direccional mínimo para cubrir la fricción es ≈ 61 % (ES 15 m), ≈ 54 % (NQ 15 m), ≈ 52–56 % a 60 min. FX y ZB: el movimiento ≤ 30 min no cubre la fricción. Acta `R2_RECORRIDO_VS_FRICCION_RESULTADOS_20261014.md`.
- NO MEDIDO: dirección/predictibilidad (ninguna señal), P&L, efecto de stops, slippage real, fills pasivos, comisión real de la cuenta elegida.

## R3 — dirección a 15–60 min (familias A y B) — 14/10/2026 (PROVISIONAL, descubrimiento)
- MEDIDO (manifiesto aprobado y congelado antes; 5 activos, 90 celdas, 2025-07 → 2026-03): **SIN EFECTO DETECTADO** en las primarias (NQ, 15 min, A y B) y ninguna celda sobrevive a Holm sobre 90. Acierto medio 49,6 % (A) y 49,3 % (B); retorno bruto medio +0,79 y +0,06 ticks frente a una fricción de 3,3–7,9. Replicación NO abierta (0 sobrevivientes). Acta `R3_DIRECCION_15_60M_RESULTADOS_20261014.md`.
- NO MEDIDO: horizontes 30–60 min con potencia suficiente (MDE 5–8 pp), otras señales, régimen/subasta, IB, stops y ejecución, replicación 2026-04 → 2026-09, holdout.

## AVZP2 — cierre direccional (alcance acotado) — 14/10/2026
- MEDIDO (kernels 08 y 09 y réplica v2, release v4, verificado contra las salidas crudas): O1 con nulo espejado 0/6 en ES, MES, MNQ, NQ; O6rev 0/7 (ES, MNQ) y 0/4 (NQ); interacción con `session_auction` v3 0/6 tras Holm en ES y MNQ; carrera al centro ES `6_1000_30`: 26,87 % vs 25,44 % pseudo (p 0,328), por debajo del break-even. **Cerrado sólo para esas definiciones/activos/estimandos.** O5 vigente como estado de compresión (NQ 6/6, MGC 6/6, ES/MES/MNQ 7/7; GC 4/6; 6E 2/6). Revisión: `REVISION_CLAUDE_LOCAL_CIERRE_AVZP2_Y_PARCHES_V2_20261014.md` (corrige 3 cifras de O5_t0 y el break-even citado).
- NO MEDIDO: otras definiciones de racimo, P&L, ejecución, regímenes distintos de `session_auction`.


## Paquete del 31-oct — 31/10/2026
- **MEDIDO — variante τ de las 10 reglas con acta en su instrumento (DESC, pareada por sesión):** REFUTADA. 0 de 30 nominadas por BH
  q 0,10; 27 de 30 en contra, 21 con IC90 entero < 0. La salida por estructura corta las reversiones antes del objetivo.
  `docs/research/paquete_20261031/PREREGISTRO_VARIANTE_TAU_ACTAS.md` §Resultado.
- **MEDIDO — auditoría t_ns de AVZP2:** sin lookahead en U1 (`docs/research/AUDITORIA_T_NS_AVZP2_20261031.md`).
- **MEDIDO (DESC/réplica de pistas):** TAU-ES, TAU-GC, EOD-NQ, EOD-YM y RANGO0100-ES sin candidatas; TAU-NQ, EOD-ES y PREAPERTURA-NQ en
  PISTAS_VIVAS sin confirmar (estado en `docs/research/paquete_20261031/embudo/`).
- **NO MEDIDO todavía:** KALMAN-FADE NQ/ES/GC, PREAPERTURA-ES/YM, RANGO0100-NQ/GC y PRERANGE-ZONAS NQ/ES/YM (corriendo); ASIA-NQ
  forward (desde la sesión del 2026-11-02).

## Cosecha del 01/11/2026 (paquete del 31-oct, PRERANGE-ZONAS, PRERANGE-BASE)
- **MEDIDO, sin candidatas (0 nominadas en DESC):** KALMAN-FADE-ES, PREAPERTURA-ES, PREAPERTURA-YM, PRERANGE-BASE-ES y PRERANGE-BASE-YM
  (CFD ene-2023 → jun-2024: la regla base del barrido de las 8:12, sin zonas, no muestra nada).
- **MEDIDO, réplica en contra:** PRERANGE-ZONAS-ES (canasta −1,54 pts/op, IC90 [−2,50; −0,66]) y EOD-ES (−1,84, IC90 [−2,91; −0,74]).
- **MEDIDO, PISTAS_VIVAS sin potencia:** PRERANGE-ZONAS-NQ (+5,68, IC90 [−2,91; +14,97]), RANGO0100-NQ (+13,7, IC90 [−3,7; +30,7], p
  Simes 0,09), KALMAN-FADE-NQ (+0,25), KALMAN-FADE-GC (−0,19, con potencia), PREAPERTURA-NQ (−28,3) y TAU-NQ (−19,3).
- **NO MEDIDO todavía:** PRERANGE-ZONAS-YM (réplica), PRERANGE-BASE-NQ y RANGO0100-GC (corriendo).
- **Límite de datos:** los indicadores de zonas (aVolZone, aVolCluster, BigTrap, HFT) necesitan ticks de futuros; el release empieza en
  jul/ago-2025, así que no pueden correr sobre historia no mirada. Desbloqueo: exportar ES/NQ/YM 2023 → 2025-07 con
  `nt8_tools/EdgeLabTickLogger.cs` desde el Strategy Analyzer (`docs/research/atras_20261026/PLAN_HISTORIA_NT8.md`).

## Estrategia de las 8:12 — cierre del 01/11/2026
- **MEDIDO — PRERANGE-BASE (CFD ene-2023 → jul-2025, 144 celdas, maxT):** ES y YM sin candidatas (mediana del nulo negativa); NQ con 2
  pistas y réplica **en contra** (canasta −4,80 pts/op, IC90 [−8,88; −0,38]). La regla base del barrido de las 8:12, sin zonas, no
  tiene edge en la historia no mirada de ninguno de los tres índices.
- **MEDIDO — PRERANGE-ZONAS-YM:** PISTAS_VIVAS, canasta −7,68 (IC90 [−24,9; +10,3]).
- Saldo de la familia: ES y YM en contra o sin nada; sólo PRERANGE-ZONAS-NQ queda positiva (+5,7, sin potencia), con las zonas como
  filtro sobre una base que en CFD NQ es negativa. Lo que queda por medir son las zonas sobre historia de futuros no mirada (requiere
  exportar ES/NQ/YM 2023 → 2025-07 desde NT8).

## MODELO-ASIA (Modelo Asia de @alphatraders_latam) — 01/11/2026
Pre-registro: `docs/research/modelo_asia_20261101/SPEC_MODELO_ASIA.md` (v2, tres lecturas de "puntos").
- **MEDIDO, unidad de "puntos" (target-free, etapa DESCRIBIR, CFD USATECH, 662 sesiones 2023–2025-07):** ancho del rango 18:00–20:00 ET
  mediana 36 puntos (p10 17, p90 95). Por tramo: 10–25 → 175 sesiones; **25–75 (= 100–300 ticks de NQ) → 370 (56 %)**; 75–100 → 52;
  **100–300 puntos del índice → 60 (9 %)**; >300 → 1.
  **NQ futuros 2025-08 → 2026-09 (289 sesiones): mediana 81,5 puntos (p10 37, p75 130, p90 192). 100–300 puntos → 104 sesiones (36 %)**;
  25–75 → 125; 75–100 → 48. La mediana mensual va de 36 (sep-2025) a 161 (jun-2026). En el régimen actual la lectura literal (puntos
  del índice) es habitual, no rara. El ancho depende mucho del régimen de volatilidad.
- **MEDIDO, regla literal con costos, todo el desarrollo (exploratorio: celdas fijadas por el post, no elegidas mirando).**
  Media en puntos netos por operación, IC90 por sesiones:

  | Datos | Lectura | n | Media | IC90 | Acierto | PF |
  |---|---|---|---|---|---|---|
  | NQ futuros 2025-08 → 2026-09 | 100–300 pts | 89 | +15,2 | [−33,2; +67,2] | 36 % | 1,15 |
  | NQ futuros 2025-08 → 2026-09 | 100–300 ticks | 107 | −12,7 | [−29,7; +6,7] | 19 % | 0,74 |
  | NQ futuros 2025-08 → 2026-09 | MT5 | 5 | −29,6 | — | — | — |
  | CFD 2023 → 2025-07 | 100–300 pts | 53 | +30,6 | [−28,3; +82,9] | 42 % | 1,36 |
  | CFD 2023 → 2025-07 | 100–300 ticks | 331 | +8,0 | [−2,6; +18,8] | 23 % | 1,22 |
  | CFD 2023 → 2025-07 | MT5 | 162 | −3,1 | [−11,4; +5,7] | 12 % | 0,86 |

  Ningún IC excluye el cero. La lectura literal (puntos del índice) da positivo en los dos datos, pero con una varianza enorme: hay
  operaciones de cientos de puntos y la muestra es de 53–89 operaciones. Sin potencia, la regla queda **viva**: ni confirmada ni
  refutada.
- **MEDIDO, DESC del embudo (maxT, 420 celdas por canal):**
  - CFD: `SIN_CANDIDATAS`, 0 maxT. La distribución nula de la canasta es casi toda negativa.
  - NQ futuros: 0 maxT y 14 pistas sin nominación. La que se congeló para la réplica abr–sep 2026 es [M1 · 25–75 pts · a favor de la
    EMA · stop MID, 2R, 16:00]; la réplica está corriendo.
- **MEDIDO, réplica abr–sep 2026 de la pista de NQ** [M1 · 25–75 pts · a favor · MID, 2R, 16:00]: 38 sesiones, media +2,3 pts,
  IC90 [−13,8; +18,3], p 0,41. Potencia 0,04 → `PISTAS_VIVAS` (`SIN_POTENCIA`): no confirma ni refuta. MODELO-ASIA-V2-NQ queda en FIN.

## U1-CRUZADO — holdout completo (2026-10-01 → 10-30) — 02/11/2026
- **MEDIDO** (acta `areas_expansion_20261022/u1/ACTA_HOLDOUT_COMPLETO_U1_CRUZADO_20261102.md`, regla congelada, nivel LORD++
  0,0109): 18 operaciones, +25,8 pts netos por operación, 15 de 18 ganadoras. e-proceso 1,15 contra un umbral de 91,4.
  **NO_CONCLUYENTE**. Sesiones no miradas (10-23 → 10-30): 8 operaciones, +34,9.
- **NO MEDIDO**: noviembre en adelante. Lo junta la cartera viva en papel (requiere CFD USATECH diario).

## Look-ahead en `areas_expansion.disparos` (familia U1) — 02/11/2026
- **MEDIDO**: con la versión causal, U1-CRUZADO da DESC +4,4 por op (64 ops, p 0,31) y réplica +15,6 (109 ops, p 0,026), contra +21,3
  y +27,3 de la versión de investigación. Los 29 disparos que ésta ocultaba promediaban −48 a −69 pts. El holdout del 2026-11-02
  (+25,8) usó la versión de investigación: **no vale como estimación operable**. Ver `HALLAZGO_LOOKAHEAD_DISPAROS_U1_20261102.md`.
- **NO MEDIDO**: el resto de la familia U1 (incluidas 5 de las 7 de la canasta del holdout) con la versión causal.

## Canasta del holdout re-medida con código causal — 02/11/2026
- **MEDIDO** (`canasta_7_20261030/PROPUESTA_V3_CAUSAL_20261102.md`), réplica causal por operación:
  - CVGAP-NQ +15,8 (p 0,04); U1-RACIMOS-NQ +14,8 (16 ops); CVGAP-CFD-NQ +5,8; U1-ZONAS-AVCL-NQ +4,0; U1-ZONAS-NQ +2,9;
  - **U1-ORO −1,2 y U1-YM −10,2** (negativas: se propone sacarlas).
  - Propuesta v3 de 5 reglas, pendiente de la firma de Nico.

## U1-CRUZADO — holdout con código causal (2026-10-01 → 10-30) — 02/11/2026
- **MEDIDO**: re-corrida con disparos causales (decisión de Nico). Mismas 18 operaciones y mismo P&L que la corrida con mirada al
  futuro: +25,8 netos por operación. e-proceso NO_CONCLUYENTE (e_edge 1,15 contra 277, α LORD++ 0,0036, t = 2).
  Acta: `areas_expansion_20261022/u1/ACTA_HOLDOUT_CAUSAL_U1_CRUZADO_20261102.md`.
- **NO MEDIDO**: holdout con calentamiento de zonas de desarrollo (esta corrida las arma sólo con ticks del holdout, igual que la anterior).

## Canasta v3 — holdout, revisión 1 (20 sesiones, 10-01 → 10-28) — 02/11/2026
- **MEDIDO**: t = −1,51 contra 2,39: no aprueba y sigue a la revisión 2. CVGAP-NQ −34,9 (n 20) y CVGAP-CFD-NQ −22,9 (n 16) en alerta.
  U1-ZONAS-AVCL +15,0 (n 7), U1-RACIMOS +43,7 (n 5), U1-ZONAS −14,6 (n 17). Acta: `canasta_7_20261030/ACTA_APERTURA_V3_20261102.md`.
- **NO MEDIDO**: si la ausencia de operaciones de U1-RACIMOS antes del 10-13 es mercado o calentamiento.

## U1-CRUZADO causal — régimen mensual (experimento 1) — 02/11/2026
- **MEDIDO**: tramos causales, E1A/T3/S3 con tope 3×:
  - US 2023-01 → 2024-03: −0,8 (36 operaciones);
  - US 2024-04 → 2025-07: −11,5 (135);
  - NQ desarrollo: +4,4 (64);
  - NQ réplica: +15,6 (109).

  Spearman de la media mensual contra rango, tendencia y volatilidad de las 20 sesiones previas: +0,21 / −0,13 / +0,24, Holm 0,44
  en las tres. Ninguna separa los meses. MDE |rho| ≈ 0,4. `areas_expansion_20261022/u1/regimen_causal/`.
- **NO MEDIDO**: régimen con medidas relativas al nivel (rango / precio) — no pre-registrado; no se mira sobre estos datos.

## Experimentos 2 y 3 e integridad del sellado — 02/11/2026
- **MEDIDO, U1-VOL (W y G escalados por el rango M1 del mes anterior):** ninguna escala deja positivo 2023–25 (−2,1 / −0,9 / −15,2).
  Refutada según su pre-registro. `u1/u1_vol/`.
- **MEDIDO, U1 con sensor NQ:** desarrollo −2,5 (78), réplica −1,0 (111), contra +4,4 y +15,6 con sensor CFD. El CFD aporta.
  `u1/sensor_ejecucion/`.
- **MEDIDO, sellado:** el NQ del 10-07 y del 10-29 está incompleto (7 mil y 69 mil ticks). Canasta v3, revisión 1 con sesiones
  válidas: t = −0,73, no aprueba. Los racimos del sellado son normales (16–36 por día).
- **NO MEDIDO:** las sesiones del 10-07 y el 10-29 completas.

## Holdout — aperturas individuales de las 12 nominadas (código causal), interino — 02/11/2026
- **MEDIDO:** todas EN CURSO, lejos de su N fijo.
  - En contra, con IC90 < 0: CVGAP-NQ −34,9 (20), CVGAP-CFD-NQ −22,9 (16), U1-ES −6,2 (11).
  - A favor, con n chico: U1-ZONAS-AVCL-NQ +15,0 (7), U1-RACIMOS-NQ +43,7 (5), BT2-NQ +6,9 (10), RACIMOS-ES +4,5 (13).
  - Canasta v4, revisión 1 informativa: t −0,93.
  - Integridad: influencia baja.

  Acta: `canasta_7_20261030/ACTA_APERTURAS_INDIVIDUALES_20261102.md`.
- **Auditoría vela a vela (experimento 4):** 0 fallas en las corridas terminadas.

## Auditoría vela a vela de la canasta (experimento 4) y U1-ZONAS-ES en el holdout — 02/11/2026
- **MEDIDO:** 14 de 14 corridas, 0 fallas. U1-ZONAS-ES en el holdout: 2 operaciones, +1,0 (EN CURSO, N fijo 150).

## Holdout contra desarrollo, todo con código causal — 02/11/2026
- **MEDIDO:** ninguna de las 13 reglas difiere significativamente de su DESC + réplica causal tras Holm. Las dos CVGAP son las más
  apartadas (z −2,70 y −2,45, Holm 0,20 y 0,22). `canasta_7_20261030/HOLDOUT_VS_DESARROLLO_20261102.md`.

## Apertura conjunta del holdout (código causal) — 02/11/2026
- **MEDIDO:** 16 reglas (12 nominadas, U1-CRUZADO y 3 forzadas). Todas EN CURSO o NO_CONCLUYENTE; papel de las 3 forzadas SIN_DECIDIR.
  La señal fuerte es mala: CVGAP-NQ y CVGAP-CFD-NQ en alerta (z −2,7 / −2,45). `docs/research/APERTURA_HOLDOUT_CONJUNTA_20261102.md`.

## Programa R: salidas, filtros y maldición del ganador — 03/11/2026
- **MEDIDO:** con las 8 reglas de la v5 agrupadas (467 operaciones DESC, 379 réplica), ninguna de las 28 políticas de salida ni de los
  5 filtros confirma en réplica. Cortar ganancias (tiempo ≤ 60 velas, objetivo 0,5R, BE, trailing) resta R en los dos tramos.
  `programa_r_20261103/`.
- **MEDIDO:** canastas de pistas de 44 familias en su réplica no usada (relanzamiento en R), efecto aleatorio −0,042R
  (IC90 −0,056 a −0,028; 10 de 44 positivas). Las mejores celdas de una grilla grande no rinden fuera de muestra.
- **MEDIDO (familias nuevas del Programa R, 03/11/2026):** PAR-NQES-R, PAR-YMES-R, LEADLAG-GC-EUR-R, VWAP-NQ-R y VWAP-ES-R, en R. Ninguna
  nominada por FDR. PAR-REL (fade del spread) queda refutada: la mitad de las celdas tienen z ≤ −z del tamiz y ninguna es positiva.
  LEAD-LAG GC/EUR queda refutado en 1 minuto. VWAP-REV no tiene potencia (12 a 16 evaluables de 72); su candidata NQ falló integridad.
  `programa_r_20261103/DISENO_FAMILIAS_NUEVAS.md`.
- **NO MEDIDO:** el spread como continuación (sólo como familia hija con linaje); LEAD-LAG sub-minuto; VWAP con disparo menos raro.
- **MEDIDO (03/11/2026):** bug de `riesgo_ops`. Un stop en la entrada daba riesgo ≈ 1e-10, que se dividía, y producía ±1e9 R. Afectó a 6
  campañas en R; se corrigió y se relanzaron, con el mismo desenlace. En U1-6B y U1-6E, las canastas de pistas en réplica quedan
  **en contra con potencia** (−0,036R y −0,041R). `relanzamiento_R_20261102/descartadas_riesgo_flotante/README.md`.
- **MEDIDO (atlas de ideas en R, 03/11/2026, 118/118):** tres componentes de ejecución se confirman en réplica, sobre 15 familias de la
  gramática U1. Stop estructural S3: +0,134R (réplica +0,121R). Objetivo lejano T3: +0,065R. Objetivo cercano T1: −0,070R. Son efectos
  relativos a la media de la familia, y en los tres casos van en la dirección de dejar correr. Las entradas no mueven más de 0,05R.
  `atlas_ideas_r_20261102/RESULTADO_ATLAS_IDEAS_R_20261103.md`.
- **NO MEDIDO:** la transferencia de S3/T3 a gramáticas que no son U1; be=0,5 (sólo 4 familias, no pasa BH).
- **MEDIDO (03/11/2026):** tamiz FDR con cola t (decisión de Nico). Sobre ruido sintético de U1-6E-CONFIRMA, la cola normal nominaba en
  3 de 8 semillas, siempre celdas de 30 a 40 operaciones. En el test de dependencia por sesión, BH baja de 22,3 % a 19,8 % (maxT 11 %).
  `DECISIONES_20261103_COLA_T_FDR.md`.
- **NO MEDIDO (pre-registrado, lanzado 03/11):** INTENTO-FALLIDO, la idea de Nico (aproximación a la zona que no llega y rechaza; vías
  A y B), en 4 fuentes de zonas. `intento_fallido_20261103/PREREGISTRO_INTENTO_FALLIDO.md`. Familias de Gemini corregidas: 6 de 12, en 20
  campañas. `programa_r_20261103/CORRECCIONES_GEMINI_20261103.md`.
- **MEDIDO (relanzamiento con cola t, 03/11/2026):** con la cola t, CVGAP-NQ-R pasa de 11 nominadas a 0. U1-6E-CONFIRMA corre y queda en
  contra con potencia (−0,044R). CVGAP-CFD-NQ conserva 3 candidatas con OOS negativo no concluyente. `relanzamiento_R_20261102/descartadas_cola_normal/README.md`.
- **MEDIDO (Gemini corregidas, 03/11/2026):** 20 campañas, 0 nominadas por FDR. ABSORCION-CLIMAX y ESTRUCTURA-HHLL quedan refutadas en R
  (la mayoría de las celdas significativamente negativas). COMEX-CIERRE-GC sigue viva sin potencia (réplica +0,23R en 27 sesiones).
  WM, POST-MACRO y OVERNIGHT no tienen potencia. `programa_r_20261103/CORRECCIONES_GEMINI_20261103.md`.
- **MEDIDO (INTENTO-FALLIDO v2, 3 de 4 fuentes, 03/11/2026):** en racimos NQ, 320 nominadas en DESC, pero las pistas en réplica dan
  −0,26R. En LUX NQ, +0,12R sin potencia. En AVCL, nada. Las pistas son casi todas «hacia la zona». `intento_fallido_20261103/RESULTADO_INTENTO_FALLIDO.md`.
- **⭐ PISTA DESTACADA (Nico, 03/11/2026): B80_HACIA** de INTENTO-FALLIDO (tras un intento fallido, cuando el precio recupera el 80 % del
  rechazo, entrar hacia la zona). Es la regla que más se repite entre las pistas de las 3 fuentes. Sin confirmación. Línea a profundizar:
  `intento_fallido_20261103/RESULTADO_INTENTO_FALLIDO.md`.
- **MEDIDO (INTENTO-FALLIDO-HACIA, 03/11/2026):** ninguna candidata. En las marginales, la primera pierna corta (alejamiento rápido)
  empeora en las 3 fuentes y en las 2 ventanas, y la entrada con confirmación es la mejor. Nada es positivo todavía.
  `intento_fallido_20261103/RESULTADO_IF_HACIA.md`.
- **NO MEDIDO:** el filtro combinado (`dur_ida` alto + A/H alto + CONF) en datos no usados de 2024-01 a 2025-07.
- **MEDIDO (confirmación del filtro IFH, 2024-01 a 2025-07 en CFD):** NO CONCLUYENTE. 10 sesiones, +0,13R, IC90 −0,46 a +0,67, potencia 0,07.
  El filtro es demasiado restrictivo. `intento_fallido_20261103/RESULTADO_IF_HACIA.md`.
- **MEDIDO (SEGUNDO-INTENTO, 12 campañas, 04/11/2026):** 0 nominadas. 8 terminan SIN_CANDIDATAS y 4 PISTAS_VIVAS con réplica ≤ 0. El
  segundo intento hacia la zona no tiene edge con muestra amplia, y ninguna pista califica para nominación forzada.
  `segundo_intento_20261103/RESULTADO_SEGUNDO_INTENTO.md`.
- **MEDIDO (DOBLE-RETROCESO, 10 activos × 3 resoluciones de tick, 746.496 celdas por canal, 04/11/2026):** 0 nominadas por FDR en
  todos. Las réplicas de las pistas son ≤ 0; van en contra con potencia en USA500 y USA30, y en contra en ES y GBPUSD. Ninguna califica
  para nominación forzada. `doble_retroceso_20261104/RESULTADO_DOBLE_RETROCESO.md`.
- **NO MEDIDO:** 25 o 500 ticks, entrada límite en P4, y paridad con el indicador de NT8.


## 2026-11-18 — ESCALONADAS-M1 (escalera plana en M1 de NQ/ES/YM 2006–2025, partición A5)
- **MEDIDO (DESC):** bruto ≈ 0 en 18/18 celdas (MDE80 0,02–0,03 R, 38.011 series); ninguna definición supera a su placebo. REFUTADA con
  potencia: `docs/research/escalonadas_m1_20261118/RESULTADO.md`.
- **NO MEDIDO:**
  - la escalera en ticks (escala de segundos) con años;
  - la escalera como filtro de entrada de otras reglas (propuesta del 2026-11-18);
  - el holdout A5 (sin abrir, nada que confirmar).

## 2026-11-18 — IB-MADONNA (Initial Balance + Madonna y 10 variantes, NQ/ES/YM M1 2006–2025, A5)
- **MEDIDO (DESC):**
  - el fade del primer rechazo del borde del IB pierde en bruto (V0 −0,128 R, n 3.334);
  - ningún filtro lo da vuelta;
  - sólo la aceptación → continuación es positiva (V3 +0,044, sin BH, neto ≈ 0).
  - Acta v1 (DESCARTADA, se relanza): `docs/research/ib_madonna_20261118/descartada_v1/RESULTADO.md`.
- **NO MEDIDO:**
  - la «Madonna inversa» (a favor de la ruptura tras el rechazo; pista a pre-registrar en los meses REP);
  - la SMT NQ/ES;
  - el holdout A5.

## 2026-11-18 — ORB-A5 e IB-MADONNA relanzada
- **ORB (MEDIDO):** DESC nomina O1 (5 min, +0,118 R), O4, O6 y O7; REP confirma 0 (sin potencia, mismo signo). Acta:
  `docs/research/orb_a5_20261118/RESULTADO.md`.
- **ORB (NO MEDIDO):** holdout A5 (E8) y forward de O1.
- **IB-MADONNA relanzada** (código corregido): idéntica a la v1, V0 −0,128 R, 0 nominadas.

## 2026-11-18 — ORB-A5 O1: confirmación (apertura única del holdout de la familia)
- **MEDIDO:** holdout A5 de NQ/ES/YM + EMD y RTY completos, n 10.082. +0,073 R bruto, p 0,009 contra nivel LORD 0,0036:
  **NO_CONFIRMADA (sin potencia)**. Neto < 0 en todo instrumento y época; NQ 2020–25 −0,03 bruto. Acta:
  `docs/research/orb_a5_20261118/RESULTADO_CONFIRMACION_O1.md`.
- **NO MEDIDO:** ORB con ejecución de menor fricción en R; forward terminal (desde 2026-10-01). Ninguno tiene pre-registro.

## 2026-11-18 — «Atrás» M1 v2 (motor corregido por K40)
- **MEDIDO:** 5 reglas de la v2/v4 en años limpios: canasta −193 R (v1 −386), 1/8 años positivos, **REFUTADA_ATRAS**. EN_CONTRA:
  CVGAP2-GC#11, COMEX, CVGAP-ES-C. NO_CONCLUYENTE: IF-LUX-NQ-R2#1, PREAPERTURA-NQ (≈ 0). Acta:
  `docs/research/atras_m1_20261117/RESULTADO.md`.
- **NO MEDIDO:** reglas de la v2/v3/v4 no medibles en M1 (footprint, ticks o señal CFD).

## 2026-11-18 — Papel M1 v2 (validación de la fuente y largo de OTR930)
- **MEDIDO:** validación M1 contra ticks con el criterio único: sólo OTR930-NQ pasa. Largo de OTR930: negativo en 2012–2025-07 y sin
  régimen detectable (p 0,41–0,95). Actas: `docs/research/papel_m1_20261115/VALIDACION.md` y `LARGO_V2.md`.
- **NO MEDIDO:** ASIA-NQ, TORI-NQ y RANGO0100-NQ en el largo (no pasan la validación). La «noche movida» de ASIA queda como hipótesis
  de desarrollo sin confirmar.

## 2026-11-18 — FILTRO-PICOS (capa de entrada de Nico)
- **MEDIDO:** DESC (80 pruebas) y REP (LORD++) en NQ/ES/YM M1 2006–2022. La capa sólo mejora a bases que pierden y por esperar o
  cancelar, no por los picos. Ninguna combinación con R positivo. **REFUTADA como capa de edge.** Acta:
  `docs/research/filtro_picos_20261118/RESULTADO.md`.
- **NO MEDIDO:** holdout A5 (no se abre: la compuerta económica falla); la capa sobre bases con ventaja neta (hoy no hay en M1 de
  índices); picos estrictos, entrada límite en el pico y escala de segundos (fuera del pre-registro).

## 2026-11-18 — ASIA-NQ: validación M1 corregida y «noche movida» con veredicto
- **MEDIDO:**
  - ASIA en futuros M1 coincide con ticks reales operación por operación; la validación anterior comparaba agregaciones distintas (K47).
  - La variable `noche` no era causal para ASIA (K48). Prueba única de la noche anterior en datos no mirados: +0,035 R/sesión,
    NO_CONFIRMADA (7/20 años).
  - ASIA pierde en bruto en NQ/ES/YM 2006–2011, EMD y RTY. Acta: `docs/research/asia_noche_20261118/RESULTADO.md`.
- **NO MEDIDO:** ASIA en NQ 2012–2025 con futuros M1 (mirado en CFD por el largo v1); filtros intradía conocidos a la hora de entrada
  (p. ej. el rango asiático hasta la entrada), que no tienen pre-registro.

## 2026-11-18 — Punto 1: Franklin en instrumentos nuevos y la canasta T + SOM + Franklin
- **MEDIDO:**
  - Franklin en YM, EMD, RTY y GC (nunca medidos): +0,075 R bruto, NO_CONFIRMADA (59,7 % de instrumento-año positivos); EMD +0,12.
  - Canasta en NQ (descriptivo): neta positiva sólo desde 2020; el forward tarda 88 meses con la mitad del efecto. Acta:
    `docs/research/franklin_confirmacion_20261118/RESULTADO.md`.
- **NO MEDIDO:** costo medido de EMD; SOM y T en aperturas de índices no estadounidenses (sin costos canónicos).

## 2026-11-18 — Punto 4: predictores nuevos del día de tendencia (E0 sin retornos)
- **MEDIDO:** 21 pruebas en REP de A5 (NQ/ES/YM/RTY). Ninguna pasa BH. GEX bajo → más días de tendencia (AUC 0,55, 4/4 índices,
  dosis-respuesta en DESC y REP): NO_CONCLUYENTE por potencia. Acta: `docs/research/dia_tendencia_20261118/RESULTADO.md`.
- **NO MEDIDO:** holdout A5 de la familia (potencia ≈ 0,6 < 0,8: no se abre); GEX como filtro económico de T/ORB/Franklin; FOMC/CPI/NFP
  (sin calendario histórico propio antes de 2023).

## 2026-11-18 — Punto 2: rediseño de ejecución del fade LUX-IMB (con el rescate de Nico)
- **MEDIDO:** 22 ejecuciones × 2 definiciones en DESC (NQ 2006–2022). El bruto cae a la par de la fricción al ensanchar el stop; neto
  < 0 en todas. El rescate suma +0,004 a +0,010 R en DESC y no replica en REP. **REFUTADA_ECONOMICA**; holdout no abierto. Acta:
  `docs/research/luximb_ejecucion_20261118/RESULTADO.md`.
- **NO MEDIDO:** rescate sobre reglas con stop estructural (ORB, `PRECIOS`) y sobre reglas con ventaja neta (T, Franklin), que sólo se
  podrían confirmar en forward.

## 2026-11-18 — GEX a fondo (exploración DESC, EF2)
- **MEDIDO (exploratorio):**
  - la gamma anticipa la magnitud del día más allá de la volatilidad (parcial 0,23);
  - con gamma alta, T, Franklin, SOM y ORB pierden y con baja ganan: la canasta pasa de −0,077 a +0,169 R/día sin gamma alta;
  - las reglas direccionales con gamma no pagan neto.
  - Acta: `docs/research/gex_tendencia_20261118/RESULTADO_EXPLORACION.md`.
- **NO MEDIDO:** la confirmación (holdout A5 sin potencia; REP + HOLDOUT, pendiente de decisión de Nico; forward con GEX diario).
- **MEDIDO (confirmación única, REP + HOLDOUT A5):** filtro de gamma en T + Franklin + SOM. Contraste +0,65 R/día, p 0,0102 (LORD
  rechaza), 8/15 años → NO_CONFIRMADA. La gamma alta es negativa en las 3 reglas en ambos bloques. Acta:
  `docs/research/gex_tendencia_20261118/RESULTADO.md`.
- **NO MEDIDO:** regla de exclusión de gamma alta en forward (pre-registro pendiente; requiere GEX diario).
- **MEDIDO (apéndice 2, mecanismo de gamma):**
  - la exclusión de gamma alta no confirma en EMD/RTY (p 0,24) y no hay efecto en ORB O1 (p 0,48);
  - el fade LUX-IMB con signo opuesto da +0,018 R (p 0,026, 75 % de años);
  - mecanismo NO confirmado: filtro acotado a T/Franklin/SOM en NQ/ES/YM.

## 2026-11-18 — Proxy de gamma desde 2006 (ANCLAJE-PROXY)
- **MEDIDO:**
  - el percentil del VIX reproduce a GEX (Spearman −0,63) y su filtro da −0,48 R/día en DESC 2011+;
  - la lectura 2006–2011 se bloqueó por K49 (potencia 0,09, harían falta 15.633 días). Acta:
    `docs/research/anclaje_proxy_20261118/RESULTADO.md`.
- **NO MEDIDO:** la lectura 2006–2011 (quedó sin gastar).

## 2026-11-18 — Option Alpha en futuros (OPTION-ALPHA)
- **MEDIDO:** las 8 reglas del Top 20 Live de Option Alpha y 5 contrastes contra control, DESC A5 2006–2025 en ES, NQ y YM: 0/13 pasan
  BH q 0,10 y las 8 tienen R neto negativo. Acta: `docs/research/option_alpha_20261118/RESULTADO.md`.
- **NO MEDIDO:** REP y holdout A5 (sin nominadas), los filtros macro (VIX, IVR, FOMC, cierre anticipado: fuera por pre-registro), RTY/EMD.

## 2026-11-19 — T de FundedSync: régimen o sobreajuste (T-REGIMEN)
- **MEDIDO:** grilla de 81 variantes de T en NQ 2008–2026-09: 81/81 positivas desde el quiebre 2021-02-10 (mediana +0,149 R/op neto),
  PBO 0,17, 0/81 positivas antes → REGIMEN_ROBUSTO. Acta: `docs/research/t_regimen_20261118/RESULTADO.md`.
- **NO MEDIDO:** T desde la fecha de la versión del vendedor (falta la fecha), vigilancia secuencial, mecanismo (gamma: ya medido en la
  canasta y NO_REPETIR).

## 2026-11-19 — Roboquant en futuros (ROBOQUANT)
- **MEDIDO:** RQ1–RQ8 y 7 contrastes en DESC A5 2006–2025 (ES, NQ, YM): 5 nominadas por bruto (RQ1, RQ2, RQ5, RQ6, RQ2−RQ2N), neto
  negativo en todas. Acta: `docs/research/roboquant_20261118/RESULTADO.md`.
- **NO MEDIDO:** REP y holdout (K49: potencia en días 0,04–0,07), filtros macro, curva bruto–stop de RQ5/RQ6, RTY/EMD.

## 2026-11-19 — Fricción de RQ2/RQ5/RQ6 (FRICCION-RQ)
- **MEDIDO:** curva bruto–stop (m 1–3 y salida al cierre) en DESC: RQ5 TIMING, RQ6 y RQ2 MEJORA_SIN_NETO; bruto en puntos constante;
  una por día sin efecto; juntar RQ5+RQ6 empeora; salida límite ≤ +0,012 R. Con contrato fijo RQ5/RQ6 positivos en ES y NQ
  (exploratorio). Acta: `docs/research/friccion_rq_20261119/RESULTADO.md`.
- **NO MEDIDO:** entrada con orden límite en estas reglas, spread por hora del día, comisión de una firma concreta (el canónico usa la
  máxima), tamaño ∝1/√riesgo pre-registrado.

## 2026-11-19 — Spread por hora (target-free)
- **MEDIDO:** spread ask − bid por hora CT en NQ (2,7–3,6 ticks), ES (≈ 1,1, 95 % a 1 tick) e YM (1,7–2,1), ago-2025 → mar-2026: el
  canónico es correcto y la hora ahorra ≈ 4 % de la fricción de NQ. Acta: `docs/research/spread_hora_20261119/RESULTADO.md`.
- **NO MEDIDO:** slippage real por lado (sigue siendo el supuesto de 1 tick), spread antes de 2025.

## 2026-11-19 — R, Z y A20 en R; tamaño en Franklin y SOM (NETO-PISTAS)
- **MEDIDO:** R (AtrPhase) con stop 0,25 × ATR20: REGIMEN_ROBUSTO (81/81, PBO 0,23, 16/19 años, +0,27 R neto); Z INTERMEDIO (fábrica en
  pico); A20 SOBREAJUSTE_PROBABLE en la ventana completa y meseta positiva sólo desde 2017-11 (descriptivo); prefijo idéntico en las tres;
  esquemas de tamaño S0–S4 de Franklin y SOM sin confirmación en EMD+RTY. Acta: `docs/research/neto_pistas_20261119/RESULTADO.md`.
- **NO MEDIDO:** k < 0,25 en R, R/Z/A20 desde la fecha de la versión del vendedor, A20 con ventana desde el quiebre pre-registrada.

## 2026-11-19 — SOM y Franklin con los procedimientos de T (REGIMEN-SOM-FRANKLIN)
- **MEDIDO:** grillas de 81 (SOM) y 32 (Franklin): bruto en meseta (SENAL_ROBUSTA las dos), régimen neto no (SOM PBO 0,84 desde 2017-11;
  Franklin sin quiebre y 7/32 netas positivas); prefijo idéntico. Acta: `docs/research/regimen_som_franklin_20261119/RESULTADO.md`.
- **NO MEDIDO:** curva bruto–stop en puntos de SOM y Franklin, EMD/RTY en la grilla.

## 2026-11-19 — Filtros causales para SOM y Franklin (MEJORA-SF)
- **MEDIDO:** 9 contrastes en DESC: nominadas SOM-fricción (+0,089), Franklin-ATR alto (+0,172) y Franklin-VIX alto (+0,211); REP bloqueado
  por K49 (potencia 0,05–0,06). Acta: `docs/research/mejora_sf_20261119/RESULTADO.md`.
- **NO MEDIDO:** el contraste VIX/ATR de Franklin en YM/EMD/RTY/GC, forward.

## 2026-11-19 — A20 desde su quiebre (A20-REGIMEN)
- **MEDIDO:** procedimiento de T desde 2017-11: 81/81 positivas pero PBO 0,39, 0/81 en 2017–2021 y ES negativo → INTERMEDIO. Acta:
  `docs/research/a20_regimen_20261119/RESULTADO.md`.

## 2026-11-19 — Carril 2, lote 1 (CARRIL2-LOTE1)
- **MEDIDO:** IBS+VIX, Double Seven, Turnaround Tuesday y cambio de mes en DESC (motor de barras K28, salidas en holdout descartadas): 0/8 en
  BH, fricción ≈ 0,015 R, MDE ≈ 0,14–0,21 R → SIN_EVIDENCIA. Acta: `docs/research/carril2_20261119/RESULTADO_LOTE1.md`.
- **NO MEDIDO:** entrada a las 15:55 (el motor entra 18:00), resto del Carril 2 (eVRP, VIX alto, pre-FOMC, Dynamic Breakout II, rotación ES/GC, overnight).

## 2026-11-19 — Tamaño sin sesgo de nivel de precio (TAMANO-K52)
- **MEDIDO:** contratos ∝ 1/ATR20 y variante raíz contra riesgo constante en RQ5, RQ6, SOM y Franklin (DESC): Δ ≈ 0 en las cuatro. Acta:
  `docs/research/tamano_k52_20261119/RESULTADO.md`.

## 2026-11-19 — Carril 1 del catálogo de Antigravity (FLUJOS-MACRO)
- **MEDIDO:** FM1–FM8 y controles en DESC (calibración v2 post-K53): FM1, FM2 y FM1−FM1N nominadas por bruto, neto negativo; REP sin potencia.
  Acta: `docs/research/flujos_macro_20261119/RESULTADO.md`.
- **NO MEDIDO:** causa de la discrepancia M1↔ticks de FM7 (42/209 sesiones comunes), filtros macro (fuera por pre-registro).

## 2026-11-19 — Carril 2, lote 2 (régimen de volatilidad, Dynamic Breakout II, rotación ES/GC)
- **MEDIDO:** 6 reglas + 6 controles en DESC A5: 0/12 en BH; pico de VIX y compresión z con p ≈ 0,02 sin pasar multiplicidad; P80 y DBO
  negativos. Acta: `docs/research/carril2_20261119/RESULTADO_LOTE2.md`.
- **NO MEDIDO:** overnight largo de Concretum (motor sin entrada a hora fija entre sesiones) y pre-FOMC (sin potencia sola).
- **CAUSA RAÍZ FM7 (K54):** el kernel de ticks de Kaggle no tenía el parquet de CBOE; FLUJOS-MACRO y OPTION-ALPHA cayeron en silencio al
  respaldo (RV5 / ATR) y ticks y M1 midieron reglas distintas. Guardas: `a5_campana.insumos_distintos` y `tablas.insumos_externos`.

## 2026-11-19 — EXTERNAS-28 cerrado
- **MEDIDO:** fase 0 en NQ, ES, YM y GC: 4/114 pasan la fricción (Dual Thrust); DESC de esas 4 (auditoría de Gemini): neto ≈ 0. Acta:
  `docs/research/externas_a5_20261118/RESULTADO.md`.
- **NO MEDIDO:** REP (potencia 0,01) y las 110 descartadas con otro stop o en otra escala.

## 2026-11-19 — Auditoría de fechas fijas de FundedSync
- **MEDIDO:** T y R en NQ con las listas de fechas del vendedor desactivadas: T SESGO_VENDEDOR chico (+0,186 → +0,181 R/op 2021–26), R inocua.
  Acta: `docs/research/auditoria_exclusiones_fs_20261119/RESULTADO.md`.
- **NO MEDIDO:** el mismo control en los demás módulos de FundedSync (Z usa `ZETA_NON_FULL_NYSE`, una lista de días no completos de NYSE).

## 2026-11-19 — Transferencia de Z y VZ a RTY/EMD (sólo DESC)
- **MEDIDO:** Z +0,146 R (p 0,085, n 97, casi todo RTY) y VZ +0,035 R (p 0,21) en meses DESC: mismo signo que en NQ/ES, sin significancia.
  Acta: `docs/research/transfer_rty_emd_20261119/RESULTADO.md`.
- **NO MEDIDO:** REP de RTY/EMD para estas reglas (sellado, sin potencia K49); Z en EMD (M1 incompleto).

## 2026-11-19 — Z-PICO (¿el pico de fábrica de Z es sobreajuste? ¿Russell tiene pico?)
- **MEDIDO:** NQ: fábrica 6.ª de 27, exceso dentro del ruido de selección (p 0,55) pero grilla 2018+ +0,146 R/op (23/27, p 0,001). RTY (DESC):
  sin pico (fábrica 15.ª) y meseta (26/27 positivas, mediana +0,15). Acta: `docs/research/z_pico_20261119/RESULTADO.md`.
- **NO MEDIDO:** REP de RTY (sellado); Z como grilla promediada en forward.

## 2026-11-19 — CONFLUENCIA (señales intradía con bruto real)
- **MEDIDO:** DESC NQ+ES: contraste +0,021 (p 0,09), confirmadas −0,004; señales casi redundantes (Franklin = FM1 en dirección el 100 % de los
  días). Acta: `docs/research/confluencia_20261119/RESULTADO.md`.
- **NO MEDIDO:** REP (sin nominadas); Dual Thrust (sin operaciones guardadas).

## 2026-11-19 — CARRIL2-CIERRE (entrada 15:56 vs 18:00)
- **MEDIDO:** 0/8 en BH; contrastes −0,056 a +0,022 R: la hora de entrada no explica la debilidad del lote 1. Acta:
  `docs/research/carril2_20261119/RESULTADO_CIERRE.md`.

## 2026-11-19 — CARRIL2-CRASH (filtro de curva de VIX invertida)
- **MEDIDO:** DESC 2011–2017: invertida +0,240 R, normal −0,043, contraste −0,284 (p 0,99): refutado con el signo contrario. Acta:
  `docs/research/carril2_20261119/RESULTADO_CRASH.md`.
- **NO MEDIDO:** REP (sin nominada); otros umbrales (no se ajustan después de mirar).

## 2026-11-19 — SELECTIVIDAD (regla propia de una perilla)
- **MEDIDO:** pureza del día → continuación al día siguiente: dosis-respuesta inversa (−0,037 R por banda, p 0,997; banda superior −0,196).
  Acta: `docs/research/selectividad_20261119/RESULTADO.md`.
- **NO MEDIDO:** REP (sin nominadas); el fade de días limpios (no pre-registrado).

## 2026-11-19 — LUCID-GUIA (cuatro tamaños, tiempos, cartera con 5 fondeadas, cumplimiento)
- **MEDIDO:** EV por examen y tiempos (pasar, quemar, primer retiro) en 25K–150K para T, T+R, T+R+ZB y T+R+ZB+SOMEOD; cartera de 24 meses con
  los límites de Lucid y el cierre al pasar a live; días con direcciones opuestas entre reglas (cobertura). Actas:
  `docs/research/lucid_guia_20261119/RESULTADO.md` y `CUMPLIMIENTO.md`.
- **NO MEDIDO:** valor de la cuenta live; consistencia de 40 %; solapamiento horario de las operaciones opuestas (sin hora de salida);
  tamaño máximo de la fondeada si escala; coordinación entre usuarios de FundedSync.

## 2026-11-19 — LUCID-GUIA extra (tramo 2025-08 → 2026-09 y minis)
- **MEDIDO:** R/mes por regla y por año hasta 2026-09; Lucid con la media de cada período; micros vs 1–2 minis vs 10 micros en los cuatro
  tamaños. Acta: `docs/research/lucid_guia_20261119/RESULTADO_PERIODO_Y_MINIS.md`.
- **NO MEDIDO:** piso y DLL intradía (pesan con minis); después del 2026-10-01 (terminal sellado).

## 2026-11-19 — LUCID-PLAN (elección del plan y reproducción en el holdout ya abierto)
- **MEDIDO:** 872 planes (tamaño, canasta, contratos, DLL, consistencia, retiro) con piso y DLL intradía; 300 combinaciones con evaluaciones a
  la vez y tres medias; reproducción de los planes A y B sobre las operaciones del holdout de FUNDEDSYNC publicadas el 16-nov. Acta:
  `docs/research/lucid_plan_20261119/RESULTADO.md`.
- **NO MEDIDO:** R y Z con su stop en el holdout (sin MAE en esos archivos); Z-banda en el holdout; tamaño de la fondeada si escala.

## 2026-11-19 — PICOS-DEFENDIDOS (auditoría del PR #200 y versión A5)
- **MEDIDO:** nada con desenlaces. Auditoría contra los aprendizajes de la semana (`docs/research/agente/AUDITORIA_PICOS_DEFENDIDOS_20261119.md`);
  preflight de la versión A5 en verde.
- **NO MEDIDO:** la campaña A5 (`docs/research/picos_defendidos_a5_20261119/`: calibración M1 contra ticks, DESC, REP); la grilla del PR
  (no se lanza).

## 2026-11-19 — PICOS-DEFENDIDOS-ES (embudo, réplica de pistas)
- **MEDIDO:** DESC 2025-08 → 2026-03: 0 nominadas (maxT t máx. 2,28). Réplica 2026-04 → 09 de las 20 pistas: 0/20 confirmadas (Simes p 0,999);
  canasta −0,141 R, IC90 [−0,207; −0,074], potencia 0,9999 → FIN SIN_CANDIDATAS, en contra con potencia. Estado:
  `docs/research/picos_defendidos_20261119/embudo/PICOS-DEFENDIDOS-ES/`; auditoría: `docs/research/picos_defendidos_20261119/AUDITORIA_DESC.md`.
- **NO MEDIDO:** la versión A5 (18 años de M1), que es la que mide la regla de la captura.

## 2026-11-19 — Revisión de lo descartado (épocas de fricción) y frecuencia de PICOS-DEFENDIDOS
- **MEDIDO:** RQ5, RQ6, FM1, FM2 y A20 por época (2006–2017 contra 2018–2025) en DESC y REP; conteo de eventos de PICOS-DEFENDIDOS por diseño e
  instrumento (sin desenlaces). Acta: `docs/research/REVISION_DESCARTADAS_20261119.md`.
- **NO MEDIDO:** Dual Thrust (EXTERNAS-28) por época; holdout A5 de RQ5; A20 en forward.

## 2026-11-19 — A20-MULTIACTIVO
- **MEDIDO:** A20 (fábrica + 8 vecinos) en YM, RTY y EMD, DESC 2018–2025: negativa en los tres, 0/24 vecinos positivos → NO_TRANSFIERE.
  Acta: `docs/research/a20_multiactivo_20261119/RESULTADO.md`.
- **NO MEDIDO:** REP y HOLDOUT de estos índices (REP guardado sin leer; HOLDOUT descartado).

## 2026-11-20 — RQ5-REGIMEN
- **MEDIDO:** fábrica y 324 celdas en NQ/ES/YM/RTY/EMD, DESC 2018–2025: REGIMEN_ROBUSTO (+0,050 R, p 0,045; 10/10 vecinos; 3/4 índices);
  salida al cierre no mejora; sup-F 2017-08. Acta: `docs/research/rq5_regimen_20261119/RESULTADO.md`.
- **NO MEDIDO:** holdout A5 (potencia 0,60 / 0,24 < 0,8: no se abre sin decisión de Nico); forward.

## 2026-11-20 — RQ5-REGIMEN, holdout A5 (apertura autorizada por Nico, hasta 2026-09-30)
- **MEDIDO:** fábrica, cinco índices, meses HOLDOUT 2018-01 → 2026-09: n 1.871, +0,027 R (p 0,23; Fisher 0,057) → NO_CONCLUYENTE.
  Acta: `docs/research/rq5_regimen_20261119/RESULTADO_HOLDOUT.md`.
- **NO MEDIDO:** terminal desde 2026-10-01 (sellado); forward.

## 2026-11-20 — A20 en NQ: holdout A5 no limpio
- **MEDIDO:** desglose descriptivo por bloque A5 de la fábrica en NQ 2018–2026-09 (DESC +0,080, REP −0,038, HOLDOUT +0,128). No es un holdout:
  esos meses ya los usó A20-REGIMEN. Nota: `docs/research/a20_regimen_20261119/NOTA_HOLDOUT_A5.md`.
- **NO MEDIDO:** forward de A20 (única confirmación limpia).

## 2026-11-20 — FILTROS-CONTEXTO (VIX, VVIX, GEX, DIX, SKEW, VIX9D/VIX, COT)
- **MEDIDO:** 35 contrastes de tercil (7 indicadores × A20, T, R, Z-banda en NQ y RQ5 en cuatro índices) en DESC 2018-01 → 2025-07. 0
  nominadas por BH q 0,10 → SIN_FILTRO. `docs/research/filtros_contexto_20261120/RESULTADO.md`.
- **NO MEDIDO:**
  - el put/call de CBOE (la serie local termina en 2019);
  - el COT de YM y RTY;
  - R y Z-banda con potencia (MDE 0,6–1,0 R).

## 2026-11-20 — A20 NQ, holdout terminal (apertura pedida por Nico)
- **MEDIDO:**
  - Fábrica en las sesiones del 2026-10-01 al 2026-11-16: n 29, +1,10 R/op, p 0,072, potencia 0,08 → NO_CONCLUYENTE.
  - A20 es sólo corta. Su R mensual depende del retorno de NQ (−1 R por cada 1 %), con un intercepto positivo (descriptivo).
  - `docs/research/filtros_contexto_20261120/RESULTADO_HOLDOUT_TERMINAL_A20.md`.
- **NO MEDIDO:**
  - la correlación de A20 con T, R y Z y la canasta conjunta;
  - el forward de A20.

## 2026-11-20 — CANASTA-CORRELACION (A20, T, R, Z-banda, RQ5)
- **MEDIDO:**
  - Correlaciones diarias y mensuales de las fábricas y canastas a 1 R, en DESC + REP 2018-01 → 2025-07.
  - T + R + Z-banda + RQ5 NQ: t 5,17, caída −23 R.
  - A20 no cubre.
  - `docs/research/canasta_correlacion_20261120/RESULTADO.md`.
- **NO MEDIDO:**
  - el tamaño reducido de A20;
  - la canasta en el forward;
  - la paridad NT8 de las estrategias nuevas.

## 2026-11-20 — Curvas del vendedor de FundedSync
- **MEDIDO:** los 15 módulos en NQ 2022–2026 y 2010–2021 (t mensual, bruto y neto). `docs/research/verif_vendedor_20261120/RESULTADO.md`.
- **NO MEDIDO:** con qué unidades y costos grafica el vendedor.

## 2026-11-21 — REMEDICION-FS-IL
- **MEDIDO:** los 15 módulos con la traducción corregida; V pasa a t 2,87 desde 2022. `docs/research/remedicion_fs_il_20261121/RESULTADO.md`.
- **NO MEDIDO:** la correlación de V con la canasta; A20-REGIMEN, FILTROS-CONTEXTO y CANASTA-CORRELACION con la A20 nueva.

## 2026-11-26 — CARTERAS-LOCALES-CORRELACION
- **MEDIDO:** correlación y curvas de INTRADIA8, INTERDIA3, C2VZ_2, P_OPT_SF_v2 y la canasta TRZQ, por bloque A5. `docs/research/carteras_locales_correlacion_20261126/RESULTADO.md`.
- **NO MEDIDO:** el terminal de las carteras distintas de P_OPT_SF_v2.

## 2026-11-26 — ESTABILIDAD-CARTERA
- **MEDIDO:** caída may–sep 2026 por estrategia; 3 mitigaciones walk-forward; tamiz de ≈ 60 series por aporte de estabilidad. `docs/research/estabilidad_cartera_20261126/RESULTADO.md`.
- **NO MEDIDO:**
  - Carril 2 (salvo C2_VZ/EVRP) después de 2025-07;
  - N y F por la cadena A5;
  - forward de la cartera mixta.

## 2026-11-26 — ADAPTAR-PRESENTE 1 y FS-NFCO-A5
- **MEDIDO:**
  - topes de T y F escalados por precio: no se adoptan;
  - O confirma en REP de A5 y N queda NO_CONCLUYENTE;
  - F y C sin nominar.
- **NO MEDIDO:**
  - la fracción en el tope de la variante de T (el kernel reporta el riesgo con el tope fijo);
  - O con tamaño fijo;
  - E con stop y objetivo en proporción.

## 2026-11-26 — CARRIL2-EXTENSION
- **MEDIDO:** 24 definiciones de Carril 2 hasta 2026-09 (DESC/REP). `docs/research/carril2_extension_20261126/RESULTADO.md`.
- **NO MEDIDO:** el holdout A5 de CARRIL2_A5 (sin abrir).

## 2026-11-26 — REGLA-CARTERA
- **MEDIDO:** regla fija de suma decorrelacionada con validación fuera de tiempo (2023-07 → 2026-09). `docs/research/regla_cartera_20261126/RESULTADO.md`.
- **NO MEDIDO:**
  - el forward;
  - F, C, N y O dentro de EdgeLabCartera en NT8.

## 2026-11-27 — AUDITORÍA DE CARTERA (Antigravity) y revisión de Claude
- **MEDIDO (EF2, sin pre-registro, contado después: 169 pruebas):**
  - auditoría de REGLA-CARTERA a igual volatilidad (la regla no supera a la actual);
  - variantes FUNDEDSYNC con stop ATR, leyendo los meses HOLDOUT A5;
  - 6 mecanismos en 15 mercados M1 + 8 M1DK (8/99 positivos en DESC y REP, ninguno con t ≥ 2 en REP);
  - 5 reglas cripto en 8 perpetuos de Binance (3 positivas en DESC y REP);
  - 7 asignadores en walk-forward;
  - Monte Carlo de props (simuladores calibrados K28; reglas de retiro distintas a `cartera_lucid.py`).

  Fuentes: `docs/research/auditoria_cartera_20261126/RESULTADO.md` y `REVISION_CLAUDE.md`.
- **NO MEDIDO:**
  - cripto con universo punto en el tiempo, deslizamiento y su HOLDOUT A5;
  - tendencia diversificada no-equity como hipótesis única pre-registrada;
  - paridad NT8 de N y SOMEOD;
  - tamaño por cuenta con el simulador calibrado de LucidFlex;
  - variantes FUNDEDSYNC en el terminal y el forward.

## 2026-11-27 — PRESET-DIVERSIFICADA (NT8 + cuentas)
- **MEDIDO:**
  - paridad del arnés de la cartera de 10 (≥ 98,8 % emparejadas contra NT8; 0 descuadres), con la zona horaria corregida;
  - tamaño por cuenta LucidFlex de 8 contra 10: la de 10 baja la P(cobrar) en 25K, 50K y 150K.

  Fuente: `docs/research/preset_diversificada_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - N en el Strategy Analyzer de NT8;
  - el precio de entrada de Franklin y ES5N en NT8 contra el arnés;
  - la cartera de 10 en una cuenta personal.

## 2026-11-27 — TENDENCIA-NO-EQUITY
- **MEDIDO:** TSMOM mensual en 14 ETFs no-equity, DESC de A5 (t 0,96, SIN_EVIDENCIA, MDE Sharpe 0,76).
  Fuente: `docs/research/tendencia_no_equity_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - la réplica (REP) y el HOLDOUT A5 (DESC no pasó);
  - futuros reales con más mercados.

## 2026-11-27 — CRIPTO-PIT
- **MEDIDO:** 3 reglas cripto congeladas con universo top-25 punto en el tiempo (239 monedas, con dadas de baja) y 20 pb ida y vuelta.
  El 1/N da DESC+REP t 1,21 y REP negativa: viva sin evidencia, no pasa al holdout.
  Fuente: `docs/research/cripto_pit_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - HOLDOUT A5 de `CRIPTO_BINANCE` (sigue sellado);
  - ejecución real (maker contra taker) y forward.

## 2026-11-27 — Revisión «demasiado estricto» (pedida por Nico)
- **MEDIDO:**
  - planes de cuenta por ventaja por mes (`preset_diversificada_20261127/VENTAJA_POR_MES.csv`);
  - persistencia del barrido de Kaggle (Fisher p 0,014);
  - potencia del overnight del Russell (228 meses);
  - diagnóstico cripto top-8 punto en el tiempo (`cripto_pit_20261127/RESULTADO_TOP8.md`).
- **Corregido:**
  - stops ATR de FundedSync (vienen de `fundedsync_prop_opt_20261122`, no del holdout);
  - universo de `Regla_V2_Clean`;
  - «al nivel del azar».
- **NO MEDIDO:**
  - el modelo de retiros de Lucid contra las reglas reales;
  - `Regla_V2_Clean` con micros enteros en NT8.

## 2026-11-27 — DLL intradía en el simulador de cuentas
- **MEDIDO:** camino intradía minuto a minuto de las 10 estrategias de la cartera NT8; planes LucidFlex con el DLL sobre el mínimo
  intradía. El tamaño grande se infla 35–40 % si el DLL se aplica al cierre; en la 150K, 2 micros es el punto robusto.
  Fuente: `docs/research/preset_diversificada_20261127/RESULTADO.md` §6.
- **NO MEDIDO:**
  - deslizamiento creciente con el tamaño;
  - el DLL de otras props (Tradeify y Topstep no tienen DLL; sus planes no se recalcularon).

## 2026-11-27 — Segunda revisión «demasiado estricto»
- **MEDIDO:** sensibilidad del DLL intradía con la cota optimista (cierre de cada vela) en la 150K (`SENSIBILIDAD_DLL_150K.csv`).
- **Corregido:** la regla de cartera a igual riesgo baja la caída ≈ 35 % (números de la auditoría, `AUDITORIA_RESUMEN.json`).
- **NO MEDIDO:** la versión operable de la regla (sin F/C, pesos acotados) en el simulador de cuentas con DLL intradía.

## 2026-11-27 — CANASTA-AMPLIA (el N diluye)
- **MEDIDO (EF2, registro posterior):**
  - encogimiento DESC → REP/HOLDOUT en el pozo de 40 series (b 0,43 / 0,70);
  - canasta por regla fija (DESC > 0);
  - pozos sellados (Carril 2 replica como canasta: REP t 3,11; Kaggle y cripto no);
  - la intradía ampliada con más de lo mismo empeora.

  Fuente: `docs/research/canasta_amplia_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - HOLDOUT A5 de la canasta Carril 2 sellada (pre-registrado, bloqueado por K27);
  - forward de Carril 2.

## 2026-11-27 — CONFIANZA-SIN-FORWARD (Carril 2 fuera de mercado, fuera de período y contra placebo)
- **MEDIDO:**
  - **Transferencia:** Carril 2 (5 reglas) en 8 índices extranjeros 1990–2026: Sharpe 0,50, t 3,02. Afuera decae: 0,24 desde 2009
    y 0,16 desde 2019.
  - **Período anterior:** EE. UU. 1990–2005: Sharpe 1,01, t 4,05. Es la muestra de publicación de varias de estas reglas.
  - **Placebo:** canasta sellada menos control N, Sharpe 0,46, t 2,07. En el HOLDOUT, regla 1,06 contra control 0,37.
  - **Sharpe deflactado:** Carril 2 (DESC+REP) 0,90.

  Fuente: `docs/research/confianza_sin_forward_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - cripto 2019-09 → 2020-12;
  - T, R y Z en índices extranjeros con M1 de Dukascopy;
  - TERMINAL y forward de Carril 2.

## 2026-11-27 — BONOS-RATIOS (ratio GD/AL de bonos argentinos, diario)
- **MEDIDO:**
  - Reversión a la media de 20 ruedas con salto de una rueda: 4/4 pares en DESC; replica en GD35/AL35, GD41/AL41 y GD38/AE38, no en
    GD30/AL30.
  - Fuerte con cepo (2021–2023); sin significancia desde 2025-04. Desvío de 2 sd 0,8–1,7 % contra un costo de ≈ 0,36 %.

  Fuente: `docs/research/bonos_ratios_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - el intradía y el spread real, que hay que grabar hacia adelante;
  - el P&L de cualquier regla;
  - los meses HOLDOUT de A5.

## 2026-11-27 — CRIPTO-V3-2019 (canasta v3 congelada antes de su muestra)
- **MEDIDO:**
  - Meses DESC+REP 2019-10 → 2020-12: +234 USD/mes, t 1,64 (NO_CONCLUYENTE, potencia ≈ 0,18).
  - XSMOM t 2,27; BAB t −0,26.

  Fuente: `docs/research/cripto_v3_2019_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - los meses HOLDOUT de 2019–2020, sellados porque la familia ya usó su apertura;
  - el forward.

## 2026-11-27 — TRZ-EXTRANJEROS (T, R y Z de la cartera en índices europeos)
- **MEDIDO:**
  - Calibración del circuito HistData → arnés con el Nasdaq CFD: T y R calibran; Z no.
  - Canasta T+R en DAX, FTSE, CAC y EuroStoxx (2010–2026): t −4,57, EN_CONTRA.
  - T bruto ≈ +0,03 R (≤ 0 sin cortes de datos); R bruto ≈ 0.

  Fuente: `docs/research/trz_extranjeros_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - Z (no calibra con CFD);
  - Nikkei y ASX (hora no confiable);
  - futuros reales FDAX/FESX/Z/NKD.

## 2026-11-27 — BONOS-ROTACION (técnica swing de la charla con comisión cero)
- **MEDIDO:**
  - Canasta EN_CONTRA (DESC t −8,1).
  - El bruto es positivo en 3/4 pares, pero menor que el spread; GD30/AL30 da ≈ 0 bruto en REP.
  - Condiciones de VetaFLAT relevadas: 0 % de aranceles, cupo de 175–400 %, bonos de aire de un día.

  Fuente: `docs/research/bonos_rotacion_20261127/RESULTADO.md`.
- **NO MEDIDO:** la versión intradía (velas de 5 s a 30 min). Falta intradía histórico, y el endpoint de Open BYMA Data no fue autorizado
  desde el entorno.

## 2026-11-27 — AL29/AL30: operaciones del amigo en Matriz (descriptivo, sin prueba contada)
- **MEDIDO (descriptivo):**
  - Reconstrucción: 2026-11-26, ratio 1,0389 → 1,0274 en 11 minutos, +47.500 $ sobre ≈ 4,3 M; toda la ganancia en la pata AL29.
  - Liquidez: AL29 ≈ 120× menos volumen que AL30, spread 0,73 % contra 0,085 %, exceso de rango diario mediano 0,65 % desde la salida del cepo.
  - Ratio al cierre: autocorrelación −0,16 y Roll 0,54 % desde la salida del cepo, probablemente por precios viejos de AL29.

  Fuente: `docs/research/biblioteca_ideas_20261028/OPERACIONES_AMIGO_AL29_AL30_MATRIZ_20261127.md`.
- **NO MEDIDO:** la regla intradía pasiva (límite en AL29 cubierta en AL30). Falta intradía: historial del amigo, API de Primary vía Veta
  (cobertura de BYMA sin verificar) o grabación hacia adelante.

## 2026-11-28 — METASIMU_BETA_TIMING (M5, auditoría del meta-simulador)
- **MEDIDO:** CME D1+H1 (241 estrategias del catálogo, 7 orígenes, 126 meses DESC+REP):
  - Top-10 timing 0,29 (t 0,95) y exposición 0,38 (t 1,22) en la v3, con 100 desplazamientos (la v1 decía 0,19 y 0,52);
  - no validadas promediadas: timing 0,21;
  - el prior es sesgo comprado.

  Fuente: `docs/research/metasimu_beta_timing_20261128/RESULTADO.md`.
- **NO MEDIDO:**
  - FX H1, 16 ETFs y las 12 reglas multi-activo (datos en la máquina de Antigravity; `--completo`);
  - el nulo multi-activo;
  - el timing en M2–M4 completos (M6 propuesto).

## 2026-11-29 — META_SIMULADOR_EDGELAB_V2 + M5 completo + auditorías cripto y ASX (corrida en la nube)
- **MEDIDO:**
  - V2 (56 series, 16 orígenes): timing P1/P2 0,59–0,66 (t 2,0–2,3, pasan BH); P5 0,34; K óptimo 5–15; neteo sin ahorro; regenerar cada 12 m
    0,32 (no significativo).
  - M5 completo: Top-10 timing 0,49 (t 1,59).
  - Cripto spot: CM4 resiste (compradora t 2,93; post-margen t 1,91); OFI no.
  - ASX con AXVI: nada.

  Fuentes: `metasimu_v2_20261128/RESULTADO.md`, `metasimu_beta_timing_20261128/RESULTADO.md`,
  `cripto_ofi_pre_2017_2020_20261128/RESULTADO.md` y `carril2_vol_local_20261127/RESULTADO.md`.
- **NO MEDIDO:**
  - el HOLDOUT A5 de la familia del motor (63 meses sellados);
  - el forward;
  - el motor con datos de Yahoo idénticos a los de la copia local de Antigravity.

## 2026-11-29 — VÍAS DE RENTABILIDAD: libro de evidencia unificado (síntesis, sin prueba contada)
- **MEDIDO (descriptivo, sobre números ya publicados):** posterior del Sharpe neto en vivo por candidata, usando sólo muestras limpias.
  - Carril 2: 0,47, P(>0) 0,98.
  - CM4 / OFI: 0,54 / 0,49.
  - Macro RP: 0,33.
  - Motor V2: 0,37.
  - NQ T+R: 0,42, bimodal.
  - Cartera de capital propio: Sharpe 0,89, P(>0) 0,98, estable en 4 sensibilidades.

  Fuentes: `vias_rentabilidad_20261129/VIAS.md` y `TABLAS.md`, `tools/vias_rentabilidad.py`.
- **NO MEDIDO:**
  - las correlaciones del motor y de CM4 con Carril 2 (hoy son supuestos declarados);
  - los HOLDOUT A5 del motor, CM4, MVC1 y FXF3;
  - el forward de la cartera completa;
  - los simuladores de cuenta calibrados (K28).

## 2026-11-29 — Correlaciones de las vías y pre-registro de la apertura del motor V2 (descriptivo; 1 prueba contada, sin leer)
- **MEDIDO (DESC+REP):** correlaciones mensuales con IC90.
  - motor–Carril 2: −0,09 (supuesto 0,4);
  - motor–Macro RP: 0,02;
  - motor–MVC1: 0,49;
  - CM4–Carril 2: −0,01.
- **Ensayo del motor:** reproduce el V2 publicado. Sin reglas de Carril 2 da total 0,55 y timing 0,31.

  Fuentes: `vias_rentabilidad_20261129/CORRELACIONES.json` y `metasimu_v2_holdout_20261129/ENSAYO_DR.json`.
- **NO MEDIDO:**
  - el HOLDOUT A5 del motor (51 meses; pre-registrado y bloqueado por K27);
  - el control nulo del motor en el holdout.

## 2026-11-29 (tarde) — Apertura del HOLDOUT A5 del motor V2, «diseñar en el pasado» y K66
- **MEDIDO (exceso de caja, regla congelada):**
  - holdout de 51 meses: Sharpe 0,84 (t 1,73), CONFIRMA por poco;
  - timing: 1,17;
  - sin reglas de Carril 2: 0,57;
  - residuo contra Carril 2: 0,98;
  - congelado: decae en ≈ 9 años;
  - regenerado cada 12 meses: ≈ 0,6 desde cualquier origen;
  - diseños de al menos un año: 0,35, NO_CONCLUYENTE.

  Error K66 encontrado (apalancamiento sin financiación). Fuentes: `metasimu_v2_holdout_20261129/RESULTADO.md` y `RESULTADO_EXCESO.json`.
- **NO MEDIDO:**
  - Macro RP, MVC1 y FXF3 en exceso de caja;
  - SHY con una serie de retorno total independiente;
  - el forward de la cartera vigente del motor;
  - el control nulo del motor en el holdout.

## 2026-11-30 — TESOROS_FIN_DE_MES (pre-muestra 2002–2004)
- **MEDIDO:**
  - FXF3 congelada, 29 meses: Sharpe 0,02, NO_CONCLUYENTE;
  - últimos 2 días del mes contra el resto: TLT +21,8/+1,7, IEF +15,2/+1,5, SHY +4,6/+0,5 pb/día (t 2,0–3,1).

  Fuente: `tesoros_fin_de_mes_20261130/RESULTADO.md`.
- **NO MEDIDO:**
  - la regla sólo compradora en forward;
  - futuros ZN/ZF;
  - el HOLDOUT A5 de FXF3 (contaminado para este mecanismo; no se abre).

## 2026-11-30 — K66 medido en Macro RP y MVC1
- **MEDIDO (exceso de caja):**
  - Macro RP, HOLDOUT: 0,38 → 0,29;
  - Macro RP, DESC+REP: 0,37 → 0,28;
  - MVC1, DESC+REP: 0,43 → 0,24.

  Fuente: `k66_remedicion_20261130/RESULTADO.md`.
- **NO MEDIDO:** el HOLDOUT de MVC1 (sellado).

## 2026-11-30 — MOTOR_V3 (EF2, DESC+REP)
- **MEDIDO (exceso de caja):**
  - V2: 0,56;
  - V3-T (con topes): 0,66, con 8,2 activos y 26 % de riesgo en el principal;
  - V3-X: 0,51;
  - V3-M: total 0,20, timing 1,29.

  Fuente: `motor_v3_20261130/RESULTADO.md`.
- **NO MEDIDO:**
  - V3-T fuera de muestra (sólo forward);
  - la señal desmediada (MOTOR_V4).

## 2026-11-30 — Swaps de CFD en FTMO con Carril 2
- **MEDIDO (sensibilidad con recargo estimado):**
  - arrastre de Sharpe 0,15–0,31 (2019–2026);
  - FTMO R 300 con recargo 2,5 %: valor esperado −92.

  Fuente: `ftmo_swap_20261130/RESULTADO.md`.
- **NO MEDIDO:**
  - los swaps reales de cada firma;
  - las posiciones cortas cobrando en lugar de pagar.

## 2026-11-30 — CARRIL2_MULTICLASE (transferencia a tasas, materias primas y FX)
- **MEDIDO:**
  - canasta neta: −0,32, EN_CONTRA;
  - FX: −0,82;
  - materias primas: ≈ 0;
  - Tesoros: bruto 0,68, en exceso 0,43, neto con 3 pb 0,13.

  Fuente: `carril2_multiclase_20261130/RESULTADO.md`.
- **NO MEDIDO:**
  - Tesoros con costo real de futuros ZN/ZF;
  - el forward de Tesoros.

## 2026-11-30 — A20 como cobertura de Carril 2
- **MEDIDO:**
  - correlación mensual −0,38 (t −2,37), CUBRE;
  - con 20 % del riesgo en A20: Sharpe igual y caída máxima −38 %.

  Fuente: `a20_cobertura_20261130/RESULTADO.md`.
- **NO MEDIDO:**
  - la cobertura en forward;
  - con Carril 2 en CFD.

## 2026-11-30 — Paridad de FundedSync contra la imagen del vendedor
- **MEDIDO:**
  - arranque del backtest del vendedor ≈ 2021-09-01, y la imagen recortada en 2026-04-19;
  - coinciden T, R, A20, V, P y A1 (incrementos mensuales 0,34–0,74, sobre el nulo cruzado salvo A1);
  - no coinciden O, S, W, Q, E y Z;
  - la imagen no tiene escala común (R² 0,23).

  Fuente: `paridad_imagen_vendedor_20261130/RESULTADO.md`.
- **NO MEDIDO:**
  - C (tapada, 21 puntos);
  - operación por operación contra el producto original (falta su exportación del Strategy Analyzer);
  - qué parte de la diferencia es código y qué parte son datos.

## 2026-11-30 — FundedSync contra el producto en NT8, operación por operación
- **MEDIDO:**
  - E 0,98, R 0,96, C 0,96 y S 0,76 de misma entrada, con precio igual al tick (grilla 18317f22);
  - V, A20, A1 y W en los mismos días y sentido pero no a la misma hora;
  - Z, O y F del producto en hora local de la PC;
  - el ajuste hacia atrás de NQ DEC26: 11 escalones.

  Fuente: `paridad_imagen_vendedor_20261130/RESULTADO.md` §6.
- **NO MEDIDO:**
  - T, Q y N (no están en las grillas);
  - el producto en hora de Chicago;
  - P&L por módulo del producto (modo cartera, FIFO entre módulos).

## 2026-11-30 — C2VZ_INTRADIA
- **MEDIDO:**
  - la ventaja de C2_VZ es nocturna: noche +0,067 ATR (t 3,72), sesión regular −0,005;
  - la versión intradía de sesión regular: −0,036 R (IC −0,105/+0,033).

  Fuente: `c2vz_intradia_20261130/RESULTADO.md`.
  - la versión dentro de la sesión CME (18:00 → 09:30), en REP: neto +0,034 R (IC −0,065/+0,133), NO_CONCLUYENTE; bruto +0,084.
- **NO MEDIDO:**
  - el holdout A5 y el TERMINAL de las dos reglas;
  - variantes de stop.

## 2026-12-03 — Mini-Builder v2, grilla masiva en NQ (Antigravity)

- **MEDIDO:** 6.930 cruces H1 en NQ, meses DESC 2008–2025, contra 20 placebos circulares que conservan la tendencia, con BH: 0 con
  q ≤ 0,10. La v1 (sin tendencia en el placebo y con barras solapadas) daba 384 falsos positivos.
- **NO MEDIDO:** cada mecanismo como hipótesis única con potencia; la ruptura de ny_open en ES/YM; los meses REP (no se leyeron).

## 2026-12-03 — NYO_RUPTURA (ruptura comprada en la apertura de Nueva York, ES y YM DESC)

- **MEDIDO:** contraste señal − control +0,10 R (ES) y +0,13 R (YM), pasa BH; neto por operación ≈ 0 en ES y +0,055 R en YM.
- **NO MEDIDO:** réplica REP (potencia ≈ 0,1, no se abre); la ruptura como filtro de otra regla de apertura; canasta de los tres índices.

## 2026-12-04 — BUILDER_V2_VALIDACION (14 mecanismos del Builder SQX V2, EURUSD H1, 2012–2026 DESC)

- **MEDIDO:** 0/14 pasan BH (mejor p 0,15); 13/14 con Sharpe neto > 0 (mediana +0,16) y por encima del nulo de la misma firma. NO_CONCLUYENTE.
- **MEDIDO (exploratorio, post hoc):** nivel motor — reales +0,13 vs nulos −0,14 de Sharpe neto mediano; canasta real primera de 6 corridas (p ≥ 0,17).
- **NO MEDIDO:** meses REP (no se abrieron); el motor con ≥ 19 corridas nulas; otros símbolos y marcos.

- **2026-12-05 — MOTOR_MINI_BUILDER v2 (MEDIDO):** motor Mini-Builder contra 39 nulas por índice en REP: p_Fisher 0,029 (ES 0,025, NQ 0,10, YM 0,35); R/op neto +0,01 a +0,09. La v1 (0,034) descartada por operaciones que cruzaban huecos entre meses REP. NO MEDIDO: transferencia fuera de índices de EE.UU.

- **2026-12-05 — MOTOR_MINI_BUILDER_TRANSFERENCIA (MEDIDO):** GC, 6E, CL, ZB en REP: p_Fisher 0,198, no transfiere; neto ≈ 0 o negativo. NO MEDIDO: spread real de CL y ZB.

- **2026-12-05 — Auditoría de descartes y K68, roll de futuros sin ajustar (MEDIDO):**
  - Detector de cambio de contrato del M1 de NT8: 4 rolls/año en índices, bonos y divisas, 5–6 en metales, 12 en energía.
  - Deriva falsa de un comprado sin ajustar: GC +2,5, NQ +1,25, CL +5,6, NG +27 y ZN −1,4 %/año.
  - Carril 2 sin el salto: REP t 6,24 → 6,01 y 4,70 → 4,39.
  - NO MEDIDO: efecto en las selecciones pasadas del motor V2/V3 (se mide en el MetaSimu en futuros).
  - Detalle: `auditoria_descartes_20261205/AUDITORIA.md`.

- **2026-12-05 — MOTOR_MINI_BUILDER_MEJORAS (MEDIDO):** 4 variantes de selección, DESC-A → DESC-B, contra 19 nulas: ninguna pasa BH (p_Fisher 0,38–0,99). La congelada queda debajo de sus nulas en NQ, ES y YM (elige cortos de tendencia en ES/YM). NO MEDIDO: catálogo con bloques diarios nativos y salidas CPU.

- **2026-12-05 — METASIMU_FUTUROS (MEDIDO):** motor V3-T sobre 14 futuros CME ajustados por roll, DESC+REP 2010–2025: Sharpe 0,15 (t 0,51), NO_CONCLUYENTE (con ETF era 0,66). Las reglas H1 genéricas pierden por costo en las cinco clases. NO MEDIDO: el selector alimentado con mecanismos de prima propia en futuros.

## 2026-12-05 — MINI_BUILDER_BLOQUES_NATIVOS (gatillos diarios del catálogo v2 del Mini-Builder contra placebo, DESC de 5 índices)
- **MEDIDO:**
  - IBS de sesión < 0,20, con una sesión de tenencia y stop de 2 ATR, supera al placebo de sesiones al azar en la barra de cierre
    (p_Fisher 0,014, ES/NQ/YM +0,07 a +0,09 R/op). No lo supera en EMD; en RTY es débil.
  - La racha de 2 sesiones negativas no supera al placebo (p 0,90).
  - TOM, con la definición de v1, no supera al placebo (p 0,99).
- **NO MEDIDO:**
  - El cambio de mes en su ventana documentada (último día hábil → día 3). El bloque TOM medía el día −2.
  - IBS en REP, HOLDOUT A5 y forward.
  - El motor con el catálogo v2.
- Ver `docs/research/mini_builder_bloques_nativos_20261205/RESULTADO.md`.

## 2026-12-05 — PROCESO_GENERADOR_VIABLE (generador multiclase v3 medido como proceso, DESC, 13 futuros)
- **MEDIDO:**
  - El proceso «generar reglas de sesión genéricas → elegir K = 10 por t con lo pasado → operar el año siguiente» no supera a sus
    placebos de dirección.
    - v3 tal cual: Sharpe −0,70, p 0,62.
    - v3 ampliado a 272 reglas: −0,03, p 0,19.
  - Los placebos pierden la fricción.
- **NO MEDIDO:**
  - El mismo proceso con materia prima de prima conocida.
  - Un selector por información por mes.
  - REP del proceso.
- Ver `docs/research/proceso_generador_viable_20261205/RESULTADO.md`.

## 2026-12-05 — MINI_BUILDER_TOM_VENTANA (fin de mes corregido del Mini-Builder contra placebo, DESC de 5 índices)
- **MEDIDO:**
  - Entrar al cierre del penúltimo día hábil y mantener 4 sesiones da un exceso positivo en ES, NQ y YM (+0,2 a +0,36 unidades de
    2 ATR1h), pero sin potencia (p_Fisher 0,42).
  - Sólo quedan 69 operaciones por índice: A5 descarta las ventanas que cruzan un mes no DESC.
- **NO MEDIDO:** el mismo bloque en REP, HOLDOUT A5 o forward, que es donde se recupera el N.
- Ver `docs/research/mini_builder_tom_ventana_20261205/RESULTADO.md`.

## 2026-12-05 — MOTOR_V4_PRIMAS (motor V3-T con primas fechadas contra placebo, DESC+REP) y K69
- **MEDIDO:**
  - Dar al motor V3-T víspera de feriado, pre-FOMC, ciclo FOMC, Halloween y pendiente de la curva sube el Sharpe en exceso de 0,452 a 0,502,
    pero no supera a sus placebos (p 0,19). Veredicto: NO_CONCLUYENTE. El motor elige 2,7 reglas nuevas por origen.
  - K69: la base publicada (V3-T 0,663, V2 0,558) usaba la fricción de USDJPY ≈ 10.000× menor. Corregida: V3-T 0,452 (t 1,57), V2 0,334.
    Reproducción exacta del 0,663 con la fricción vieja.
- **NO MEDIDO:**
  - El HOLDOUT A5 del motor con la fricción corregida (decisión de Nico).
  - V4 en forward.
- Ver `docs/research/motor_v4_primas_20261205/RESULTADO.md`.

## 2026-12-05 — MOTOR_PROP fase 0 (E0, sin retornos): 114 entradas externas con stop de sesión, 7 instrumentos
- **MEDIDO:**
  - Con las salidas nativas por tiempo y stop de sesión pasan 4 de 788 combinaciones variante × instrumento (Dual Thrust en RTY). La
    fricción contra el riesgo pasa siempre (0,02–0,07 R); lo que falla es el recorrido hasta la salida (fricción/recorrido 0,12–0,28).
  - Manteniendo hasta las 16:40 pasan 534 de 788, pero el N efectivo es ≈ 1. La primera señal cae en la primera hora tras las 18:00 ET,
    así que es una sola apuesta (la sesión CME) y la variante sólo elige el lado.
- **NO MEDIDO:**
  - El lado y su acuerdo entre variantes.
  - Los retornos contra el comparador «comprar la sesión» (fase 1).
- Ver `docs/research/motor_prop_20261205/FASE0.md`.

## 2026-12-05 — MOTOR_MINI_BUILDER_INTRADIA (builder intradía con mecanismos con señal como bloques; REP de NQ/ES/YM/RTY)
- **MEDIDO:**
  - Builder con SOM, Franklin, RQ5, NYO e IBS como bloques, 5 contextos y 7 salidas de sesión (350 reglas), que elige 6 por t en DESC.
  - Contra 99 nulos por franja horaria por índice: p_Fisher 0,88, real por debajo de la mediana nula en 3/4 índices, R neto negativo en
    los 4. Veredicto: REFUTA.
  - Los nulos eligen las mismas familias que la real.
- **NO MEDIDO:**
  - Selección por estabilidad en lugar de por t.
  - El HOLDOUT A5 de la familia (no se abre).
  - SOM NQ y NYO YM como candidatas propias.
- Ver `docs/research/motor_mini_builder_intradia_20261205/RESULTADO.md`.

## 2026-12-05 — NQ_LARGOS_APERTURA: HOLDOUT A5 2020–2026-09 (K27 levantado por Nico)
- **MEDIDO:** lectura única de SOM_L + FRANKLIN_L en NQ. **NO_CONCLUYENTE**:
  - canasta +0,072 R/op (n 320, p 0,09);
  - SOM_L sin exceso sobre la exposición (+0,005): es deriva de la apertura;
  - FRANKLIN_L con exceso +0,109 (t 1,43).
- **NO MEDIDO:** Franklin en el forward y en el TERMINAL; FRANKLIN_L en ES/YM; antes de 2020 en el HOLDOUT (fuera de la ventana declarada).
- Ver `docs/research/nq_largos_apertura_a5_20261205/RESULTADO.md`.

## 2026-12-05 — Fuentes × gamma: chequeo previo (sin corrida)
- **MEDIDO (sólo para el plan de potencia):** IBS de sesión intradía de `motor_intradia` (entrada a las 09:30, salida CIERRE_RTH_s1), DESC
  y REP desde 2011-11, NQ/ES/YM/RTY: n 4.674, **−0,033 R/op**, sd 0,98. Las 8 combinaciones de instrumento y lado dan entre −0,07 y −0,003.
  La reversión que paga en Carril 2 es de cierre a cierre (cruza la noche) y no aparece dentro del día.
- **Bloqueos del diseño «A en gamma baja, B en gamma alta»:**
  - el filtro de gamma sobre T+Franklin+SOM es NO_REPETIR (`F-GEX-DIA-TENDENCIA`);
  - DIA_TENDENCIA_A5 y CARRIL2_A5 ya gastaron su HOLDOUT A5;
  - B intradía no tiene efecto que condicionar.
- **NO MEDIDO:** Carril 2 diario × gamma (no tiene muestra limpia; sólo forward); fuentes nuevas (MOC, vencimiento de opciones, rolls,
  macro), que sí tienen el HOLDOUT A5 intacto.

## 2026-12-05 — EOD_MOM_M1: momentum de la última media hora en M1 largo
- **MEDIDO:** 12 pruebas (R1, RP y AMBAS × NQ/ES/YM/RTY) en DESC de A5 2008–2025. Neto −0,018 a −0,062 R/op y 0 nominadas: REFUTADA neto,
  con potencia. El exceso sobre la exposición es ≈ +0,01 R (11/12 positivos); la fricción del viaje es ≈ 0,05 R.
- **NO MEDIDO:** REP y HOLDOUT A5 (sin nominadas, no se leen); la palanca de salida «mantener hasta las 16:00 a favor del día» sobre
  Franklin/T.
- Ver `docs/research/eod_momentum_m1_20261205/RESULTADO.md`.

## 2026-12-09 — MVC1_HOLDOUT_A6 y libro de evidencia (SOM+Franklin)
- **MEDIDO:** HOLDOUT A5 de MVC1 (`MACRO_CTA_VRP_20Y`, 63 meses), lectura informativa A6-2 en exceso de caja: Sharpe 0,55 (t 1,26,
  p 0,10), NO_CONCLUYENTE; se apoya en 2008, 2020 y 2022. Posterior 0,15 → 0,24. La lectura A5 de `NQ_LARGOS_APERTURA` (2026-12-05) faltaba
  en el libro: SOM_FRANKLIN 0,15 → 0,27.
- **NO MEDIDO:** placebos de dirección de MVC1 (pregunta 2) y su forward; MVC2–MVC4 en el holdout (no se leen: no eran candidatas).
- Ver `docs/research/mvc1_holdout_a6_20261209/RESULTADO.md`.

## 2026-12-09 — C2VZ_GLOBEX_HOLDOUT_A6 (y K68 en los lectores de C2VZ)
- **MEDIDO:** el empalme del continuo NT8 cae a las 22:00–23:00 ET, dentro del tramo 18:00 → 09:30; lectores corregidos, REP idéntico (ninguna
  noche de roll REP con señal). HOLDOUT A5 de C2VZ_GLOBEX (48 m, informativa): +0,018 R/op neto en 767 ops, bruto +0,068, Sharpe 0,19
  (t 0,38), NO_CONCLUYENTE. Candidata C2VZ_GLOBEX, posterior 0,18.
- **NO MEDIDO:** la noche de P2 en DESC con el roll ajustado (descriptiva, no se re-mide); stops más anchos (regla nueva); placebos.
- Ver `docs/research/c2vz_globex_holdout_a6_20261209/RESULTADO.md`.

## 2026-12-09 — PRE_FOMC_HOLDOUT_A6
- **MEDIDO:** HOLDOUT A5 de la deriva pre-FOMC (57 m, 38 comunicados), informativa con roll ajustado: Sharpe 0,79 (t 1,73, p 0,042);
  DESC+REP con el ajuste 0,397 (sin ajuste reproduce 0,387). Sólo un comunicado (2012-09-13) tenía un empalme NT8 dentro de la tenencia.
  Posterior 0,13 → 0,30.
- **NO MEDIDO:** FAM_EVENTOS_FOMC_DRIFT (ES+ZB+GLD) en su HOLDOUT; transferencia a EMD/RTY/GC en el HOLDOUT; micros.
- Ver `docs/research/pre_fomc_holdout_a6_20261209/RESULTADO.md`.

## 2026-12-09 — MOTOR_MINI_BUILDER_K68
- **MEDIDO:** REP del Mini-Builder (NQ/ES/YM, 1 h, Top-30 de 6.930 combinaciones) con el roll ajustado: Fisher 0,249 (v2 sin ajuste
  0,029). ES −0,061, NQ +0,069 (p 0,05), YM −0,027 R/op. REFUTADA: la v2 era artefacto del roll.
- **NO MEDIDO:** HOLDOUT A5 del Mini-Builder (no se abre, por la regla pre-registrada).
- **MEDIDO (2026-12-09):** auditoría del descarte: el roll dentro de las operaciones no explicaba la caída (firmas v2 en REP ajustado ES +0,098).
  HOLDOUT A5 del conjunto v2 congelado (A6-2, 51 meses, 387 operaciones por mes): −0,107 R/mes, t −0,71, NO_CONFIRMA; P2 sin ventaja
  (`mini_builder_v2_holdout_20261209/RESULTADO.md`). Mini-Builder cerrado en motor y en conjunto congelado.
- Ver `docs/research/motor_mini_builder_k68_20261209/RESULTADO.md`.
- **MEDIDO (2026-12-09):** MOTOR_ESTADOS (estado de dos días IBS × expansión, ES/NQ/YM/RTY D1): ningún estado nominado en DESC (z máx 1,67).
- **NO MEDIDO:** REP de MOTOR_ESTADOS (no se lee sin nominados); estados con salida por señal de varios días.
- **MEDIDO (2026-12-09):** MOTOR_ESTADOS_SALIDA (estados de dos días con salida por señal de Carril 2): sin nominados en DESC (mejor baX +0,147 R, z 2,32).
- **NO MEDIDO:** REP de MOTOR_ESTADOS_SALIDA; estados extremos de IBS y expansión como hipótesis propia.
- **MEDIDO (2026-12-09):** MOTOR_ESTADOS_EXTREMO: dentro de IBS<0,2 la expansión resta en REP (D1 −0,325, z −2,15); la reversión del IBS es mayor en días normales (+0,32 R).
- **MEDIDO (2026-12-09):** CARRIL2_ETF: Carril 2 en 21 ETF (sectores y países) NO_CONFIRMA; le gana al control antes de 2009 y no después (`carril2_etf_20261209/RESULTADO.md`).

## 2026-12-12 — LIDERAZGO_ES_EMD (amplitud de índices)
- **MEDIDO (2026-12-12):** EMD no adelanta a ES en 1 ni 5 minutos (t −0,08 y 0,23; DESC 2018–2026); ES adelanta a EMD en 1 minuto (corr 0,09, sincrónica). `filtros_masivos_20261212/RESULTADO_LIDERAZGO.md`.
- **NO MEDIDO:** liderazgo alrededor de datos macro de las 08:30/10:00; rezago EMD como regla operable en EMD (sin costo medido, K33); filtros de amplitud diarios y divergencia 10:30 (lote 3, pendiente).

## 2026-12-12 — FILTROS_MASIVOS lotes 1 y 3
- **MEDIDO (2026-12-12):** lote 1 (30 series ATH × 70 filtros, 1.364 lados): 0 BH, p<0,05 4,5 % = nulo. Lote 3 (amplitud ES/EMD/RTY, 111 lados): 0 BH; pista coherente de rotación (lado «EMD no le ganó a ES» mejor en 15/16 series, lados dependientes). `filtros_masivos_20261212/RESULTADO_LOTES.md`.
- **NO MEDIDO:** lote 2 (en curso); REP de la rotación como filtro único de canasta; filtros de efecto < 0,2 R (sin potencia).
- **MEDIDO (2026-12-12):** FILTROS_MASIVOS lote 2 (A20, T, R, ZB, RQ5; 329 lados): 1 nominado (T-NQ sin noche estrecha). Réplica REP: SIN_POTENCIA en el orden (+0,03 R, p 0,32) y refutada como regla (media −0,03 R; T-NQ pierde en REP). `RESULTADO_REP_T_NOCHE.md`.
- **NO MEDIDO:** lote 2 sin nominados en A20/R/ZB/RQ5 por BH; RQ5 con 14/41 lados p<0,05 (dependientes) queda sin lectura propia.
- **MEDIDO (2026-12-12):** FILTROS_MASIVOS_COMBINADOS (votación de todos los filtros aprendida fuera de muestra por año, 34 series): 0 BH; pistas en T-NQ (Sharpe 0,19→0,69, p 0,012), RQ5, ZB-NQ y TT-NQ (p 0,04–0,05). `RESULTADO_COMBINADOS.md`.
- **NO MEDIDO:** REP de la combinación en RQ5, ZB-NQ y TT-NQ; combinación con regularización (menos filtros) en vez de votación.
- **MEDIDO (2026-12-12):** FILTROS_MASIVOS_COMBINADOS_REP: RQ5 con votación de filtros congelada CONFIRMA en REP (Sharpe 0,09→0,59, p 0,063, BH de 3); ZB-NQ CONFIRMA sin peso (19 ops tomadas); TT-NQ REFUTA. `RESULTADO_COMBINADOS_REP.md`.
- **NO MEDIDO:** RQ5 filtrada en forward y en HOLDOUT A5; versión con menos filtros.

## 2026-12-13 a 2026-12-15 — IBS, temporada, cripto y ejecución
- **MEDIDO (12-13):** HOLDOUT A5 de IBS: YM +0,219 R (q 0,015, n 92), RTY +0,237 R (q 0,033, n 38), EMD +0,101 R (p 0,17, NO_CONFIRMA). DONCH-GC −0,046 R (REFUTADA). `holdout_a6_ibs_donch_20261212/`.
- **MEDIDO:** IBS antes de 2006 negativo en el conjunto global. HOLDOUT de TEMPORADA_INTL4 M1: Sharpe 1,75, p 0,003 (una prueba efectiva: mismas semanas). En TEMPORADA_US4 el momento aporta sólo +0,016 R: casi todo es exposición.
- **MEDIDO:** DIVERSIFICACION_ORT HOLDOUT 0/5; PRE_FOMC_NO_EQUITY_6 HOLDOUT +0,005 R (refutada); AGT tier 1 0/4; AGT NO_EQUITY_LAT_SWING_5D REP +0,20 R, p 0,11 (sin confirmar); FLUJOS_PRIMAS 0/3; canastas T2 0/29.
- **MEDIDO (12-14):** cripto neutral 4h/1d, baja rotación y ortogonal: 0/8 en DESC. XS_TAKER_FLOW_7D_DB: DESC q 0,135, REP p 0,09–0,13, HOLDOUT Sharpe 1,01 (p 0,093) a 0 pb y 0,88 (p 0,127) a 10 pb. **PISTA con peso 0** desde el 12-15.
- **MEDIDO (12-14):** IBS U20 en 11 ETF: Sharpe DESC 0,98, REP 0,90, HOLDOUT 1,44 (2.018 ops). Peor mes −56,6 R. Cobertura de cola con bonos/oro o VIX: 0/2.
- **MEDIDO (12-15):** IBS_EJECUCION_REAL: el IBS en ETF le gana al control de exposición desde 2009 aun entrando a la apertura (+0,052 R, p 0,031; DESC solo p 0,15); en futuros, señal a las 15:50 conserva el 105 %. `ibs_ejecucion_real_20261215/RESULTADO.md`.
- **NO MEDIDO:** IBS en ETF con señal intradía propia (faltan datos M1 de ETF); CRIPTO_COMBO con universo, costos y límites de una prop cripto; IBS + TEMPORADA + PRE_FOMC en FTMO Swing con swap por noche; Primas con swap de CFD.
- **MEDIDO (12-15):** HUECOS_INTRADIA_PROP: IBS partido por sesión CME conserva todo (+0,152 R, Sharpe 1,04, exceso p <0,001; correlación ≤ 0,11 con T/R/Z), pero resta en LucidFlex 25K y 50K. Fixing de fin de mes en 6E/6B (p 0,23) y gap del domingo en 6E/6B/GC (p 0,18): sin potencia en DESC. `huecos_intradia_prop_20261215/RESULTADO.md`.
- **NO MEDIDO:** IBS por sesión en FTMO Swing con spread de CFD a las 18:05; REP del fixing y del gap del domingo.

## Cierres de campaña (`python -m edgelab cerrar`)
- **MEDIDO (2026-12-16):** CRIPTO_PROP_HYRO_20261215: CRIPTO_COMBO con monedas y costos de Bybit: Sharpe 1,2, p 0,012; NO_APTA en HyroTrader (P de cobrar en 12 meses 0,193, hacía falta 0,5). `cripto_prop_hyro_20261215/RESULTADO.md`. <!-- cierre:CRIPTO_PROP_HYRO_20261215 -->
- **NO MEDIDO:** CRIPTO_COMBO con precios, volumen y funding propios de Bybit, y con órdenes límite. <!-- cierre:CRIPTO_PROP_HYRO_20261215 -->
- **NO MEDIDO:** CRIPTO_COMBO combinada con otra canasta en la misma cuenta cripto. <!-- cierre:CRIPTO_PROP_HYRO_20261215 -->
- **MEDIDO (2026-12-16):** CIERRE_TABLAS_20261202: lectura de cinco tablas DESC ya corridas (371 pruebas contadas): ORB 30 min 1:1 y ruptura europea refutadas; EMA/POC, impulso con esfuerzo y ORB v3 sin nada sobre el azar. `docs/research/cierre_tablas_20261202/RESULTADO.md`. <!-- cierre:CIERRE_TABLAS_20261202 -->
- **NO MEDIDO:** EMA/POC con ventajas menores a 0,055 R por operación: la muestra no alcanza. <!-- cierre:CIERRE_TABLAS_20261202 -->
- **MEDIDO (2026-12-16):** FTMO_SWING_SIN_SWAP_20261216: IBS por sesión con spread de CFD: Sharpe 1,28; combo con PRE_FOMC y TEMPORADA 1,14. NO_APTA en FTMO Swing (P de cobrar en 12 meses 0,009). `ftmo_swing_sin_swap_20261216/RESULTADO.md`. <!-- cierre:FTMO_SWING_SIN_SWAP_20261216 -->
- **NO MEDIDO:** IBS por sesión con el spread propio de FTMO. <!-- cierre:FTMO_SWING_SIN_SWAP_20261216 -->
- **NO MEDIDO:** IBS en ETF con señal 15:50 y ejecución al cierre (faltan datos intradía de XLK, XLF, EFA, EEM y el resto). <!-- cierre:FTMO_SWING_SIN_SWAP_20261216 -->
- **MEDIDO (2026-12-16):** CRIPTO_TAKER_AUDITORIA_20261216: XS_TAKER_FLOW_7D_DB sin acciones tokenizadas, con funding y deriva: Sharpe 1,03, p 0,020; SATELITE_POSIBLE. CRIPTO_COMBO sin SNDK ni SKHYNIX: Sharpe 1,49 contra 1,4. `cripto_taker_auditoria_20261216/RESULTADO.md`. <!-- cierre:CRIPTO_TAKER_AUDITORIA_20261216 -->
- **NO MEDIDO:** XS_TAKER_FLOW_7D_DB con listado, precios y funding de Lighter. <!-- cierre:CRIPTO_TAKER_AUDITORIA_20261216 -->
- **NO MEDIDO:** Aviso automático de activos tokenizados nuevos en el universo cripto. <!-- cierre:CRIPTO_TAKER_AUDITORIA_20261216 -->
- **MEDIDO (2026-12-17):** GOTOBI_USDJPY_20261217: Gotobi USDJPY con bid/ask real: DESC 0,0924 R (p 0,008) y REP 0,1893 R (p 0,075); desde 2022 0,003 R. La versión intradía y las fechas nuevas no pasan. `gotobi_usdjpy_20261217/RESULTADO.md`. <!-- cierre:GOTOBI_USDJPY_20261217 -->
- **NO MEDIDO:** Gotobi 2003–2015 en REP (sólo bid, en Kaggle): poco útil mientras esté apagada desde 2022. <!-- cierre:GOTOBI_USDJPY_20261217 -->
- **NO MEDIDO:** Gotobi en cruces del yen (EURJPY, GBPJPY, AUDJPY). <!-- cierre:GOTOBI_USDJPY_20261217 -->
- **MEDIDO (2026-12-17):** NG_EIA_CONTINUACION_20261217: continuación del gas tras el informe EIA con spread medido: −0,0252 R y, con movimiento grande, 0,0344 R; no pasa DESC. `ng_eia_continuacion_20261217/RESULTADO.md`. <!-- cierre:NG_EIA_CONTINUACION_20261217 -->
- **NO MEDIDO:** Gas natural con la sorpresa del informe contra el consenso (falta la serie). <!-- cierre:NG_EIA_CONTINUACION_20261217 -->
- **MEDIDO (2026-12-17):** VALOR_RELATIVO_INTRADIA_20261217: plata/oro y euro/libra contra el desvío de la mañana, salida 15:55 NY: netos −0,253, −0,3984, −0,294 y −0,1794 R; no pasa DESC. `valor_relativo_intradia_20261217/RESULTADO.md`. <!-- cierre:VALOR_RELATIVO_INTRADIA_20261217 -->
- **NO MEDIDO:** Valor relativo a varios días entre materias primas ligadas (petróleo, gas, metales): no sirve para cuentas que exigen cerrar en el día. <!-- cierre:VALOR_RELATIVO_INTRADIA_20261217 -->
- **MEDIDO (2026-12-17):** CRIPTO_S3_REP_20261217: S3 en réplica ampliada (REP 2021–2026 + 2020): neto −17,06 pb por evento, t −0,62; no replica. `cripto_s3_rep_20261217/RESULTADO.md`. <!-- cierre:CRIPTO_S3_REP_20261217 -->
- **NO MEDIDO:** Aporte de S3 al CRIPTO_COMBO (P2): no se midió por secuencia fija. <!-- cierre:CRIPTO_S3_REP_20261217 -->
- **MEDIDO (2026-12-17):** DERIVA_APERTURA_EUROPEA_20261217: Deriva de la apertura europea tras una venta, ES/NQ/YM/RTY con costo de micros: neto −0,0961 R (t −2,41) en DESC; bruto 2022–2026 −0,0217 R. No pasa DESC. `deriva_apertura_europea_20261217/RESULTADO.md`. <!-- cierre:DERIVA_APERTURA_EUROPEA_20261217 -->
- **NO MEDIDO:** Spread nocturno real de ES, NQ e YM a las 01:30–03:30 NY. <!-- cierre:DERIVA_APERTURA_EUROPEA_20261217 -->
- **MEDIDO (2026-12-17):** POST_FOMC_DERIVA_20261217: Seguir 10 sesiones la reacción al FOMC: bonos −0,1222 R, euro −0,111 R en DESC; no pasa. `post_fomc_deriva_20261217/RESULTADO.md`. <!-- cierre:POST_FOMC_DERIVA_20261217 -->
- **NO MEDIDO:** La versión con sorpresa de tasas medida en futuros de fed funds (dato no disponible localmente). <!-- cierre:POST_FOMC_DERIVA_20261217 -->
- **MEDIDO (2026-12-17):** IMPULSO_0830_BONOS_20261217: Continuación del impulso de las 08:30 en ZN/ZB hasta las 15:00: bruto −0,0007 R, neto −0,1732 R (t −4,47) en DESC. No pasa DESC. `impulso_0830_bonos_20261217/RESULTADO.md`. <!-- cierre:IMPULSO_0830_BONOS_20261217 -->
- **NO MEDIDO:** Sorpresa del dato contra el consenso (sólo se usó la reacción del precio). <!-- cierre:IMPULSO_0830_BONOS_20261217 -->
- **MEDIDO (2026-12-17):** GEX_REGIMEN_INTRADIA_20261217: Régimen de GEX como dirección intradía en cuatro índices con micros: ambas reglas con neto negativo en DESC (−0,1608 y −0,1181 R). No pasa DESC. `gex_regimen_intradia_20261217/RESULTADO.md`. <!-- cierre:GEX_REGIMEN_INTRADIA_20261217 -->
- **NO MEDIDO:** GEX como filtro de tamaño o de stop (magnitud del día) en una regla ya viva. <!-- cierre:GEX_REGIMEN_INTRADIA_20261217 -->
- **MEDIDO (2026-12-17):** LONDRES_REVIERTE_ASIA_FX_20261217: Reversión de la extensión asiática en la apertura de Londres, 6E/6B: neto −0,0349 R (t −1,23) en DESC; bruto 2022–2026 −0,0746 R. No pasa DESC. `londres_revierte_asia_fx_20261217/RESULTADO.md`. <!-- cierre:LONDRES_REVIERTE_ASIA_FX_20261217 -->
- **NO MEDIDO:** Asia con noticias frente a Asia sin noticias. <!-- cierre:LONDRES_REVIERTE_ASIA_FX_20261217 -->
- **MEDIDO (2026-12-17):** SENAL_NOCTURNA_CRUZADA_20261217: Cinco señales nocturnas cruzadas: yen (0,0873 R) y Nikkei−ES (0,0612 R) positivas con placebo fuerte pero sin BH; bonos, cobre y crudo negativas. `senal_nocturna_cruzada_20261217/RESULTADO.md`. <!-- cierre:SENAL_NOCTURNA_CRUZADA_20261217 -->
- **NO MEDIDO:** 6J y NKD antes de 2015. <!-- cierre:SENAL_NOCTURNA_CRUZADA_20261217 -->
- **NO MEDIDO:** REP de las dos de Japón (no se abre sin nominación). <!-- cierre:SENAL_NOCTURNA_CRUZADA_20261217 -->
- **MEDIDO (2026-12-17):** COMMODITIES_INTRADIA_20261217: Relevo Londres–NY en CL/HG/SI: neto −0,0584 R (t −1,35). No pasa DESC. `commodities_intradia_20261217/RESULTADO.md`. <!-- cierre:COMMODITIES_INTRADIA_20261217 -->
- **NO MEDIDO:** ID27, ID60 e ID61: fuera por frecuencia medida, sin resultado. <!-- cierre:COMMODITIES_INTRADIA_20261217 -->
- **MEDIDO (2026-12-17):** INDICES_TARDE_OPEX_20261217: Ruptura de la tarde tras mediodía comprimido: neto −0,0651 R (t −2,69). No pasa DESC. `indices_tarde_opex_20261217/RESULTADO.md`. <!-- cierre:INDICES_TARDE_OPEX_20261217 -->
- **NO MEDIDO:** ID62: fuera por frecuencia, sin resultado. <!-- cierre:INDICES_TARDE_OPEX_20261217 -->
- **MEDIDO (2026-12-17):** IBS_DIA_SIGUIENTE_RTH_20261217: IBS de índices partido: la sesión regular siguiente lleva la ventaja (neto 0,1246 R en DESC, 0,1308 en REP); la noche ≈ 0. `ibs_dia_siguiente_rth_20261217/RESULTADO.md`. <!-- cierre:IBS_DIA_SIGUIENTE_RTH_20261217 -->
- **NO MEDIDO:** Correlación con la canasta prop actual y su efecto en la probabilidad de pasar la evaluación. <!-- cierre:IBS_DIA_SIGUIENTE_RTH_20261217 -->
- **NO MEDIDO:** Días 2 en adelante de la regla de Carril 2 partidos en noche y día. <!-- cierre:IBS_DIA_SIGUIENTE_RTH_20261217 -->
- **MEDIDO (2026-12-17):** JAPON_NOCTURNO_CONFIRMA_20261217: Confirmación de yen y Nikkei−ES en 2007–2014: no confirma (yen bruto 0,0378, placebo p 0,1172). `japon_nocturno_confirma_20261217/RESULTADO.md`. <!-- cierre:JAPON_NOCTURNO_CONFIRMA_20261217 -->
- **NO MEDIDO:** Nikkei−ES con potencia antes de 2012 (faltan velas de NKD). <!-- cierre:JAPON_NOCTURNO_CONFIRMA_20261217 -->
- **MEDIDO (2026-12-17):** IBS_LENTE_DIRECCIONAL_20261217: 21 entradas técnicas sobre el IBS: ninguna mejora a la base en REP; las de tendencia la empeoran en DESC. `ibs_lente_direccional_20261217/RESULTADO.md`. <!-- cierre:IBS_LENTE_DIRECCIONAL_20261217 -->
- **NO MEDIDO:** Lente sobre señales de impulso. <!-- cierre:IBS_LENTE_DIRECCIONAL_20261217 -->
- **NO MEDIDO:** Retroceso con penetración estricta de 1 tick y costo de orden límite. <!-- cierre:IBS_LENTE_DIRECCIONAL_20261217 -->
- **MEDIDO (2026-12-17):** IBS_MULTIPLICADOR_PROP_20261217: IBS bajo como multiplicador de 8 estrategias prop: DESC ≈ 0, REP positivo sin significancia: no confirma. `ibs_multiplicador_prop_20261217/RESULTADO.md`. <!-- cierre:IBS_MULTIPLICADOR_PROP_20261217 -->
- **NO MEDIDO:** Franklin con IBS bajo con más muestra (forward). <!-- cierre:IBS_MULTIPLICADOR_PROP_20261217 -->
- **MEDIDO (2026-12-17):** IBS_CUENTA_LUCID_20261217: Pata IBS en LucidFlex 150K: suma dinero esperado, no cambia la chance de cobrar. `ibs_cuenta_lucid_20261217/RESULTADO.md`. <!-- cierre:IBS_CUENTA_LUCID_20261217 -->
- **NO MEDIDO:** Pata IBS en YM y RTY dentro de la cuenta. <!-- cierre:IBS_CUENTA_LUCID_20261217 -->
- **NO MEDIDO:** Cuentas de 50K con la pata IBS. <!-- cierre:IBS_CUENTA_LUCID_20261217 -->
- **MEDIDO (2026-12-19):** IBS_RTH_INTL_MOTOR_20261219: IBS en la sesión local siguiente de 6 índices internacionales con la política doble del motor: NO_NOMINA (mejor t 1,72 < corte 2,07). `ibs_rth_intl_motor_20261219/RESULTADO.md`. <!-- cierre:IBS_RTH_INTL_MOTOR_20261219 -->
- **NO MEDIDO:** IBS de cierre a cierre (con noche) del DAX en REP: sigue como PISTA_VIVA separada (F-IBS-DAX-DESC). <!-- cierre:IBS_RTH_INTL_MOTOR_20261219 -->
- **NO MEDIDO:** Australia con un mecanismo propio declarado antes. <!-- cierre:IBS_RTH_INTL_MOTOR_20261219 -->
- **MEDIDO (2026-12-19):** IBS_RETROCESO_EJECUCION_20261219: Fill realista de RETROCESO_025U: neto 0,2193 R en DESC y 0,215 R en REP; casi no pierde operaciones. `ibs_retroceso_ejecucion_20261219/RESULTADO.md`. <!-- cierre:IBS_RETROCESO_EJECUCION_20261219 -->
- **NO MEDIDO:** Fill con ticks reales (cola dentro del tick). <!-- cierre:IBS_RETROCESO_EJECUCION_20261219 -->
- **NO MEDIDO:** Efecto en la probabilidad de pasar una evaluación prop con límite diario. <!-- cierre:IBS_RETROCESO_EJECUCION_20261219 -->
- **MEDIDO (2026-12-19):** IBS_RETROCESO_CUENTA_LUCID_20261219: Pata IBS retroceso con fill realista en LucidFlex 150K: sube la probabilidad de cobrar en 5 de 5 planes con la media del libro. `ibs_retroceso_cuenta_lucid_20261219/RESULTADO.md`. <!-- cierre:IBS_RETROCESO_CUENTA_LUCID_20261219 -->
- **NO MEDIDO:** Cuentas de 50K. <!-- cierre:IBS_RETROCESO_CUENTA_LUCID_20261219 -->
- **NO MEDIDO:** Forward real de la pata RET. <!-- cierre:IBS_RETROCESO_CUENTA_LUCID_20261219 -->
- **NO MEDIDO:** Peso del plan INV_VOL ajustado a la pata. <!-- cierre:IBS_RETROCESO_CUENTA_LUCID_20261219 -->
- **MEDIDO (2026-12-19):** IBS_RETROCESO_TRASLADO_20261219: Traslado del retroceso IBS a EMD: no paga el costo (NO_PASA_DESC); NKD sin datos. `ibs_retroceso_traslado_20261219/RESULTADO.md`. <!-- cierre:IBS_RETROCESO_TRASLADO_20261219 -->
- **NO MEDIDO:** NKD con otra fuente de datos. <!-- cierre:IBS_RETROCESO_TRASLADO_20261219 -->
- **NO MEDIDO:** Micros MME y MNK (sin costo canónico). <!-- cierre:IBS_RETROCESO_TRASLADO_20261219 -->
- **MEDIDO (2026-12-19):** IBS_RETROCESO_CUENTAS_20261219: Tamaño de cuenta LucidFlex con la pata IBS retroceso: 25K y 50K rinden más por dólar que 150K. `ibs_retroceso_cuentas_20261219/RESULTADO.md`. <!-- cierre:IBS_RETROCESO_CUENTAS_20261219 -->
- **NO MEDIDO:** Fidelidad del simulador a las reglas vigentes de Lucid. <!-- cierre:IBS_RETROCESO_CUENTAS_20261219 -->
- **NO MEDIDO:** Varias cuentas en paralelo (correlación entre ellas). <!-- cierre:IBS_RETROCESO_CUENTAS_20261219 -->
- **MEDIDO (2026-12-19):** REDESCUBRIR_DESC_20261219: Si el generador V8 redescubre señales conocidas desde velas M1: no. `redescubrir_desc_20261219/RESULTADO.md`. <!-- cierre:REDESCUBRIR_DESC_20261219 -->
- **NO MEDIDO:** Versión ciega con un autor que no conozca las señales. <!-- cierre:REDESCUBRIR_DESC_20261219 -->
- **NO MEDIDO:** Más historia común (RTY desde 2017 limita el soporte). <!-- cierre:REDESCUBRIR_DESC_20261219 -->
- **MEDIDO (2026-12-19):** REZAGO_NOCTURNO_CHICOS_20261219: Rezago nocturno de EMD y RTY frente a ES: existe en EMD pero no paga el costo; RTY casi no se rezaga. `rezago_nocturno_chicos_20261219/RESULTADO.md`. <!-- cierre:REZAGO_NOCTURNO_CHICOS_20261219 -->
- **NO MEDIDO:** Entrada pasiva (límite) en el chico. <!-- cierre:REZAGO_NOCTURNO_CHICOS_20261219 -->
- **NO MEDIDO:** Rezago entre Europa y EE. UU. en la madrugada. <!-- cierre:REZAGO_NOCTURNO_CHICOS_20261219 -->
- **MEDIDO (2026-12-19):** IBS_INTL_AUTOCORR_20261219: IBS internacional con interruptor de autocorrelación negativa: no paga. `ibs_intl_autocorr_20261219/RESULTADO.md`. <!-- cierre:IBS_INTL_AUTOCORR_20261219 -->
- **NO MEDIDO:** Entrada de retroceso en los CFD internacionales. <!-- cierre:IBS_INTL_AUTOCORR_20261219 -->
- **NO MEDIDO:** Interruptor sobre IBS de EE. UU. (ya confirmado sin él). <!-- cierre:IBS_INTL_AUTOCORR_20261219 -->
- **MEDIDO (2026-12-20):** CRIPTO_ID17_VOL_RATIO_20261220: aceleración de volumen cripto con signo del retorno (sección cruzada semanal): fuerte en DESC, negativa en REP; NO_REPETIR. `cripto_id17_vol_ratio_20261220/RESULTADO.md`. <!-- cierre:CRIPTO_ID17_VOL_RATIO_20261220 -->
- **NO MEDIDO:** Nada pendiente en esta familia. <!-- cierre:CRIPTO_ID17_VOL_RATIO_20261220 -->
- **MEDIDO (2026-12-20):** MACRO_INTRADIA_LIMPIA7P_20261220: cartera intradía de 7 patas FOMC/VIX/IBS con stop fijo de 150 USD: no confirma en REP (p 0,248); dos de sus fechas FOMC no eran anuncios programados (K73). `macro_intradia_limpia7p_20261220/RESULTADO.md`. <!-- cierre:MACRO_INTRADIA_LIMPIA7P_20261220 -->
- **NO MEDIDO:** Las cuatro patas NQ/YM/ES en datos nuevos. <!-- cierre:MACRO_INTRADIA_LIMPIA7P_20261220 -->
- **MEDIDO (2026-12-20):** S2I_CAIDA_PREVIA_REP_20261220: IBS 18:05–15:55 y pre-FOMC intradía con stop 1,5 ATR: pista, no confirma (Simes 0,098); pre-FOMC en DESC baja a p 0,104 con el calendario corregido (K73). `s2i_caida_previa_rep_20261220/RESULTADO.md`. <!-- cierre:S2I_CAIDA_PREVIA_REP_20261220 -->
- **NO MEDIDO:** Canasta IBS + pre-FOMC en datos nuevos. <!-- cierre:S2I_CAIDA_PREVIA_REP_20261220 -->
- **MEDIDO (2026-12-21):** PINNING_QQQ_NQ_20261219: atracción de NQ por el strike de mayor interés abierto que vence ese día: no paga el costo ni supera al placebo. `pinning_qqq_nq_20261219/RESULTADO.md`. <!-- cierre:PINNING_QQQ_NQ_20261219 -->
- **NO MEDIDO:** Pinning con volumen de opciones del día en vez de interés abierto de la víspera. <!-- cierre:PINNING_QQQ_NQ_20261219 -->
- **MEDIDO (2026-12-21):** FRANKLIN_QQQ_20261219: Franklin separado por la estructura de plazo de la volatilidad de QQQ: diferencia no distinguible de cero. `franklin_qqq_20261219/RESULTADO.md`. <!-- cierre:FRANKLIN_QQQ_20261219 -->
- **NO MEDIDO:** El mismo contraste en datos posteriores al forward de Franklin. <!-- cierre:FRANKLIN_QQQ_20261219 -->
- **MEDIDO (2026-12-21):** CAIDA_FUERTE_REP_20261221: Compra de la sesión CME tras caída fuerte del ES: no replica en REP. `caida_fuerte_rep_20261221/RESULTADO.md`. <!-- cierre:CAIDA_FUERTE_REP_20261221 -->
- **NO MEDIDO:** Venta o cobertura en caídas largas. <!-- cierre:CAIDA_FUERTE_REP_20261221 -->
- **NO MEDIDO:** HOLDOUT (sellado, no se abre para una regla que no replicó). <!-- cierre:CAIDA_FUERTE_REP_20261221 -->
- **MEDIDO (2026-12-21):** IBS_GIRO_REP_20261222: IBS por sesión con entrada en giro: en REP queda en cero y no baja el riesgo. `ibs_giro_rep_20261222/RESULTADO.md`. <!-- cierre:IBS_GIRO_REP_20261222 -->
- **NO MEDIDO:** Los otros disparadores de Antigravity (VWAP, falla de rango, mezcla de tres). <!-- cierre:IBS_GIRO_REP_20261222 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:IBS_GIRO_REP_20261222 -->
- **MEDIDO (2026-12-22):** CANASTA_4P_REP_20261222: Canasta intradía de cuatro patas nuevas: en REP queda en cero después de costos. `canasta_4p_rep_20261222/RESULTADO.md`. <!-- cierre:CANASTA_4P_REP_20261222 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:CANASTA_4P_REP_20261222 -->
- **NO MEDIDO:** FC84 en cripto, que no formaba parte de esta canasta. <!-- cierre:CANASTA_4P_REP_20261222 -->
- **MEDIDO (2026-12-22):** BANDA_NQ_REP_20261222: Banda de ruido NQ con arrastre y freno diario: en REP queda en cero. `banda_nq_rep_20261222/RESULTADO.md`. <!-- cierre:BANDA_NQ_REP_20261222 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:BANDA_NQ_REP_20261222 -->
- **NO MEDIDO:** Operación en vivo o en papel. <!-- cierre:BANDA_NQ_REP_20261222 -->
- **MEDIDO (2026-12-23):** ORB_CONTEXTO_NQ_REP_20261223: ORB de NQ con contexto: en REP conserva cerca de la mitad del efecto y no llega al corte fijado. `orb_contexto_nq_rep_20261223/RESULTADO.md`. <!-- cierre:ORB_CONTEXTO_NQ_REP_20261223 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:ORB_CONTEXTO_NQ_REP_20261223 -->
- **NO MEDIDO:** Operación en vivo o en papel. <!-- cierre:ORB_CONTEXTO_NQ_REP_20261223 -->
- **NO MEDIDO:** ES e YM con esta regla en REP. <!-- cierre:ORB_CONTEXTO_NQ_REP_20261223 -->
- **MEDIDO (2026-12-26):** RUPTURA_PREVIA_NQ_HOLDOUT_20261226: Ruptura previa del Nasdaq en HOLDOUT: a favor en el total, floja desde 2025. `ruptura_previa_nq_holdout_20261226/RESULTADO.md`. <!-- cierre:RUPTURA_PREVIA_NQ_HOLDOUT_20261226 -->
- **NO MEDIDO:** REP (sin leer para esta regla). <!-- cierre:RUPTURA_PREVIA_NQ_HOLDOUT_20261226 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:RUPTURA_PREVIA_NQ_HOLDOUT_20261226 -->
- **NO MEDIDO:** Deslizamiento real en la apertura. <!-- cierre:RUPTURA_PREVIA_NQ_HOLDOUT_20261226 -->
- **MEDIDO (2026-12-26):** RUPTURA_PREVIA_NQ_REP_20261226: Ruptura previa del Nasdaq en REP: positiva sin concluir; la regla entera quedó leída hasta septiembre de 2026. `ruptura_previa_nq_rep_20261226/RESULTADO.md`. <!-- cierre:RUPTURA_PREVIA_NQ_REP_20261226 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:RUPTURA_PREVIA_NQ_REP_20261226 -->
- **NO MEDIDO:** Deslizamiento real en la apertura. <!-- cierre:RUPTURA_PREVIA_NQ_REP_20261226 -->
- **MEDIDO (2026-12-26):** ORB_CONTEXTO_NQ_HOLDOUT_20261226: ORB de NQ con contexto en HOLDOUT: a favor, LORD++ rechaza; débil desde 2025 fuera de DESC. `orb_contexto_nq_holdout_20261226/RESULTADO.md`. <!-- cierre:ORB_CONTEXTO_NQ_HOLDOUT_20261226 -->
- **NO MEDIDO:** Deslizamiento real en la apertura. <!-- cierre:ORB_CONTEXTO_NQ_HOLDOUT_20261226 -->
- **NO MEDIDO:** Resultado en vivo o en papel de esta regla con el reloj corregido. <!-- cierre:ORB_CONTEXTO_NQ_HOLDOUT_20261226 -->
- **NO MEDIDO:** Cuentas prop con el neto de fuera de DESC. <!-- cierre:ORB_CONTEXTO_NQ_HOLDOUT_20261226 -->
- **MEDIDO (2026-12-26):** PANICO_REP_HOLDOUT_20261226: PÁNICO en REP y HOLDOUT juntos: no concluye; pierde desde 2020. `panico_rep_holdout_20261226/RESULTADO.md`. <!-- cierre:PANICO_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** PÁNICO con stop: no se mide sobre estos datos. <!-- cierre:PANICO_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** PÁNICO como etiqueta de otras reglas fuera de DESC. <!-- cierre:PANICO_REP_HOLDOUT_20261226 -->
- **MEDIDO (2026-12-26):** CANASTA_TOTAL_REP_HOLDOUT_20261226: Canasta de 15 reglas de baja frecuencia en REP y HOLDOUT juntos: suma, no concluye; correlación media casi cero. `canasta_total_rep_holdout_20261226/RESULTADO.md`. <!-- cierre:CANASTA_TOTAL_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** Canasta con otros pesos o menos patas: no se mide sobre estos datos. <!-- cierre:CANASTA_TOTAL_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** Encaje de la canasta en una cuenta con sus reglas de pérdida. <!-- cierre:CANASTA_TOTAL_REP_HOLDOUT_20261226 -->
- **MEDIDO (2026-12-26):** YEN_PAGO_REP_20261226: Yen tras el día de pago en REP: suma, sin concluir. `yen_pago_rep_20261226/RESULTADO.md`. <!-- cierre:YEN_PAGO_REP_20261226 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:YEN_PAGO_REP_20261226 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:YEN_PAGO_REP_20261226 -->
- **MEDIDO (2026-12-26):** NOCHE_ARRIBA_CON_MIEDO_REP_HOLDOUT_20261226: Noche arriba con miedo en REP y HOLDOUT juntos: no concluye; HOLDOUT solo da cero. `noche_arriba_con_miedo_rep_holdout_20261226/RESULTADO.md`. <!-- cierre:NOCHE_ARRIBA_CON_MIEDO_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** La versión plana al cierre en REP o HOLDOUT. <!-- cierre:NOCHE_ARRIBA_CON_MIEDO_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** La regla con stop: no se mide sobre estos datos. <!-- cierre:NOCHE_ARRIBA_CON_MIEDO_REP_HOLDOUT_20261226 -->
- **MEDIDO (2026-12-26):** RUPTURAS_INDICE_DEBIL_REP_HOLDOUT_20261226: Filtro de índice débil en ORB y RUPTURA, REP y HOLDOUT juntos: en contra. `rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md`. <!-- cierre:RUPTURAS_INDICE_DEBIL_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** El mismo filtro en las otras familias fuera de DESC. <!-- cierre:RUPTURAS_INDICE_DEBIL_REP_HOLDOUT_20261226 -->
- **NO MEDIDO:** La versión con gamma en REP o HOLDOUT: es la misma apuesta y no se lee. <!-- cierre:RUPTURAS_INDICE_DEBIL_REP_HOLDOUT_20261226 -->
- **MEDIDO (2026-12-27):** ACCIONES_BALANCE_REP_20261227: Ruptura de apertura en acciones con balance en REP: replica. `acciones_balance_rep_20261227/RESULTADO.md`. <!-- cierre:ACCIONES_BALANCE_REP_20261227 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:ACCIONES_BALANCE_REP_20261227 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:ACCIONES_BALANCE_REP_20261227 -->
- **MEDIDO (2026-12-27):** TRABADO_AMPLITUD_REP_20261227: Trabado con amplitud en REP: replica. `trabado_amplitud_rep_20261227/RESULTADO.md`. <!-- cierre:TRABADO_AMPLITUD_REP_20261227 -->
- **NO MEDIDO:** HOLDOUT (sellado). <!-- cierre:TRABADO_AMPLITUD_REP_20261227 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:TRABADO_AMPLITUD_REP_20261227 -->
- **MEDIDO (2026-12-27):** TRABADO_AMPLITUD_HOLDOUT_20261227: Trabado con amplitud en HOLDOUT: neto cero, no cubre el costo. `trabado_amplitud_holdout_20261227/RESULTADO.md`. <!-- cierre:TRABADO_AMPLITUD_HOLDOUT_20261227 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:TRABADO_AMPLITUD_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-27):** DOBLE_PICO_REP_HOLDOUT_20261227: Doble pico en oro y plata, REP y HOLDOUT: en contra. `doble_pico_rep_holdout_20261227/RESULTADO.md`. <!-- cierre:DOBLE_PICO_REP_HOLDOUT_20261227 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:DOBLE_PICO_REP_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-27):** SALTO_VELA_REP_HOLDOUT_20261227: Salto o vela con balance en acciones, REP y HOLDOUT: no concluye, casi sin ganancia. `salto_vela_rep_holdout_20261227/RESULTADO.md`. <!-- cierre:SALTO_VELA_REP_HOLDOUT_20261227 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:SALTO_VELA_REP_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-27):** RUPTURA_BALANCE_HOLDOUT_20261227: Ruptura con balance en acciones, HOLDOUT: pierde. `ruptura_balance_holdout_20261227/RESULTADO.md`. <!-- cierre:RUPTURA_BALANCE_HOLDOUT_20261227 -->
- **NO MEDIDO:** Operación en papel o en vivo. <!-- cierre:RUPTURA_BALANCE_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-27):** YEN_PAGO_HOLDOUT_20261227: Yen tras el pago en HOLDOUT: casi no gana y desde 2020 nada. `yen_pago_holdout_20261227/RESULTADO.md`. <!-- cierre:YEN_PAGO_HOLDOUT_20261227 -->
- **NO MEDIDO:** Operación en vivo o en papel. <!-- cierre:YEN_PAGO_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-27):** AVISOS_NOCTURNOS_REP_HOLDOUT_20261227: Avisos nocturnos juntos en REP y HOLDOUT: en contra; un aviso solo gana igual que dos o más. `avisos_nocturnos_rep_holdout_20261227/RESULTADO.md`. <!-- cierre:AVISOS_NOCTURNOS_REP_HOLDOUT_20261227 -->
- **NO MEDIDO:** La combinación con TERMINAL (desde 2026-10-01). <!-- cierre:AVISOS_NOCTURNOS_REP_HOLDOUT_20261227 -->
- **NO MEDIDO:** Otro mínimo de avisos: no se mide sobre estos datos. <!-- cierre:AVISOS_NOCTURNOS_REP_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-27):** MIEDO_GIGANTES_REP_HOLDOUT_20261227: Miedo caro con gigantes en corto en REP y HOLDOUT desde 2019: +126 USD por día, no concluye. `miedo_gigantes_rep_holdout_20261227/RESULTADO.md`. <!-- cierre:MIEDO_GIGANTES_REP_HOLDOUT_20261227 -->
- **NO MEDIDO:** TERMINAL (desde 2026-10-01). <!-- cierre:MIEDO_GIGANTES_REP_HOLDOUT_20261227 -->
- **NO MEDIDO:** Otros tercios, la última hora y la versión con caída de ayer: no se miden sobre estos datos. <!-- cierre:MIEDO_GIGANTES_REP_HOLDOUT_20261227 -->
- **MEDIDO (2026-12-28):** T_SIETE_CAUSAS_20261228: T con siete causas o más en REP y HOLDOUT desde 2018: +0,068 rangos contra +0,029 del resto; a favor. `t_siete_causas_20261228/RESULTADO.md`. <!-- cierre:T_SIETE_CAUSAS_20261228 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): queda para después, por decisión de Nico. <!-- cierre:T_SIETE_CAUSAS_20261228 -->
- **NO MEDIDO:** Otros cortes del puntaje: no se miden sobre estos datos. <!-- cierre:T_SIETE_CAUSAS_20261228 -->
- **MEDIDO (2026-12-28):** CANASTA_INTRADIA_T_20261228: T+R+Z en REP y HOLDOUT desde 2020: +1.214 USD por mes con un micro cada una, t 3,75; a favor. `canasta_intradia_t_20261228/RESULTADO.md`. <!-- cierre:CANASTA_INTRADIA_T_20261228 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): queda para después, por decisión de Nico. <!-- cierre:CANASTA_INTRADIA_T_20261228 -->
- **NO MEDIDO:** Repartir las ocho reglas en varias cuentas. <!-- cierre:CANASTA_INTRADIA_T_20261228 -->
- **MEDIDO (2026-12-28):** BONOS_MIEDO_REP_HOLDOUT_20261228: Bonos con miedo en REP y HOLDOUT: −0,036 ATR por operación, en contra. `bonos_miedo_rep_holdout_20261228/RESULTADO.md`. <!-- cierre:BONOS_MIEDO_REP_HOLDOUT_20261228 -->
- **NO MEDIDO:** TERMINAL (desde 2026-10-01). <!-- cierre:BONOS_MIEDO_REP_HOLDOUT_20261228 -->
- **NO MEDIDO:** Otras horas, otros cortes de VIX y ZB: no se miden sobre estos datos. <!-- cierre:BONOS_MIEDO_REP_HOLDOUT_20261228 -->
- **MEDIDO (2026-12-28):** ACOMPANADAS_REP_HOLDOUT_20261228: T y ORB_NQ acompañadas en REP y HOLDOUT: +0,040 rangos contra +0,020 solas; no concluye (p 0,059). `acompanadas_rep_holdout_20261228/RESULTADO.md`. <!-- cierre:ACOMPANADAS_REP_HOLDOUT_20261228 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga. <!-- cierre:ACOMPANADAS_REP_HOLDOUT_20261228 -->
- **NO MEDIDO:** Otras compañeras u otras reglas: no se miden sobre estos datos. <!-- cierre:ACOMPANADAS_REP_HOLDOUT_20261228 -->
- **MEDIDO (2026-12-29):** DIEZ_MEJORES_REP_HOLDOUT_20261229: Diez mejores del traslado en REP y HOLDOUT: +0,053 desvíos netos, un tercio de DESC; no concluye (p 0,075). `diez_mejores_rep_holdout_20261229/RESULTADO.md`. <!-- cierre:DIEZ_MEJORES_REP_HOLDOUT_20261229 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): sellado. <!-- cierre:DIEZ_MEJORES_REP_HOLDOUT_20261229 -->
- **NO MEDIDO:** Las demás celdas del traslado en REP y HOLDOUT: no autorizado. <!-- cierre:DIEZ_MEJORES_REP_HOLDOUT_20261229 -->
- **MEDIDO (2026-12-29):** TREINTA_MEJORES_REP_HOLDOUT_20261229: Treinta mejores reglas nunca abiertas en REP y HOLDOUT: neto cero, 15 de 30 positivas; no sobreviven. `treinta_mejores_rep_holdout_20261229/RESULTADO.md`. <!-- cierre:TREINTA_MEJORES_REP_HOLDOUT_20261229 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): sellado. <!-- cierre:TREINTA_MEJORES_REP_HOLDOUT_20261229 -->
- **NO MEDIDO:** Tandas con programa propio que no guardaron ficha. <!-- cierre:TREINTA_MEJORES_REP_HOLDOUT_20261229 -->
- **MEDIDO (2026-12-29):** CIERRE_NQ_REP_HOLDOUT_20261229: Cierre del Nasdaq con VIX alto en REP y HOLDOUT: +8,46 USD por micro (DESC +23,36), p 0,15; no concluye. `cierre_nq_rep_holdout_20261229/RESULTADO.md`. <!-- cierre:CIERRE_NQ_REP_HOLDOUT_20261229 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga. <!-- cierre:CIERRE_NQ_REP_HOLDOUT_20261229 -->
- **NO MEDIDO:** Otros niveles, horas o mercados: no se miden sobre estos datos. <!-- cierre:CIERRE_NQ_REP_HOLDOUT_20261229 -->
- **MEDIDO (2026-12-30):** ORO_0301_REP_HOLDOUT_20261230: Oro de las 03:01 en REP y HOLDOUT: −0,025 rangos netos (DESC 0,0836); no gana. `oro_0301_rep_holdout_20261230/RESULTADO.md`. <!-- cierre:ORO_0301_REP_HOLDOUT_20261230 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga. <!-- cierre:ORO_0301_REP_HOLDOUT_20261230 -->
- **NO MEDIDO:** La versión original y las otras horas: no se leen. <!-- cierre:ORO_0301_REP_HOLDOUT_20261230 -->
- **MEDIDO (2027-01-02):** RUPTURA_NY_CRIPTO_REP_HOLDOUT_20270102: Ruptura de Nueva York en BTC y ETH, REP y HOLDOUT: 8,3 pb netos (DESC 36,0); no concluye. `ruptura_ny_cripto_rep_holdout_20270102/RESULTADO.md`. <!-- cierre:RUPTURA_NY_CRIPTO_REP_HOLDOUT_20270102 -->
- **NO MEDIDO:** Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga. <!-- cierre:RUPTURA_NY_CRIPTO_REP_HOLDOUT_20270102 -->
- **NO MEDIDO:** Sólo ETH, otras horas, cortos y el filtro de funding: no se leen. <!-- cierre:RUPTURA_NY_CRIPTO_REP_HOLDOUT_20270102 -->
