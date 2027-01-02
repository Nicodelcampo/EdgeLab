# Exploración de datos vírgenes `VOLIDX_M1` y `flujo_60s` v2 + lecciones `U1-CRUZADO` (2026-12-27)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; nada confirmado; `REP` y `HOLDOUT` intactos).

## 1. Alcance, datos vírgenes y control de sello

- **Bloque único leído:** `DESC` de la partición A5 (`EdgeLab-HOLDOUT-A5-v1`: 7 meses `DESC`, 2 `REP`, 3 `HOLDOUT`), rango `2022-10-06` → `2026-09-30` (`562` sesiones `DESC` disponibles con `VOLIDX_M1`).
- **Datasets privados nuevos evaluados:**
  - `nicolasbuttaro/edgelab-vix-m1-20261227` (`VOLIDX_M1.parquet`, `398.790` barras M1, `2022-10-06` → `2026-09-30`, control de salto de apertura NY `09:30` verificado: `1,52×` rango / `1,49×` vol en DST y `1,78×` / `1,68×` en EST).
  - `nicolasbuttaro/edgelab-flujo-60s-20261226` **v2** (14 futuros líquidos en barras de 60 s con `delta`, volumen bid/ask e impacto).
- **Costos:** canónicos medidos de `edgelab.costos.friccion_rt_puntos(sym, "base" / "adverso")`.
- **Control de sello:** **cero** datos, precios, curvas ni P&L `>= 2026-10-01` usados en este estudio ni incluidos en este documento o en `RESULTADOS.json`.
- **Conteo de pruebas:** `46` celdas vírgenes en Colab CPU `--high-mem` (`2m 54s`, `0,01` CU) + `15` futuros M1 locales en réplica de hermanos de `F3` (cero parámetros nuevos, `0` CU).
- **Benchmark de referencia:** `ORB 15m NQ` en el mismo subconjunto `DESC` (`2022-10-06` → `2026-09-30`): `n=560`, media neta `+0,013 ATR`.

Lectura en dos preguntas (todo en `DESC`):
- **Pregunta 1 (¿paga neto de costo canónico?):** Sólo `F4` (`VIX M1` confirmando la ruptura `15m` de `NQ`) muestra edge neto claro y estable (`+0,066 ATR`, `B/C=11,4`, `22-24` y `25-26` positivos), pero es altamente correlacionado con `ORB_NQ` (`+0,61`). `F1`, `F2`, `F3` (original y reversión en hermanos no vistos) y `F5` no pagan neto de costo de forma robusta.
- **Pregunta 2 (¿el mecanismo es real más allá del ruido/drift?):** El salto intradía `VOLIDX_M1 >= +3%` en `30m` sí refuta de forma contundente la hipótesis *flight-to-quality* (`14/14` celdas negativas, `t=-2,0..-5,0`), y muestra agotamiento bruto real en bonos del Tesoro (`ZN` `p_placebo=0,015`, `ZB` `p_placebo=0,000`), pero el costo canónico de `ZN/ZB` (`0,084–0,086 ATR`) absorbe casi todo ese bruto y **los 10 futuros hermanos no vistos no replican**.

---

## 2. Resumen de las 5 familias vírgenes (`46` celdas en Colab `DESC`)

