# Auditoría de orden — EdgeLab (2026-12-24)

Estado: INFORME DE SUBAGENTE (2026-12-24). Insumo de `EXPLORACION.md`; propuestas sin aprobar.

Árbol: `motor/fichas-20261221` @ `ce32445a4`. Sólo lectura: no se cambió, cerró ni borró nada.
Etiquetas: **[V]** verificado con comando; **[S]** supuesto o criterio mío.

Método para ramas: el clon es superficial, así que `git cherry` y `merge-base` no sirven para ramas viejas. Usé `gh api .../compare/ce32445a4...<sha>` en las 169 ramas y comparé el blob de cada archivo cambiado contra el árbol de fichas (misma ruta, otra ruta, distinto, ausente). `compare` corta en 300 archivos; para 117, 118, 116, 80, 67 y `feat/research-ops-kaggle-control` comparé los árboles completos.

## 0. Lo intocable (secciones A y B de LO_QUE_YA_TENEMOS.md)

Conservar en su ruta actual. Ninguna acción de este informe las toca.

| Ventaja | Factor vigente | Evidencia |
|---|---|---|
| Núcleo 3P juntas (3,07; 16 meses; N_eff 2,71) | F-DIV-ORT-HOLDOUT-20261213 | `docs/research/holdout_a6_div_ort_20261213/RESULTADO.md:26` |
| TEMPORADA_INTL4 | F-TEMPORADA-INTL4-HOLDOUT-20261213 | `docs/research/holdout_a6_intl_m1_20261213/`, `pre2006_ibs_temporada_20261212/`, `internacional_moderno_ibs_temporada_20261212/CARTERA_PILARES_CONGELADA.json` |
| IBS YM/RTY y NQ | F-IBS-INDICES-TRANSFIERE-REP, F-IBS-EJECUCION-REAL, F-IBS-SESION-CME | `ideas_baratas_20261212/`, `ibs_ejecucion_real_20261215/`, `huecos_intradia_prop_20261215/` |
| CRIPTO_COMBO | F-CRIPTO-COMBO-HOLDOUT-A5, -AL-LIBRO, -HYRO-NO-APTA | `cripto_combo_holdout_a5_20261205/`, `cripto_prop_hyro_20261215/` |
| Carril 2 | F-CANASTA-CARRIL2-HOLDOUT-A5, F-CARRIL2-EMD-VIRGEN y otros | `carril2_*_20261127/`, `vias_rentabilidad_20261129/` |
| Primas, OFI, macro, PRE_FOMC, RQ5 | F-PRIMAS-CANASTA-HOLDOUT-A6, F-CRIPTO-OFI-HOLDOUT-A5-B, F-MACRO-RISK-PREMIA-HOLDOUT-A5-B, F-PRE-FOMC-HOLDOUT-A6, F-RQ5-HOLDOUT-NO-CONCLUYENTE | `primas_holdout_a6_20261209/`, `holdout_a5_nocme_20261127/`, `pre_fomc_holdout_a6_20261209/`, `rq5_regimen_20261119/` |
| IBS con límite a 0,25 U | F-IBS-RETROCESO-FILL-REAL, F-IBS-RETROCESO-EN-LUCID | `ibs_retroceso_{ejecucion,cuenta_lucid,cuentas,traslado}_20261219/` |
| ORB NQ con contexto | F-ORB-CONTEXTO-NQ-REP-AL-BORDE | `orb_contexto_nq_rep_20261223/`, `contexto_orb_placebo_20261223/`, `orb_rentable_20261224/` |
| PÁNICO | F-PANICO-CAIDA-MAS-MIEDO-SESION, -INTENSIDAD-VIX, -SE-GANA-DE-NOCHE | `libro_de_razones_20261223/`, `v_orb_panico_20261223/` |
| Noche arriba/día abajo | F-NOCHE-ARRIBA-DIA-ABAJO | `swing_y_canastas_20261223/` |
| V con contexto | F-V-CONTEXTO-INDICES-18-ANOS | `modulos_otros_mercados_20261223/` |
| SKEW25/PCR30, prima NQ, Fed, ID08 | F-SPY-SKEW25-PCR30-SESION, F-PRIMA-NASDAQ-SESION, F-FED-MINUTES-TESTIMONY-INTRADIA, F-ESTRES-CBOE-ID08-ID10 | `spy_gex_local_20261221/`, `prima_nasdaq_canasta_20261221/`, `descubrimiento_flujos_oro_volsurface_20261221/`, `s2i_neon_{fed_opciones,carril2}/`, `externo_antigravity_20261220/` |
| Cripto 4H/8H y FC84 | F-S2I-NEON-CRIPTO-HYRO-4H8H, F-CRIPTO-FC84 | `s2i_neon_cripto/`, `opus_cripto_20261222/`, `opus_verificacion_1_20261222/` |
| FX fin de mes, Europa en horas de EE. UU. | F-FIX-FIN-DE-MES-FX-IDA-Y-VUELTA, F-S2I-NEON-TEMPORADA-EU2-US-HOURS | `cien_ideas_20261222/`, `s2i_neon_temporada/` |
| T+R+Z | F-CARTERA-TRZ-MAS-REGLAS-PROPIAS, F-FTMO-US100-TRZ-RIESGO-FIJO | `cartera_conjunta_20261223/`, `ftmo_us100_trz_20261223/`, `docs/cartera/IDENTIDAD_TRZ.md` |

