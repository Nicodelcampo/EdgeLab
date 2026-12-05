# Paneo de EdgeLab: cómo conectar las partes, si la materia prima vista sirve, y qué reglas de muchas operaciones quedan (2026-12-05)

Estado: VIGENTE — diagnóstico y plan, sin corridas nuevas ni pruebas contadas. Responde al pedido de Nico del 2026-12-05: «Primero hacé un
paneo general para determinar cómo convendría conectar las partes de EdgeLab. Luego determiná si la materia prima verdaderamente no sirve por
estar vista o sirve igual con los controles correspondientes. Luego continuá trabajando en reglas que tengan buena cantidad de operaciones,
que salgan de los bloques ya extraídos y validados.»
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Fuentes leídas en el momento: `docs/MODULES.md`, `docs/cartera/EDGES_PROBABLES.md`, `docs/research/vias_rentabilidad_20261129/VIAS.md` y
  `LIBRO_EVIDENCIA.json`, `docs/research/HOLDOUT_VENTANAS.jsonl`, `docs/forward/FLUJO_SEMANAL.md`, `tools/forward_mensual.py`,
  `edgelab/metasimu/validador_proceso.py` y `fechas_publicacion.py`, `docs/research/confianza_sin_forward_20261127/RESULTADO.md`,
  `docs/research/carril2_emd_20261127/RESULTADO.md`, `docs/research/mejora_sf_20261119/CONF.json`, `FACTORES.jsonl`.

## 1. Cómo están conectadas hoy las partes

| Capa | Qué hace | Piezas | Adónde va su salida hoy |
|---|---|---|---|
| Materia prima | Datos sellados y particionados (A4/A5) | `m1nt8`, `holdout.py`, `datos.py traer` | A todos los generadores |
| Bloques | Piezas causales: contexto, gatillo, salida | Mini-Builder (`tools/kaggle_mini_builder/`, catálogos v1–v3), `banco_eventos.GENERADORES`, plantillas de `generador_viable` | Sólo a su propio motor |
| Generadores | Combinan bloques en reglas y eligen | MetaSimu V2/V3-T (`edgelab/metasimu/`), motor Mini-Builder, generador viable, `grilla_generica` + `embudo` | Cada uno a su RESULTADO.md |
| Validación del proceso | Máquina del tiempo causal por orígenes, contra placebo | `validador_proceso.simular_proceso_pasado`, `tools/proceso_generador.py` | Al RESULTADO de la corrida |
| Validación de la regla | Escalera DESC → REP → HOLDOUT A5, BH, LORD++ | `funnel/escalera.py`, `tablas.py`, `holdout_ventanas` | A `FACTORES.jsonl` |
| Evidencia | Posterior por edge con muestras limpias | `tools/vias_rentabilidad.py` → `LIBRO_EVIDENCIA.json` | A `edges_probables.py` (PROBABLE / POSIBLE / PISTA y tamaño) |
| Operación | Foto mensual congelada y e-procesos | `tools/forward_mensual.py foto`, `regimen_forward.py`, `seguimiento_forward.py` | A `docs/forward/REGISTRO_FORWARD.jsonl` |

**Lo que está desconectado:**
1. **Bloques → generador que funciona.** El único generador con ventaja medida como proceso es el MetaSimu V2/V3-T sobre ETF diarios
   (HOLDOUT A5 Sharpe 0,84; regenerado cada año ≈ 0,6). Un tercio de su total y la mitad de su timing vienen de reglas de la familia de
   Carril 2 (D7, TOM, TT, IBS) aplicadas a otros activos (VIAS §8). Es decir, **el motor que gana ya es un generador de bloques de prima
   conocida**. Los bloques del Mini-Builder y el generador viable nunca alimentaron ese motor: cada uno corre con su propio selector y su
   propia materia prima genérica, y los tres que se midieron como proceso no tuvieron ventaja (METASIMU_FUTUROS, MOTOR_MINI_BUILDER_MEJORAS,
   PROCESO_GENERADOR_VIABLE).
2. **Validación de la regla → evidencia.** El libro de evidencia se carga a mano con muestras limpias, y un RESULTADO nuevo no llega solo
   a `edges_probables`. La escalera DESC/REP/HOLDOUT produce `FACTORES`, pero el nivel operativo lo da el libro.
3. **Generador → forward.** La foto mensual congela la cartera del motor V3-T y reglas sueltas (Tesoros fin de mes). Ningún otro generador
   tiene camino a la foto, y está bien que no lo tenga hasta que pase el validador de procesos.

**Cómo conviene conectarlas** (en este orden, cada flecha con una compuerta que ya existe):