| Familia | Regla evaluada (síntesis) | Celdas | Mejor celda (`id`) | `n` días | Neto `base` (ATR) | `B/C` | `t` neto | `p_placebo` | `22-24` / `25-26` | `ex_top5` | `corr_orb` | Veredicto `DESC` |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---|
| `F1_VIX_FADE` | Fade cuando `VOLIDX_M1` contradice el movimiento de apertura (`09:45/10:00/10:30 NY`) | 13 | `F1_t630_thr0.2_st0.75_lat1m` | 126 | `+0,0497` | `4,53` | `+1,02` | `0,005` | `+0,0676` / `+0,0165` | `-0,0228` | `-0,081` | **Frágil / `NO_REPETIR`**: `09:45` y `10:00` planos/negativos; en `10:30` `thr=0,35` gira a `-0,0640` (`t=-0,97`) y `ex_top5 < 0`. |
| `F2_VIX_DESCOMP` | Spike `VOLIDX_M1` (`+2,5%/+4%`) que retrocede 50% → largo índices | 4 | `F2_tmax810_spk40bp` | 65 | `+0,0154` | `2,22` | `+0,31` | `0,264` | `-0,0338` / `+0,0550` | `-0,0525` | `-0,492` | **`NO_REPETIR`**: 4/4 celdas `t=-0,63..+0,31`, `p=0,264..0,667`, todas `ex_top5 < 0`. |
| `F3_VIX_FTQ_INTRADIA` | Salto `VOLIDX_M1 >= +3%/+5%` en `15/30/60m` → largo refugios (`ZN, ZB, 6J, GC`), corto `CL` | 14 | (todas negativas) | 11–114 | `-0,0698` a `-0,1559` | `-0,29` a `-5,03` | `-0,83` a `-5,00` | `0,532` a `1,000` | Negativo en ambas mitades | `-0,1112` a `-0,3605` | `-0,089` a `+0,132` | **Dirección original muerta (`14/14` neg.)**. Ver auditoría forense y réplica en 10 hermanos en §3. |
| `F4_VIX_CONTEXTO_APERTURA` | Ruptura `NQ/ES` `15m/30m` condicionada a `VOLIDX_M1` confirmando vs contradiciendo | 4 | `F4_NQ_15m_CONF` | 321 | `+0,0658` | `11,39` | `+2,31` | `0,005` | `+0,0472` / `+0,0876` | `+0,0338` | `+0,612` | **`PISTA_VIVA` (filtro/sizing, no pata independiente)**: en `NQ 15m` confirma `+0,0658` vs contradice `+0,0295` (`diff=+0,0363`); en `ES 30m` confirma `+0,0135` vs contradice `-0,0361` (`diff=+0,0496`); `ES 15m` plano (`diff=-0,0045`). |
| `F5_FLUJO_DIV` | Barras `60s` v2 (`NQ/ES/MNQ/MES/YM/RTY`): `5a` trampa precio-delta, `5b` desequilibrio opuesto `NQ-ES`, `5c` asimetría de impacto NY | 11 | (todas vacías o neg.) | `0–64` | `-0,0257` a `-0,0399` | `-1,74` a `-2,45` | `-1,38` a `-2,10` | `0,871` a `0,925` | Sólo `25-26` disponible | `-0,0423` a `-0,0709` | `-0,057` a `+0,334` | **`NO_REPETIR`**: `5a` casi vacío (`n=0..7`); `5b` `-0,0257` (`t=-2,10`); `5c` `-0,0387/-0,0399` (`t=-1,79/-1,38`). |

Detalle de `F4_VIX_CONTEXTO_APERTURA` (4 cruces completos en `RESULTADOS.json`):

| Activo / ventana | Todos (`neto`, `t`) | Confirma (`n`, `neto`, `t`, `22-24 / 25-26`) | Contradice (`n`, `neto`, `t`, `22-24 / 25-26`) | `diff` (`Conf - Cont`) |
|---|---|---|---|---:|
| `NQ 15m` | `+0,0479`, `t=+2,33` | `321`, `+0,0658`, `t=+2,31`, `+0,0472 / +0,0876` | `153`, `+0,0295`, `t=+0,83`, `+0,0599 / -0,0204` | `+0,0363` |
| `NQ 30m` | `+0,0249`, `t=+1,33` | `375`, `+0,0341`, `t=+1,52`, `+0,0326 / +0,0360` | `125`, `+0,0171`, `t=+0,43`, `-0,0025 / +0,0498` | `+0,0170` |
| `ES 15m` | `+0,0194`, `t=+0,95` | `341`, `+0,0164`, `t=+0,61`, `-0,0212 / +0,0631` | `124`, `+0,0209`, `t=+0,54`, `+0,0279 / +0,0112` | `-0,0045` |
| `ES 30m` | `-0,0036`, `t=-0,20` | `385`, `+0,0135`, `t=+0,62`, `+0,0428 / -0,0228` | `110`, `-0,0361`, `t=-0,89`, `-0,0532 / -0,0038` | `+0,0496` |

---

## 3. Auditoría forense de `F3` y réplica cero-parámetros en 10 hermanos no vistos (`15` futuros M1 locales)

Regla congelada (sin re-optimizar nada, idéntica a la corrida de Colab y a `audit_f3_forensic.py`):
- Disparo: primer minuto `k` en `10:00..12:00 NY` donde `VOLIDX_M1 close[k] / close[k-30] - 1 >= +3%`.
- Entrada: `open[k+1]` (primera barra válida en `[k+1, k+4]`), salida `15:55 NY`, sin stop (columna final muestra además `stop 0,50 ATR`).
- Lado de agotamiento/reversión (`RV`, opuesto al FTQ original): `S` para refugios (`ZN, ZB, 6J, GC`), `L` para cíclicos/FX/índices (`CL, 6E, 6B, HG, SI, NG, NQ, ES, YM, RTY, EMD`).
- Placebo: `200` sorteos por año de días `DESC` con el mismo minuto de disparo real (una cola a favor de `RV`).
- Baseline `nj_rv`: retorno bruto `10:30 → 15:55 NY` orientado en `RV` en días `DESC` **sin** salto.