También intocables: `edgelab/`, `edgelab/live_swing/`, `tools/boleta_diaria_nucleo3p.py`, `docs/research/{FACTORES,TRIAL_REGISTRY_GLOBAL,HOLDOUT_VENTANAS,LINAJES}.jsonl`, `config/integridad/sellos.json` y todo `PREREGISTRO*`. La evidencia de los factores existe en disco: 0 rutas rotas en 622 filas [V].

### Dónde un agente nuevo NO encuentra estas ventajas [V, por búsqueda de texto]

1. **`docs/cartera/EDGES_PROBABLES.md` está atrasado.** Sale de `config/cartera/edges_probables.json` y `LIBRO_EVIDENCIA.json`; el último commit de esos dos es del 2026-12-14. Refleja bien la parte swing de A (3P, Carril 2, primas, OFI, PRE_FOMC, macro, IBS_NQ, cripto V3, RQ5). **Faltan de A:** IBS con límite 0,25 U y ORB con contexto. **Falta casi toda B:** PÁNICO, Noche/Día, V con contexto, SKEW25, cripto 4H/8H, FC84. T+R+Z sólo aparece como `NQ_TR`.
2. **`IBS retroceso 0,25 U` es el caso más grave.** Su factor dice «pata intradía principal de la cuenta prop», pero no figura en CLAUDE.md, ESTADO_VIVO, EDGES_PROBABLES, los relevos, FRENTES ni el panorama.
3. **`docs/ESTADO_VIVO.md` muestra 6 de 131 pistas** (`edgelab/research/contexto_vivo.py:202`, corte `[:6]` por fecha) e `inicio` muestra 5 (`edgelab/cli_workflow.py:97`). No aparecen FC84, SKEW25, 4H/8H ni retroceso. Lo que se ve depende de la fecha, no del valor.
4. **`docs/research/CONTEXTO_PARA_PROPONER.md` está vencido y nada lo regenera:** es del 2026-12-20, dice 154 NO_REPETIR (hoy 208) y no nombra PÁNICO, Noche/Día, FC84, SKEW25 ni ORB con contexto. `config/indices.json` no incluye su generador. README lo recomienda para proponer ideas.
5. **CLAUDE.md** sólo nombra el Núcleo 3P. Dice «Confirmado» con Sharpe 3,07 sin aclarar 16 meses y patas elegidas después de ver ese tramo. Convive con «0 edges promovidos» en ESTADO_VIVO; el relevo pide no llamar «confirmado» a lo explorado.
6. **CRIPTO_COMBO en HyroTrader:** un factor dice «no apta» y otro posterior dice que 4H/8H lo resuelve **sólo en DESC**. Ambos siguen vigentes, sin enlace entre ellos.

**Remedio:** una tabla fija «Ventajas y pistas principales», de unas 25 filas (nivel, número, evidencia, siguiente paso, REP gastada o no), dentro de EDGES_PROBABLES y generada desde una lista corta de ids en `config/cartera/`. ESTADO_VIVO y CLAUDE.md la enlazan.

