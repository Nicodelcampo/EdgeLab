# ORO-A5: 20 reglas intradía de alta frecuencia en oro (GC), M1 real de futuros 2008–2025 con A5 (pre-registro, 2026-12-01)

Estado: PRE-REGISTRO — se commitea antes de calcular cualquier desenlace con signo. Lo único calculado antes (declarado):
- el preflight de causalidad (datos sintéticos);
- la fase 0 SIN SIGNO de las 25 definiciones (`FASE0.json`): fricción/riesgo, |movimiento| contra la fricción y conteo en DESC.

Datos del pre-registro:
- **Pedido de Nico (2026-12-01):** «EdgeLab le dio poca importancia al oro: 20 estrategias con muchas operaciones para el oro, habiendo leído
  los aprendizajes y herramientas de EdgeLab»; «corrélo en Kaggle».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Etapas:** EF2 (fase 0) → EF3 DESC → EF4 REP (partición `HOLDOUT-A5`). HOLDOUT A5 y terminal no se abren; el módulo ni siquiera genera
  eventos en sesiones HOLDOUT/EMBARGO.
- **Familia:** `ORO_A5` (nueva). **Módulo:** `edgelab/research/oro_a5.py` (contrato de `tablas`; preflight OK). **Fase 0:** `tools/oro_a5.py`.
- **Corrida:** en **Kaggle** con `tools/tablas.py lanzar edgelab.research.oro_a5 M1NT8:GC:20080102:20250731` (dataset M1 de NT8). Después,
  DESC/REP con `a5`.
- **Calibración K30:** `a5_campana.py calibrar_m1` → `lanzar_ticks` (ticks reales de GC en Kaggle, 2025-08-05 → 2026-03-31) → `calibracion`.

Antecedentes: `python tools/antecedentes.py "oro gold GC fixing comex almuerzo noche gvz" --familia ORO_A5` y FACTORES (todas las entradas
de oro).
- **No se repite:**
  - Oro overnight comprado: beta, F-FLUJOS-INST-20Y / FXF2.
  - SOM en la apertura COMEX 08:20 (F-SOM-TRANSFER-NO).
  - Ruptura del rango de Londres (F-REELS-20261108).
  - Franklin en GC (≈ 0).
  - CVGAP2-GC y cierre COMEX (refutados atrás).
  - Dual Thrust, Supertrend y Gann HiLo H1 en oro.
  - Inside bar H4.
- **Se apalanca:**
  - «oro al almuerzo» (canasta v4 de COSECHA_POZO, PISTA);
  - compresión de volatilidad (F-COMPRESION-VOL-CRECE, F-GLOBAL-VOLCOMP-M1DK con oro, PISTA_VIVA);
  - reversión de movimientos extendidos.
- **Literatura:** fixing de Londres (Caminschi y Heaney 2014; Abrantes-Metz y Metz) y momentum intradía (Gao et al.).

Cambio respecto a falla previa:
- **Fricción del oro:** 0,605 pts. Con stops de 0,25·ATR, la fricción pasaba de 0,1 R en 2013–2019 (F-STOP-CORTO-ES-FRICCION). Acá el stop
  es de 0,75·ATR20.
- **Salida por hora:** el costo se juzga contra el movimiento de la tenencia (≥ 3×, V2 de la ADENDA_V3), no sólo contra el stop.
- **Causalidad:** decisión en la primera M1 de una ventana de 5 min, y salida por reloj aritmético (k + minutos).
  - Antes, «la última vela antes de T» y el índice de salida dependían de velas futuras; el preflight lo cazó en este diseño.