```
bloque nuevo ──(placebo propio, DESC)──► catálogo de bloques con estado (VALIDADO / SIN_POTENCIA / RECHAZADO)
        │
        ▼
regla del catálogo del MetaSimu (fecha de publicación obligatoria, fechas_publicacion.ANIO)
        │
        ▼
proceso: validador_proceso contra placebo (tools/proceso_generador.py) ──► compuerta PILOTO_CHICO / APROBADO_LANZAR
        │
        ▼
libro de evidencia (muestras limpias declaradas) ──► edges_probables (nivel y tamaño)
        │
        ▼
forward_mensual foto (congelado) ──► e-proceso ──► libro (muestra "forward")
```

- **Una sola fábrica:** los bloques validados entran al catálogo del MetaSimu, que es el selector que funciona, y no a un selector nuevo.
  Ejemplo: el IBS a 1 h del Mini-Builder (SUPERA_PLACEBO en ES/NQ/YM) es la misma prima que `IBS` del catálogo de ETF; su versión en
  futuros entra como ejecución alternativa de esa regla, no como regla nueva.
- **Vara única del generador:** información por mes neta de fricción (operaciones por mes × (R/desvío)², F-FRECUENCIA-MINIMA-B) medida
  como proceso contra placebo. Es la forma operativa de «cuantas más operaciones mejor»: más operaciones suben la información sólo si el
  R neto por operación no cae; si la fricción se come el R, más operaciones bajan la información (PROCESO_GENERADOR_VIABLE: 685 ops/mes,
  placebo medio −0,29 de Sharpe).
- **Lo que queda por construir** (código, sin corridas): (a) el estado de cada bloque en un solo JSON que lean el MetaSimu y el Mini-Builder;
  (b) que `vias_rentabilidad.py` lea las muestras limpias de los RESULTADO.json que las declaran, en vez de copiarlas a mano. Ninguna de
  las dos cambia gates ni semántica de validación.

## 2. ¿La materia prima vista no sirve, o sirve con controles?

**Sirve, y ya se usa con los controles correctos.** El libro de evidencia separa la muestra con la que se eligió (tipo `seleccion`, que no
entra a la verosimilitud) de las muestras limpias (`holdout`, `pre_muestra`, `transferencia`, `post_publicacion`, `replica`, `forward`,
`otra_construccion`), con heterogeneidad declarada `h` y un prior positivo sólo si la prima era conocida antes. Con eso, una prima vista en
DESC no queda inutilizada: queda con su posterior, y lo que se prohíbe es volver a elegir variantes sobre los mismos datos.

El problema real no es que esté vista, sino que **las muestras históricas limpias de las primas de índices ya se gastaron**:

| Materia prima | Selección | Muestras limpias ya consumidas | Qué queda limpio |
|---|---|---|---|
| Reversión corta y calendario en índices de EE. UU. (Carril 2: IBS, D7, TT, TOM; IBS a 1 h del Mini-Builder) | DESC+REP 2006–2025 (Sharpe 0,86) | HOLDOUT A5 63 m (1,06); período anterior 1990–2005 (H2, 1,01, pero es la muestra de publicación); 8 índices extranjeros 1990–2026 (0,50; desde 2009 0,24 y sin superar al control); MidCap EMD (diferencia con el control 0,22 desde 2009, −0,22 desde 2019) | Sólo forward y TERMINAL (vigila) |
| Mismas reglas en otras clases (FX, metales, energía, bonos) | — | Medida: sin ventaja neta (F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES) | Nada que rescatar con estas reglas |
| Fin de mes en Tesoros | DESC+REP (FXF3, elegida entre 4) | Pre-muestra 2002–2004; su HOLDOUT A5 quedó contaminado por la medición de SHY sobre todos los meses | Forward |
| Motor V2/V3-T (proceso sobre primas en ETF) | DESC+REP por orígenes | HOLDOUT A5 51 m (0,84) | Forward; regeneración anual |
| SOM y Franklin (mañana de NQ/ES) | DESC 2006–2025 | Años limpios 2006–2011 (Franklin), EMD+RTY (SOM bruto +0,030, neto ≈ 0); HOLDOUT A5 ya abierto | Forward |
| Gaussian H4 (índices y oro) | DESC | REP sin potencia (0,06–0,07); 8 mercados no accionarios (bruto sí, neto no) | RTY/EMD reservados, ver §3 |

**Consecuencia para el generador:** volver a medir una prima de índices sobre historia de EE. UU. ya no agrega evidencia, la reconstruya
quien la reconstruya (Mini-Builder, generador viable o MetaSimu). Los mismos meses de calendario, en el mismo mercado, ya se leyeron para
ese mecanismo; un futuro distinto del mismo índice no es una muestra nueva. Lo que sí sigue valiendo con esa materia prima:
1. **Usarla como insumo de un proceso** (el motor elige entre primas conocidas en muchos activos) y confirmar el proceso, no cada regla.
   Es lo que hizo el MetaSimu V2, y por eso es el único generador con ventaja confirmada.
2. **Medir ejecución** (fricción, R por operación en micros, operaciones por mes) en datos vistos: eso no es evidencia de edge, pero decide
   el vehículo (por ejemplo, swaps de CFD que se comen a Carril 2).