## 1. Ramas y PR

169 ramas [V]: **120 contenidas** en fichas, 48 con commits propios y 1 sin ancestro común (`autopilot/state`). 44 PR abiertos. `main` está contenida en foundation (199 commits atrás) y foundation en fichas (98 atrás): las dos avanzan sin conflicto.

`archive/ramas_20261014/` (65 carpetas) ya guardó los archivos que no estaban en foundation al 2026-10-14. Por eso la mayoría de los PR viejos no aporta nada nuevo.

| Clase | PR | Motivo |
|---|---|---|
| **INTEGRAR** | **239** | Tronco real. Mergeable. CI en la última consulta: todo verde salvo una de las dos corridas de `pytest research`, todavía en curso (la otra pasó) |
| | **235** | 1 documento, mergeable, 0 de 35 líneas presentes. Contiene un criterio que Nico fijó el 2026-12-12 («un edge no tiene que haber funcionado siempre»). Es un borrador |
| | **227** | Mergeable; suma EMD al registrador NT8, pedido por Nico; no está en fichas (`INSTRUMENTOS` no lo incluye). Con prueba. Toca datos sellados: revisar |
| | **119** | 6 documentos ausentes: diseño del agente espiral, 4 dossiers y un plan. Mergeable. Entrar como HISTÓRICO |
| | **125** | Conflicto. Corrige `git` como root en `deploy/debian/{install,update}.sh`; ambos siguen usando `git` directo. Portar a mano |
| **CERRAR: contenidos** | 43, 48, 56 | `ahead_by = 0` |
| **CERRAR: archivados** | 107, 108, 110, 111, 9, 19, 27, 33, 41, 58 | Todos sus blobs están en `archive/ramas_20261014/` |
| | 109, 112, 113, 114, 115, 116 | Ídem salvo 1 a 3 `.log` de pruebas |
| | 21, 54, 118 | Lo no archivado son índices, un `__init__` o versiones posteriores ya integradas |
| **CERRAR: superados** | 46, 49, 52, 57, 65, 66, 67, 68, 80, 22, 24, 32 | Archivos nuevos presentes o archivados; quedan versiones distintas de archivos que fichas ya tiene. 65, 66, 67, 68 y 80 tienen conflicto. 68: 400/405 y 92/106 líneas ya presentes. 22 y 24: falta `specs/bt2a_gate1_nq_all5_sessions_2026-08-27.json` |
| **DUDA** | **117** | 26 archivos ausentes: CSV de resultados (`docs/research/ops/MNQ_*`, `MULTIASSET_*`, `GC_FOCUSED_*`, `gc-pressure-progress/analysis/*`), `DEBIAN_AGENT_HANDOFF.md` y un script. Rescatar a `archive/` y cerrar |
| | **34** | Paridad HFT V2 (38 campos): 11 archivos difieren, incluido `nt8/HFTZonesNQPureV4_V2.cs` (31/67). El triage del 22-sep pedía rescatarlo |
| | **81** | Lector de ventana con gate: `tools/run_funnel_arrays.py` 1/48. Conflicto |
| | **8** | Reescribe G2 (`g2_decision.py`, 344 líneas; 15 presentes). `DECISIONES_P35_P37_P10_2026-08-15.md` adoptó «NINGUNA». Cerrar citando eso |
| | **17** | Almacén de coordenadas: nuevos archivados; `edgelab/bridge/identity.py` difiere (3/84) |

Suma: 5 + 3 + 19 + 12 + 5 = 44.

Ramas sin PR y no contenidas:

| Rama | Clase | Motivo |
|---|---|---|
| `feat/ideas-web-neon-20261222` | INTEGRAR | 2 documentos nuevos; regenerar los índices en vez de mezclarlos |
| `feat/research-ops-kaggle-control` | DUDA | Únicos: `tools/research_ops/kaggle_runs.py`, su prueba y `KAGGLE_RUN_CONTROL.md` |
| `claude/vibrant-clarke-s9z6e2` | CONSERVAR | 55 archivos de `viz/video_edgelab/`; rama de la copia principal |
| `autopilot/state` | CONSERVAR | Estado del Debian; huérfana a propósito |
| `gemini/familias-20261103` | CERRAR | La revisión `1075cf251` del mismo día corrigió esas familias |
| `feat/ym-density-corridor-discovery-20260921` | CERRAR | 52 de 53 archivos archivados |
| `research/avolcluster-nq-microticks-v1-20260828` | CERRAR | 70 archivados; faltan 2 specs |
| `preserve/f0b-local-divergente-2026-08-04`, `backup/foundation-f0b-local` | CERRAR | Sólo un README viejo; las dos parecen el mismo respaldo [S] |

Cerrar un PR no borra su rama ni sus commits. No propongo borrar ramas ahora.

## 2. Documentos de entrada

Contradicciones [V]:

- **PR 239:** `FRENTES_20261221.md` dice «cerrar el PR 239»; `RELEVO_20261221.md` dice fusionarlo. Seguir FRENTES descartaría 98 commits de la vista.
- **FRENTES propone gastar REP en IBS con GIRO** (paso 2). Esa lectura ya se gastó y no se sostuvo (`F-IBS-GIRO-REP-NO-MEJORA`). `inicio` manda a leer FRENTES (`edgelab/cli_workflow.py:100`).
- **Tres «puntos de entrada» vigentes:** RELEVO_20261221 (reemplazado por el del 24, sigue «VIGENTE»), RELEVO_20261224 y FRENTES. DESDE_DONDE_20261205 también dice «mapa único de arranque».
- **Rama viva:** CLAUDE.md y CURRENT dicen foundation; el trabajo está en fichas. Se resuelve al fusionar 239.
- **CLAUDE.md no enlaza el relevo ni el panorama.** `docs/README.md` dice empezar por CURRENT; `README.md`, por CLAUDE.md.
- **ESTADO_PRODUCCION:** generado y «al día», pero su fuente es del 2026-11-25; el saldo tiene 29 días y vence a los 3 (`estado_produccion.py --check`).
- **ESTADO_Y_PENDIENTES:** corte 2026-10-10, «133 ramas y 27 PR». CLAUDE.md lo enlaza como «Estado y pendientes».
- 29 documentos fuera de `docs/research` dicen «Estado: VIGENTE», más 289 dentro.

AGENTS.md, CLAUDE.md y GEMINI.md son idénticos y se generan de `config/instrucciones_agentes.md`: se edita la fuente.

**Conjunto mínimo propuesto**

| Orden | Documento | Manda sobre |
|---|---|---|
| 1 | `CLAUDE.md` (fuente `config/instrucciones_agentes.md`) | Reglas y flujo |
| 2 | `docs/ESTADO_VIVO.md` | Estado del sistema |
| 3 | `docs/cartera/EDGES_PROBABLES.md` ampliado | Qué ventajas hay y en qué nivel |
| 4 | Último `docs/RELEVO_*.md` | Qué se hace ahora y permisos |
| 5 | `docs/research/FACTORES.jsonl` | Verdad de cada hallazgo; gana ante cualquier texto |

NORTH_STAR y las enmiendas mandan sobre todos en validez.

Marcar HISTÓRICO en la cabecera, sin mover: RELEVO_20261221, FRENTES_20261221, DESDE_DONDE_20261205, CONTEXTO_SESION_CODEX, CARTERA_VIVA, ESTADO_Y_PENDIENTES, PENDIENTES_DE_NICO_20261014, PLAN.md, AUDITOR_START_HERE, NOTION_ACCOUNT_HANDOFF_20260919, START_HERE, BRANCH_REGISTRY_*, OPEN_IDEAS_INDEX, ESTRATEGIAS_CANDIDATAS. PLAN, START_HERE y ESTADO_Y_PENDIENTES están citados por pruebas: agregar una línea, no reescribir. CURRENT queda como bitácora de cierres; la escribe `cerrar`.

## 3. Peso, `tools/` y `docs/research`

**Peso [V]:** 38.072 archivos, 3,71 GB en el árbol. Comprimido en git: 1,78 GB.