| Símbolo | Grupo | `RV` | `n` | Costo `base` (ATR) | `orig_g` (`t`) | `rev_g` | `rev_nb` | `rev_na` | `B/C` | `t_nb` | `22-24` | `25-26` | `ex_top5` | `nj_rv` | `p_placebo` | `corr_orb` | `stp05_nb` |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ZN` | `ORIGINAL_HAVENS` | `S` | 97 | `0,0857` | `-0,0820` (`-1,90`) | `+0,0820` | `-0,0036` | `-0,0577` | `+0,96` | `-0,08` | `+0,0275` | `-0,0284` | `-0,0547` | `-0,0072` | `0,015` | `-0,070` | `-0,0318` |
| `ZB` | `ORIGINAL_HAVENS` | `S` | 97 | `0,0839` | `-0,0934` (`-2,11`) | `+0,0934` | `+0,0095` | `-0,0449` | `+1,11` | `+0,21` | `+0,0445` | `-0,0184` | `-0,0364` | `-0,0097` | `0,000` | `-0,048` | `+0,0053` |
| `6J` | `ORIGINAL_HAVENS` | `S` | 97 | `0,0381` | `-0,0889` (`-2,07`) | `+0,0889` | `+0,0508` | `+0,0314` | `+2,33` | `+1,18` | `+0,0169` | `+0,0778` | `-0,0086` | `+0,0229` | `0,065` | `-0,046` | `+0,0338` |
| `GC` | `ORIGINAL_HAVENS` | `S` | 97 | `0,0159` | `-0,0234` (`-0,71`) | `+0,0234` | `+0,0075` | `+0,0023` | `+1,47` | `+0,23` | `-0,0321` | `+0,0391` | `-0,0284` | `-0,0116` | `0,170` | `+0,074` | `-0,0048` |
| `CL` | `ORIGINAL_CYCLICAL` | `L` | 94 | `0,0181` | `-0,0657` (`-1,23`) | `+0,0657` | `+0,0476` | `+0,0382` | `+3,63` | `+0,89` | `+0,0344` | `+0,0586` | `-0,0192` | `+0,0139` | `0,095` | `-0,112` | `-0,0054` |
| `6E` | `UNSEEN_FX` | `L` | 97 | `0,0277` | `-0,0287` (`-0,73`) | `+0,0287` | `+0,0010` | `-0,0123` | `+1,04` | `+0,03` | `+0,0017` | `+0,0005` | `-0,0475` | `-0,0076` | `0,190` | `-0,166` | `-0,0313` |
| `6B` | `UNSEEN_FX` | `L` | 65 | `0,0408` | `-0,0138` (`-0,29`) | `+0,0138` | `-0,0270` | `-0,0480` | `+0,34` | `-0,57` | `-0,0321` | `-0,0170` | `-0,0888` | `+0,0047` | `0,390` | `-0,206` | `-0,0258` |
| `HG` | `UNSEEN_CYCLICALS` | `L` | 97 | `0,0205` | `+0,0025` (`+0,08`) | `-0,0025` | `-0,0230` | `-0,0324` | `-0,12` | `-0,70` | `-0,0364` | `-0,0123` | `-0,0655` | `+0,0095` | `0,530` | `-0,255` | `-0,0288` |
| `SI` | `UNSEEN_CYCLICALS` | `L` | 97 | `0,0243` | `-0,0016` (`-0,05`) | `+0,0016` | `-0,0227` | `-0,0334` | `+0,07` | `-0,68` | `+0,0097` | `-0,0485` | `-0,0635` | `+0,0141` | `0,565` | `-0,225` | `-0,0381` |
| `NG` | `UNSEEN_CYCLICALS` | `L` | 97 | `0,0197` | `-0,0221` (`-0,51`) | `+0,0221` | `+0,0025` | `-0,0089` | `+1,13` | `+0,06` | `-0,0078` | `+0,0106` | `-0,0519` | `+0,0010` | `0,385` | `+0,087` | `+0,0020` |
| `NQ` | `UNSEEN_EQUITIES` | `L` | 97 | `0,0046` | `-0,0359` (`-0,58`) | `+0,0359` | `+0,0313` | `+0,0299` | `+7,89` | `+0,50` | `+0,0701` | `+0,0005` | `-0,0444` | `+0,0316` | `0,300` | `-0,330` | `+0,0471` |
| `ES` | `UNSEEN_EQUITIES` | `L` | 97 | `0,0126` | `-0,0210` (`-0,30`) | `+0,0210` | `+0,0084` | `+0,0013` | `+1,67` | `+0,12` | `+0,0175` | `+0,0011` | `-0,0729` | `+0,0239` | `0,300` | `-0,331` | `+0,0144` |
| `YM` | `UNSEEN_EQUITIES` | `L` | 97 | `0,0100` | `-0,0213` (`-0,32`) | `+0,0213` | `+0,0113` | `+0,0074` | `+2,13` | `+0,17` | `+0,0114` | `+0,0113` | `-0,0681` | `+0,0236` | `0,310` | `-0,290` | `+0,0161` |
| `RTY` | `UNSEEN_EQUITIES` | `L` | 97 | `0,0102` | `-0,0442` (`-0,75`) | `+0,0442` | `+0,0339` | `+0,0293` | `+4,33` | `+0,58` | `+0,0222` | `+0,0433` | `-0,0338` | `+0,0077` | `0,110` | `-0,284` | `+0,0397` |
| `EMD` | `UNSEEN_EQUITIES` | `L` | 97 | `0,0128` | `-0,0486` (`-0,74`) | `+0,0486` | `+0,0358` | `+0,0318` | `+3,81` | `+0,55` | `+0,0156` | `+0,0520` | `-0,0422` | `-0,0038` | `0,155` | `-0,305` | `+0,0314` |

### Canastas equitativas (neto `base`, sin stop, unidades ATR, `DESC`)

| Canasta | Días | Media neta (ATR) | `t` neto | `22-24` | `25-26` | `ex_top5` | `corr_vs_orb` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `HAVENS_SHORT` (`ZN, ZB, 6J, GC`) | 97 | `+0,0160` | `+0,52` | `+0,0142` | `+0,0175` | `-0,0169` | `-0,038` |
| `UNSEEN_FX_LONG` (`6E, 6B`) | 97 | `-0,0140` | `-0,36` | `-0,0152` | `-0,0131` | `-0,0609` | `-0,190` |
| `UNSEEN_CYCLICALS_LONG` (`HG, SI, NG`) | 97 | `-0,0144` | `-0,55` | `-0,0115` | `-0,0167` | `-0,0476` | `-0,154` |
| `UNSEEN_EQUITIES_LONG` (`NQ, ES, YM, RTY, EMD`) | 97 | `+0,0242` | `+0,39` | `+0,0273` | `+0,0216` | `-0,0496` | `-0,318` |
| `ALL_UNSEEN_RISK_ON_LONG` (10 no vistos) | 97 | `+0,0060` | `+0,14` | `+0,0072` | `+0,0051` | `-0,0414` | `-0,308` |

### Veredicto honesto de `F3`

- **Dirección FTQ original:** **muerta (`NO_REPETIR`)** (`14/14` celdas en Colab y `14/15` futuros individuales con `orig_g < 0`).
- **Lado opuesto (agotamiento/reversión):** **NO replica en los 10 futuros hermanos no vistos** (`ALL_UNSEEN_RISK_ON_LONG = +0,0060 ATR, t=+0,14`; `UNSEEN_FX_LONG = -0,0140`; `UNSEEN_CYCLICALS_LONG = -0,0144`). En `NQ/ES/YM`, el bruto post-salto (`+0,021..+0,036`) coincide con el *drift* base de días sin salto (`+0,024..+0,032`, `p_placebo=0,30..0,31`). Las **5 canastas** colapsan a negativo al quitar los 5 mejores días (`ex_top5 = -0,0169` a `-0,0609`).
- **Hallazgo real acotado (por qué no es ruido puro en tasas):** en `ZN` (`+0,0820` bruto, `p_placebo=0,015`) y `ZB` (`+0,0934` bruto, `p_placebo=0,000`), el agotamiento post-salto de `VOLIDX_M1` **sí es real en bruto**, pero el costo canónico (`0,0857` y `0,0839 ATR`) lo consume entero (`B/C = 0,96–1,11`). `6J` (`+0,0508`, `t=+1,18`) y `CL` (`+0,0476`, `t=+0,89`) son los únicos originales que despejan costo, pero ambos quedan negativos `ex_top5` y no fueron confirmados por sus hermanos (`6E/6B` ni `HG/SI/NG`).
- **Clasificación:** **`NO_REPETIR`** como estrategia autónoma en futuros con costo canónico (no abrir `REP` para perseguir `6J`/`CL` sueltos, sería *cherry-picking*). Sólo tendría sentido revisitar el agotamiento bruto de `ZN/ZB` en una hipótesis futura de ejecución ultra-barata (ETF/bonos/timing de salidas existentes), con pre-registro propio.

---

## 4. Lecciones metodológicas de `U1-CRUZADO` y diseño anti-sobreajuste (sólo evidencia `< 2026-10-01`)

A partir de la auditoría del repo (`docs/research/HALLAZGO_LOOKAHEAD_DISPAROS_U1_20261102.md`, `docs/research/u1_cruzado_en_prop_20261227/EXPLORACION.md` y el historial de `U1-B` / áreas adaptadas), la diferencia entre lo que sobrevivió causalmente (`U1-CRUZADO` con `causal=True`: `DESC ago-25..mar-26` `n=64, +4,4 pts/op`; `REP abr..sep-26` `n=109, +15,6 pts/op, p=0,026`) y lo que murió (`U1-B`, `11,9M` celdas → `-0,18`; `F-AREAS-LUXIMB-ADAPTADAS` → `1/228` positivas) se explica por **5 palancas de diseño concretas**:

1. **Sensor de datos antes que indicador:** `USATECH` CFD de Dukascopy usa *mid-quote* `(bid+ask)/2`, que filtra el rebote *bid-ask* de las operaciones `Last` en CME que rompe la detección de micro-huecos (`O0 != C1`) en futuros. Cuando un mecanismo depende de microestructura de precios, **primero validar el sensor**; no asumir que el mismo algoritmo lee igual `Last` que *mid-quote*.
2. **Simplicidad estructural vs grilla masiva:** `U1-CRUZADO` conserva sólo 4 parámetros geométricos desnudos (`N>=3`, `W=40`, `A/H>=8`, `x=0,25`, tope `3×`), sin ninguno de los sub-filtros de volumen/VWAP/velocidad de `U1-INDAGA` que sobreajustaron `U1-B`. Cada filtro extra sin mecanismo probado encoge la muestra y fabrica falsos positivos.
3. **Colchón real sobre fricción (`Bruto/Costo >= 3×`):** en `U1-CRUZADO`, la distancia mediana a objetivo (`36–44 pts` en `NQ`) supera por más de `10×` la fricción de viaje redondo (`~1,55–1,98 pts`). Por contraste, las familias intradía cortas de `60s` (`F5`) y el agotamiento en `ZN/ZB` (`B/C ≈ 1,0`) mueren contra el costo canónico aunque exista señal bruta.
4. **Escala fija como filtro implícito de régimen:** un `W=40 pts` fijo no escala con el índice: pasó de `~0,31%` en 2023 a `~0,14%` en 2025–2026. Antes de atribuir un cambio de rendimiento al mecanismo, verificar qué fracción relativa representa un parámetro en puntos; los traslados entre activos requieren escalar sabiendo que eso cambia las señales disparadas.
5. **Decorrelación estructural de horario y mecanismo:** la reversión de barridos fallidos durante RTH (`09:00–14:00 NY`) presenta correlación cercana a cero o levemente negativa frente a rupturas de apertura (`-0,09` con `ORB_NQ` y `0,01` con `T` en `docs/research/u1_cruzado_en_prop_20261227/EXPLORACION.md`). **Para diversificar una cartera de rupturas, buscar mecanismos de reversión RTH con `B/C >= 3×`, no otra variante de ruptura `09:30`.**

---

## 5. Qué queda cerrado y próximos pasos útiles

- **Cerrado (`NO_REPETIR`):** `F1_VIX_FADE` (salvo nueva hipótesis causal con mecanismo distinto), `F2_VIX_DESCOMP`, `F3_VIX_FTQ_INTRADIA` (tanto dirección FTQ original como canasta autónoma de reversión en futuros con costo canónico), y `F5_FLUJO_DIV` sobre barras `60s` v2.
- **Única pista viva nueva (`PISTA_VIVA`):** `F4` (`VOLIDX_M1` confirmando la dirección de `ORB 15m NQ` en `09:30–09:45 NY`). No es una pata independiente (`corr=+0,61`), sino un **candidato a filtro/sizing** de `ORB_NQ` (e.g., tamaño normal cuando confirma, mitad o cero cuando contradice). Antes de tocar `REP`, fijar un pre-registro de una sola prueba (`NQ 15m`, confirma vs contradice).
- **Regla de diseño vigente (`PALANCA_DE_DISENO`):** aplicar los 5 puntos de §4 (sensor, simplicidad, `B/C >= 3×`, revisión de escala fija y decorrelación real) antes de lanzar cualquier nueva búsqueda intradía.