3. **Confirmar con N nuevo:** forward mensual, TERMINAL desde el 2026-10-01 y mercados con muestras limpias (cripto, bonos AR).

## 3. Reglas de muchas operaciones a partir de bloques validados

Bloques con evidencia, por nivel del libro: Carril 2 (PROBABLE), motor V2 (PROBABLE), Tesoros fin de mes, NQ T+R, SOM+Franklin, RQ5 y
Pre-FOMC (POSIBLE), IBS a 1 h en ES/NQ/YM (calibra contra placebo en DESC; misma prima que Carril 2), fin de mes en su ventana (signo
correcto, sin potencia).

**Las combinaciones que suben las operaciones ya se midieron, y en todas la fricción o la falta de N independiente las frena:**
- **Más instrumentos con las mismas reglas.** Carril 2 en EMD, RTY y 8 índices extranjeros: transfiere el bruto, pero desde 2009 no supera
  al control. En FX, metales, energía y bonos no tiene ventaja neta. SOM en EMD+RTY: bruto +0,030, neto ≈ 0. Sumar YM/RTY/GC a la cartera
  intradía baja P(cobro) (F-MULTIACTIVO-INDICES-ORO-NO-DIVERSIFICA).
- **Umbrales más laxos para operar más.** Es una versión nueva de la regla y necesita datos limpios para confirmarse; en índices de
  EE. UU. sólo los da el forward (F-FRECUENCIA-PROP-R-POR-MES).
- **Canasta de pistas sin potencia en RTY/EMD** (ítem F y paso 4 de `auditoria_descartes_20261205/AUDITORIA.md`): **no se corre.** Potencia
  previa ≈ 0,3, combinando por Stouffer las z esperadas de sus piezas:
  - Franklin en días volátiles en YM+EMD+RTY: potencia 0,18–0,23 con 2.165 días (`mejora_sf_20261119/CONF.json`, ya declarado
    SIN_POTENCIA_PREVIA).
  - Gaussian H4: su REP tenía potencia 0,06–0,07; RTY y EMD agregan del orden del mismo N.
  - Víspera de feriado: unas 9 sesiones por año e instrumento.
  
  Gastar las únicas muestras limpias de RTY/EMD para estas pistas con potencia 0,3 viola K27. Quedan reservadas para cuando el efecto por
  operación sea mayor o haya una canasta con más N.
- **Lo que sí da muchas operaciones con evidencia** es la canasta de patas independientes, no una regla nueva:
  - VIAS §9, vía E: Carril 2 · CM4 + OFI · Macro RP · motor V2 · Pre-FOMC, Sharpe esperado 0,92 (P>0 0,98).
  - En prop intradía: NQ T+R, que decide el forward en ≈ 13–15 meses.
  
  Esas son hoy las canastas rentables con la mejor evidencia disponible, y el motor rentable es el V3-T regenerado cada año.

**Pistas de bloques rentables que quedan, en orden de información por mes:**
- NQ T+R (0,54/mes contando T y R; decide el forward).
- Carril 2 en micros CME (la pata de mayor P).
- IBS a 1 h en ES/NQ/YM: la misma prima, como ejecución intradía alternativa de Carril 2 para cuentas que cierran a las 16:45. **No es
  operable en Lucid**, porque la tenencia cruza la noche (F-LUCID-SIN-OVERNIGHT).
- Fin de mes en la ventana correcta: sin potencia, al forward como observación.

## 4. Qué hacer para maximizar el generador

1. **No construir otro selector.** Los tres procesos nuevos medidos (MetaSimu en futuros H1, Mini-Builder, generador viable) no superan a
   sus placebos. El que funciona es el MetaSimu sobre primas conocidas con topes (V3-T).
2. **Darle al V3-T más materia prima de prima conocida y fechada** (`fechas_publicacion.ANIO`) en clases donde todavía hay muestras
   limpias: los bonos y las tasas (curva, carry), y la cripto (CM4/OFI, ya PROBABLE). Medir cada ampliación como proceso con
   `tools/proceso_generador.py validar`, contra placebo y en DESC, antes de cualquier lectura limpia.
3. **Conectar por código** lo de §1 (estado de bloques en un JSON; libro que lea las muestras limpias de los RESULTADO.json), para que un
   bloque o proceso validado llegue a la foto del forward sin pasos a mano.
4. **Acelerar el N independiente**, que es el cuello de botella real: forward semanal (`docs/forward/FLUJO_SEMANAL.md`) y TERMINAL sellado.
   Ningún rediseño del generador reemplaza los meses nuevos.

Aporte al referente: deja escrito que el límite actual no es la materia prima vista, sino que sus muestras limpias históricas ya se
gastaron. Por eso la palanca del generador es alimentar el único proceso confirmado (MetaSimu V3-T) con primas fechadas de clases con datos
limpios, y acelerar el forward. Además evita gastar RTY/EMD en una canasta de pistas con potencia 0,3.