| Carpeta | Archivos | En disco | En git |
|---|---:|---:|---:|
| **`sqx/fabrica/motor_builder`** | 16.802 | 1,9 GB | **0,95 GB (53 %)** |
| `docs/research` | 7.589 | 0,81 GB | 0,49 GB |
| `archive` | 2.520 | 0,22 GB | 0,14 GB |
| `sqx/fabrica/builder_v2_valid` | — | 0,11 GB | 0,05 GB |
| `artifacts` | 1.679 | 0,10 GB | 0,05 GB |
| `data` | 30 | 0,12 GB | 0,03 GB |
| `tools` | 1.179 | 0,02 GB | 0,004 GB |

- **`motor_builder`** respalda una campaña cerrada: `F-MOTOR-BUILDER-REP-FX`, NO_REPETIR, p 0,55. No sostiene nada de A ni B. Lo lee `tools/evaluar_motor_builder.py:41`; su prueba unitaria importa el módulo y no encontré que lea esos datos.
  - Paso sin riesgo: clonado parcial con `sparse-checkout` que excluya `sqx/fabrica`.
  - Paso posterior: copiarlo a un release o a almacenamiento privado con manifiesto sha256 y sacarlo del árbol. Achica los clones superficiales, no la historia. No reescribir historia: los pre-registros citan commits.
- **Duplicados:** 729 grupos, 48 MB en total. Git guarda una sola copia de cada blob, así que borrarlos casi no baja el repo. `s2i_neon_*/kaggle_out` (6,7 MB) está enlazado y `s2i_neon_ibs/analyze_results.py:8` lo lee: **no tocar**.
- **`tools/`:** 972 scripts `.py` en la raíz. 141 fechados con tope 141 (`MAX_TOOLS_RAIZ_FECHADOS`): **el próximo script fechado en la raíz rompe la prueba**.
  - 348 tienen su hash citado (80 de los fechados); 271 aparecen en pruebas y otros 264 en código.
  - 212 no tienen referencia en pruebas, código ni configuración, ni hash citado; de ellos 29 son fechados. Al menos uno (`bonos_masella_grabar`) lo cita FACTORES. Lista: `agentes/free.json`.
  - Pesan 4 MB en git. **Mover en masa no conviene:** mucho riesgo, casi ningún beneficio. Mejor una columna «vigente / campaña cerrada» en `docs/HERRAMIENTAS.md`.
- **Regla existente:** `docs/README.md` prohíbe mover o renombrar porque las citas son ruta más hash. El orden se hace con estados e índices.
- **Raíz:** dos archivos `*_ExportBlock-*`, `test.py`, `indicadores_nt8_revisados_2026-07-25 (1)/`, `patches*/`. Es sólo estética; prioridad baja.

**Riesgo aparte: el repo es público [V].**
- `corpus/ssrn` tiene textos normalizados de terceros. Si eso viola derechos no lo verifiqué [S].

Pasar el repo a privado corta la exposición nueva; no borra copias ya hechas.

## 4. Registros

- **FACTORES.jsonl está sano [V]:** 622 filas, 0 mal formadas, 0 ids repetidos, 0 `reemplaza` colgantes, 0 evidencias inexistentes. Vigentes: 551 (131 PISTA_VIVA, 208 NO_REPETIR, 96 PALANCA, 79 EN_SEGUIMIENTO, 24 SIN_FACTOR, 13 PROPUESTO_META). Las 4 filas viejas con estado inválido `MEDIDO` ya están reemplazadas. 12 pruebas de factores e higiene pasan.
- **TRIAL_REGISTRY_GLOBAL.jsonl:** 998 filas, cadena de hash íntegra. Un `campaign_id` repetido con familias distintas (`ghost_edgeexp_mnq_20261003`), legítimo.
- **EVALUABLES.jsonl:** 13 campañas repetidas; en 4 la cifra de evaluables difiere. No reescribir; conviene documentar cuál vale.
- **Pistas envejecidas [S]:** 59 de las 131 son de noviembre. Las canastas de FundedSync (`F-CANASTA-TZR`, `-T-R-ZBANDA-PROP`, `-T-R-Z-RQ5-DIVERSIFICA`) siguen «vivas» junto a la T+R+Z actual; `F-CANASTA-TZR` todavía apunta a la cartera v2, retirada. Falta `reemplaza`.
- **`F-PRIMA-NASDAQ-SESION` y `F-S2I-NEON-CARRIL2-ID08-Y-CIERRES`** no mencionan evidencia posterior: ID33 rebajó la primera, y la segunda propone un paquete REP con IBS cuya variante GIRO ya falló.
- **Campañas abiertas según `inicio`:** 5. Tres son seguimientos reales. `fabrica_sqx_20261130` está cerrada de hecho por `F-SQX-FABRICA-IGUAL-A-SU-CONTROL` (reales 1,3 % contra controles 1,7 %). `orb_v2_multiclase_20261201` está registrada (8 + 8 pruebas), sin resultado: correr o descartar.
- 28 carpetas con PREREGISTRO y sin RESULTADO, EXPLORACION ni similar. Varias son seguimientos o tienen el cierre en otra carpeta; no revisé una por una.