- **Zona horaria real de Londres y NY** (K58).
- **Una decisión por día:** N de 17 a 257 por año en DESC.
- **Las de lado fijo llevan control de exposición** (`CONTROL`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- K27/K29/K42/K49: potencia; REP sólo con potencia.
- K30: calibración contra ticks antes de leer.
- K40: motor único M1.
- K48: GVZ del cierre previo, ATR con sesiones cerradas.
- K55/K56: diagnóstico de grilla y episodios.
- K58: horas.

Potencia previa: el N no es el problema.
- **Operaciones en DESC:** 17–257 por año según la regla, 166–2.560 en total (`FASE0.json`).
- **REP:** se lee sólo para nominadas con potencia ≥ 0,80 en días al nivel LORD++ (`a5.plan_lectura`, K49). Lo que no llega queda
  `SIN_POTENCIA_PREVIA`.
- **Expectativa honesta:** efectos de 0,02–0,05 R por operación. Las de ≈ 250/año tienen potencia para eso; las de < 60/año, sólo para
  efectos ≥ 0,1 R.

Diagnóstico de mecanismo: no hay grilla.
- 25 reglas fijas de 11 mecanismos, con 1–3 variantes cada uno, declaradas abajo.
- Número efectivo ≈ 11: las variantes cont/rev y fade/cont del mismo evento son la MISMA población con signo opuesto. Eso las vuelve
  pruebas de los DOS canales (CLAUDE.md), no dos hallazgos.
- Se publican episodios por mes antes de cualquier «apagada».

## 0b. Enmienda (2026-12-01, antes de leer cualquier desenlace)
- **Qué estaba mal:** la salida se fijaba como índice «k + minutos». Con minutos faltantes salía tarde: 2–6 % de las operaciones, y 16 % en
  RV_COMP. Lo destapó el generador viable (G5).
- **Corrección:**
  - el motor único acepta la salida por HORA (`fin_t`, `edgelab/research/ejecucion.py`, test `tests/test_ejecucion_salida_por_hora.py`);
  - el módulo emite `fin_t` y la ejecución es `P_obj_stop_fin_t`.
- **Kernels descartados:** los lanzados con el código anterior (`t-oro-a-ec2103-*`) quedan DESCARTADOS sin leer. La cadena rechaza tablas
  de código no vigente (K41).
- **Fase 0:** re-calculada con la salida por hora. Las mismas 19 pasan.

## 0c. Enmienda (2026-12-01, antes de leer DESC)
- **Qué pasó:** la primera calibración dio 5/23. El filtro A5 del módulo (eventos sólo en DESC/REP) se aplicaba también a la ventana de
  calibración, 2025-08-05 → 2026-03-31, que está fuera del análisis y ya está mirada.
  - Quedaban ≈ 58 sesiones; las reglas de baja frecuencia no podían juntar las 30 sesiones comunes que exige `calibrar_por_sesion`.
  - Es el diseño del filtro, no la regla. El pre-registro decía «calibración en 2025-08-05 → 2026-03-31», sin filtrar meses.
- **Corrección:** el filtro rige sólo hasta 2025-07-31. La ventana de análisis no cambia.
- **Kernels:** se relanzan (código nuevo, K41). La calibración anterior queda en `descartada_calibracion_v1/`.

## 1. Las 25 reglas (justificación económica | cómo podría refutarse)
Stop 0,75·ATR20 (sesiones cerradas); salida por hora (sin objetivo, salvo LUNCH_FADE: el medio del rango); horas NY salvo indicación.

| # | Regla | Entrada → salida | Por qué | Se refuta si |
|---|---|---|---|---|
| 1 | FIXPM_PRE | venta 14:30 → 15:00 Londres | caída hacia el fixing PM | neto ≤ 0, o no supera a la misma venta 1 h antes (CTRL) |
| 2 | FIXPM_POST_FADE | 15:05 Londres, contra el movimiento 14:30→15:05, → 16:00 | reversión del empuje del fixing | neto ≤ 0 |
| 3 | FIXAM_PRE | venta 10:00 → 10:30 Londres | ídem, fixing AM | ídem |
| 4 | FIXAM_POST_FADE | 10:35 Londres, contra → 11:30 | ídem | ídem |
| 5–7 | ON_REV_025 / ON_REV_050 / ON_CONT_025 | 08:20; noche (18:00→08:20) > k·ATR; en contra (REV) o a favor (CONT) → 13:30 | reversión «tug of war» noche/día | REV ≤ 0 y CONT ≤ 0 (dos canales) |
| 8–9 | MOM_30 / MOM_30_PREV | 13:00 a favor de los primeros 30 min de COMEX (o contra el cierre previo) → 13:30 | momentum intradía (Gao et al.) | neto ≤ 0 |
| 10 | LUNCH_FADE | 11:30–13:00: falso quiebre del rango 08:20–11:30 que vuelve adentro → hacia el medio; salida 13:30 | «oro al almuerzo» | neto ≤ 0 |
| 11 | LUNCH_BREAK | 13:00–15:00: cierre fuera del rango 08:20–13:00 → a favor hasta 16:55 | quiebre tras el almuerzo | neto ≤ 0 |
| 12–13 | SPIKE0830_FADE / _CONT | 08:35 si 08:30→08:35 > 0,15·ATR → contra o a favor → 09:30 | sobrerreacción o asimilación del dato macro | los dos canales ≤ 0 |
| 14 | HORA_REV | primera hora de COMEX (09:20…12:20) que se mueve > 0,4·ATR → contra 60 min | reversión de un exceso de liquidez | neto ≤ 0 |
| 15 | GVZ_COMP | compra 08:20 → 13:30 si z6(GVZ del cierre previo) < −1 | compresión de la implícita (PISTA_VIVA) | neto ≤ 0, o no supera a la compra de todos los días (CTRL) |
| 16 | RV_COMP | compra 18:00 → 13:30 si ATR5 < 0,75·ATR20 | compresión realizada | ídem (CTRL) |
| 17 | ASIA_REV | 01:00 si Asia (18:00→01:00) > 0,3·ATR → contra → 03:00 | rango asiático, poca liquidez | neto ≤ 0 |
| 18–19 | LDN_CONT / LDN_REV | 08:20 si Londres (03:00→08:00) > 0,3·ATR → a favor o en contra → 11:00 | NY continúa o corrige a Londres | los dos canales ≤ 0 |
| 20 | VIERNES_REV | viernes 11:00 si la semana (apertura del lunes→11:00) > 1·ATR → contra → 13:30 | cierre de posiciones antes del fin de semana | neto ≤ 0 |
| 21 | FIXPM_SESION | venta 12:00 → 15:00 Londres | (reemplazo de 1) caída de la mañana hacia el fixing | neto ≤ 0, o no supera a la misma venta 3 h antes (CTRL) |
| 22 | FIXAM_SESION | venta 08:00 → 10:30 Londres | (reemplazo de 3) | ídem |
| 23 | MOM_60 | 12:20 a favor de la primera hora de COMEX → 13:30 | (reemplazo de 8) | neto ≤ 0 |
| 24 | MOM_ON_TARDE | 11:30 a favor de la noche (18:00→08:20) → 13:30 | (reemplazo de 9) | neto ≤ 0 |
| 25 | POST_COMEX_REV | 13:30 si COMEX (08:20→13:30) > 0,5·ATR → contra → 16:55 | (reemplazo de 4) reversión tras el cierre de COMEX | neto ≤ 0 |

## 2. Fase 0 (ya calculada, sin signo) y decisión
- **Regla:**
  - mediana de fricción/riesgo ≤ 0,08 R;
  - mediana de |movimiento de la tenencia| ≥ 3 × la fricción;
  - n DESC ≥ 30.
- **No pasan (6), `DESCARTADA_FRICCION`, sin mirar desenlaces:** FIXPM_PRE (2,98×), FIXAM_PRE (1,49×), FIXAM_POST_FADE (1,82×), MOM_30 (1,82×),
  MOM_30_PREV (1,82×) y MOM_60 (2,64×). En 30–60 min el oro no se mueve lo suficiente para pagar el costo.
- **Reemplazos:**
  - Las reglas 21–25 se diseñaron DESPUÉS de ver la fase 0 sin signo de las 20 primeras.
  - Es una elección informada sólo por magnitudes sin signo (no por resultados). Se declara y se cuentan las 25.
  - No hay más iteraciones: MOM_60 no pasó y queda descartada.
- **Pasan 19:** las que van a DESC.

## 3. DESC, REP y decisión
- **Calibración K30:** antes de correr DESC. Las que no calibran no se nominan.
- **Fase 1 (EF3, DESC):**
  - BH q 0,10 sobre el R bruto de las 19 (una prueba por regla);
  - nominación por `a5.nominar`: calibra, R bruto > 0 y ≥ 60 % de años positivos;
  - se publican R neto, operable, contraste contra su CONTROL y episodios.
- **Fase 2 (EF4, REP):** nominadas con potencia ≥ 0,80 en días, un paso de LORD++.

## 4. Cómo podría refutarse (familia)
- **Si ninguna pasa BH en DESC con neto > 0:** estas 11 lógicas intradía no tienen ventaja neta en el oro 2008–2025.
- **Alcance:** «esta traducción con stop 0,75·ATR y salida por hora», no «el oro».
- **Riesgo a favor:** 25 pruebas y pares de canales opuestos. Una regla que gana con su canal opuesto también ganando no es señal: es
  volatilidad, y se mira con su par.
- **Riesgo en contra:** el stop único (0,75·ATR) puede no ser el de cada mecanismo. Si muere, el alcance es ese stop.

## 5. Contador
- **25 pruebas** (todas, también las 6 descartadas por fricción) en `TRIAL_REGISTRY_GLOBAL.jsonl`.
- **Familia:** `ORO_A5`, nueva.