## 5. Acciones, por beneficio y riesgo

| # | Acción | Archivos | Riesgo | Reversible | Permiso de Nico |
|---|---|---|---|---|---|
| 1 | Esperar la última corrida de CI, correr `tools/cierre.py`, fusionar PR 239 en foundation y avanzar `main` | — | Bajo | Sí, con revert | **Sí** (el relevo del 21 dice que autorizó integrar; confirmarlo) |
| 3 | Hacer visibles A y B: tabla fija en EDGES_PROBABLES, enlazada desde ESTADO_VIVO y CLAUDE.md | `config/cartera/edges_probables.json` o lista nueva, `tools/edges_probables.py`, `edgelab/research/contexto_vivo.py:202`, `config/instrucciones_agentes.md` | Bajo | Sí | No para la tabla; sí si cambia nivel o tamaño |
| 4 | Corregir el arranque: `inicio` apunta al último RELEVO; FRENTES, RELEVO_20261221 y los de §2 pasan a HISTÓRICO; matizar «Confirmado» en CLAUDE.md | `edgelab/cli_workflow.py:100`, cabeceras, `config/instrucciones_agentes.md` | Bajo | Sí | No |
| 5 | Regenerar CONTEXTO_PARA_PROPONER e incluirlo en los generadores | `config/indices.json`, `docs/research/CONTEXTO_PARA_PROPONER.md` | Bajo | Sí | No |
| 6 | Cerrar 34 PR (3 contenidos, 19 archivados, 12 superados) con un comentario que diga dónde quedó el contenido; no borrar ramas | §1 | Bajo | Sí, se reabren | **Sí** |
| 7 | Rescatar lo no absorbido: 235, 227, 119, portar 125, ideas-web-neon; 26 archivos de 117 y 2 specs BT2A a `archive/` | §1 | Bajo; 227 y 125 tocan operación | Sí | **Sí** para fusionar |
| 8 | Aliviar el repo: documentar `sparse-checkout` sin `sqx/fabrica`; después mover `motor_builder` afuera con manifiesto sha256 | `sqx/fabrica/motor_builder/`, `tools/evaluar_motor_builder.py` | Primer paso nulo; segundo medio | Primer paso sí; segundo, desde la historia | Primer paso no; segundo **sí** |
| 9 | Registros: cerrar `fabrica_sqx_20261130`; correr o descartar `orb_v2_multiclase_20261201`; agregar filas con `reemplaza` para las canastas viejas | `docs/research/FACTORES.jsonl` (sólo agregar) | Bajo | Con fila nueva | No, salvo descartar ORB v2 |
| 10 | Decidir 34, 81, 8, 17 y `research-ops-kaggle-control` | §1 | Medio | Sí | **Sí** |

**No hacer:** mover o borrar scripts de `tools/` en masa, tocar `kaggle_out/`, reescribir historia de git, renombrar carpetas de `docs/research`, subir el tope de 141 sin decisión.

## 6. Límites

- En archivos distintos medí líneas agregadas presentes, no equivalencia funcional. Un PR «superado» puede tener una idea suelta no portada.
- Las referencias a scripts se buscaron por nombre y por prefijo de hash de 12 caracteres; un uso manual o externo (tareas de Windows, Debian) no se ve.
- No corrí la suite completa ni abrí datos de mercado.
