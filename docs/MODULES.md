# Mapa de modulos de EdgeLab

> Generado por `tools/check_modules.py --write` desde `config/modules.json`. **No editar a mano**: cambia el registro y regenera.

Capas (una dependencia nunca apunta a una capa superior):

- **0** — Fuentes externas y captura
- **1** — Configuracion, instrumentos y sesiones
- **2** — Datos y custodia
- **3** — Indicadores y kernels
- **4** — Contexto, estadistica y busqueda
- **5** — Ejecucion y validacion
- **6** — Memoria y gobernanza
- **7** — Operacion e interfaces

## Modulos

| Capa | Id | Modulo | Estado | Funcion | Depende de | Doc | Tests |
|---|---|---|---|---|---|---|---|
| 0 | `nt8-capture` | Captura NT8 | core | Indicadores y AddOns C# que exportan ticks, barras, zonas y L2 desde NinjaTrader 8; lectores de exports. | - | `docs/nt8_bridge.md` | `tests/data` |
| 1 | `config-core` | Configuracion e instrumentos | core | Rutas portables, especificaciones de contrato (tick, valor, comisiones) y configuracion unica. Punto unico de verdad para parametros de instrumento. | - | `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md` | `tests/foundation` |
| 1 | `sessions` | Sesiones y regimenes | core | Ventanas intradia, matrices de sesion y estado de regimen causal. | config-core | `docs/research/cme_equity_index_calendar_20260902` | `tests/data` |
| 2 | `data-catalog` | Catálogo de datos (escaneo y construcción) | experimental | Escanea los datasets de Kaggle/locales y construye el catálogo y el resolver de sesiones aprobadas. | data-custody | `docs/data_catalog/README.md` | **sin tests** |
| 2 | `data-custody` | Datos y custodia | core | Contratos continuos, regimen de contrato, calendario CME, compuertas de sesion y de datos de research (fail-closed), identidad de eventos, L2. | config-core, sessions, nt8-capture | `docs/nt8_bridge.md` | `tests/data` |
| 2 | `kaggle-custody` | Custodia y ejecucion en Kaggle | core | Identidad, integridad, inventario, sellado y lectura en streaming de datasets Kaggle; publicacion y etiquetado del espacio. | config-core | `docs/infra/KAGGLE_BORRADO_CANDIDATOS_20261014.md` | `tests/data` |
| 2 | `liquid-release` | Release liquida de ticks | core | Construye, verifica, audita y publica la release canonica liquid_tick_v1: un contrato liquido por sesion, doble reloj, sin holdout, con manifiesto y SHA-256. Lector con preflight de ambos relojes. Incluye el auditor independiente de contenido (originado en el agente de Notion, commit 5aac8bb3) que corre dentro de Kaggle y emite un recibo agregado. | data-custody, sessions, kaggle-custody | `docs/infra/LIQUID_RELEASE_20261014.md` | `tests/data`, `tests/test_liquid_release_payload_audit.py`, `tests/test_daily_data_health.py` |
| 2 | `research-data-gate` | Compuerta de datos de research (linea main) | core | Compuerta opt-in fail-closed para lectores de datos de research y guard de acceso Kaggle; los lectores legacy aun no estan cableados. Traído de main el 2026-10-14. | data-custody | `docs/research/INVENTARIO_LINEA_MAIN_20261014.md` | **sin tests** |
| 3 | `bridge-kernels` | Barras, footprint e indicadores (paridad con NT8) | core | Construye barras y footprint canonicos, kernels de indicadores en Python y verifica paridad contra los oraculos de NT8. | data-custody, sessions | `docs/nt8_indicator_parity_contract.md` | `tests/bridge` |
| 4 | `banco-eventos` | Banco de eventos | experimental | Estructura central para probar muchos experimentos sobre una tabla de eventos: especificación JSON, partición honesta A/B por semanas, exploración libre en A (celdas de 1 y 2 rasgos y modelo aditivo), k hipótesis congeladas y probadas en B con BH, calibración contra permutaciones, libro de usos de B y recomendaciones. | research, funnel, holdout | `docs/research/BANCO_DE_EVENTOS.md` | `tests/research/test_banco_eventos.py` |
| 4 | `cadena-de-corrida` | Cadena estándar de una corrida (tablas de eventos) | experimental | Motor único de ejecuciones tick a tick calibrado, contrato de familia como tabla de eventos, kernel genérico, preflight completo, lanzador/traída, análisis exploratorio con nulo de la búsqueda, congelado con hash, confirmación única, holdout exploratorio, curva de capital, antecedentes y presupuesto de datos, cierre. | research, funnel, holdout | `docs/research/CADENA_DE_CORRIDA.md` | `tests/research/test_ejecucion.py`, `tests/research/test_tablas.py`, `tests/test_dependencias_lock.py`, `tests/test_parametros_por_defecto.py` |
| 4 | `calendario-fomc` | Calendario FOMC unico | experimental | Fuente unica de los anuncios programados del FOMC con su hora de Nueva York; corrige las columnas FOMC del calendario de eventos (K73). | - | `config/errores_afectados.json` | `tests/test_calendario_fomc.py` |
| 4 | `context` | Contexto causal | experimental | Constructores de contexto target-free (HMM, compuerta L2) para condicionar mediciones. | bridge-kernels, data-custody | `docs/research/PROTOCOLO_CONTEXTOS_L2_NQ_20260928.md` | `tests/research` |
| 4 | `costos` | Costos de ejecucion canonicos y ventanas de noticias | experimental | Fuente unica de spread, comision y slippage por instrumento y escenario G3; falla cerrado si falta un componente medido (no transporta costos entre instrumentos). Calendario USD de alto impacto (minuto exacto en UTC, una fuente por fila) y filtro de operaciones que cruzan una ventana de noticia (regla de props y friccion; por defecto +-1 min, LucidDaily). | - | `docs/research/auditoria_embudo_20261022/AUDITORIA_EMBUDO_A_FONDO_20261022.md` | `tests/test_costos_canonicos.py`, `tests/test_noticias.py` |
| 4 | `discovery` | Descubrimiento por familias (escaneo con nulo de máximo) | experimental | Barrido de familias de features con nulo de máximo por sesión (CPU/GPU), réplica cronológica D0/D1 y D2 sellado. | stats, funnel | `edgelab/discovery/README.md` | `tests/test_discovery.py` |
| 4 | `equivalence` | Equivalencia CFD/spot contra futuros | experimental | Mide la equivalencia entre proxies (Dukascopy) y futuros CME para usarlos como complemento de potencia. | data-custody | `edgelab/equivalence/README.md` | `tests/test_equivalence.py` |
| 4 | `external-models` | Modelos externos | experimental | Features de modelos preentrenados (Kronos y sucesores) con causalidad y almacen point-in-time. | data-custody | `docs/external_model_contract.md` | `tests/external` |
| 4 | `fabrica-bloques` | Registro de bloques y fábrica STOP (SQX + AlgoCloud) | experimental | Registro transversal único de bloques validados/candidatos/rechazados (SQX, AlgoCloud, Mini-Builder, MetaSimu) y motor STOP intrabarra K28/K40 con selector por estabilidad temporal. | config-core | `docs/research/motor_builder_20261204/ANATOMIA_SQX_ALGOCLOUD_Y_BLUEPRINT_V3.md` | `tests/research/test_conexion_fabrica_20261205.py`, `tests/research/test_cripto_oi_posicionamiento.py`, `tests/research/test_cripto_builder_flujo.py`, `tests/research/test_cripto_simulador_y_builder_v2.py`, `tests/research/test_cripto_ejecucion_intradia.py`, `tests/research/test_cripto_builder_4h.py`, `tests/research/test_cripto_fase_a_b_c.py`, `tests/research/test_evaluar_motor_builder.py`, `tests/research/test_fx_stop_usdjpy_desc.py`, `tests/research/test_algocloud_scores_cripto.py`, `tests/research/test_cripto_builder_v3.py`, `tests/research/test_cripto_hibrido_v31d_v24h.py`, `tests/research/test_motor_prop_retiros.py`, `tests/research/test_motor_swing_prop.py`, `tests/research/test_fabrica_primas_prop.py`, `tests/research/test_fabrica_primas_prop_v2.py`, `tests/research/test_fabrica_primas_prop_v3.py`, `tests/research/test_fabrica_frecuente_prop_v4.py`, `tests/research/test_motor_timing_desmediado_v5.py`, `tests/research/test_simulador_unificado_prop.py` |
| 4 | `fichas` | Motor de fichas | experimental | Una campana intradia es una ficha (senal, mercados, ventana, entrada, stop): el motor arma las operaciones, las mide en DESC con placebo y registra la huella; las senales diarias se definen una sola vez. | calendario-fomc | `edgelab/sdk/fichas.py` | `tests/test_fichas.py`, `tests/test_disparadores.py`, `tests/test_filtros.py`, `tests/test_piezas.py`, `tests/test_variantes.py` |
| 4 | `funnel` | Funnel exploratorio CPU (linea main) | experimental | Screening exploratorio de CPU con separacion de etapas D0/D1; paridad GPU pendiente. Traído de main el 2026-10-14 (PR #63-#106, linea AVZVOL). Desde 2026-10-22: escalera de decision (tamiz FDR, replica LORD++, economico, potencia del holdout) y monitor secuencial con e-procesos; kernel v2. | stats | `docs/research/INVENTARIO_LINEA_MAIN_20261014.md` | `tests/test_funnel.py`, `tests/test_funnel_isolation.py`, `tests/test_funnel_multiplicity.py`, `tests/test_funnel_stage_integration.py`, `tests/test_funnel_escalera.py` |
| 4 | `generador-prior-asignador` | Asignador de presupuesto de pruebas del generador | experimental | Antes de gastar una prueba decide CORRER, SUBIR_N, BAJA_PRIOR o COSTO_ALTO por candidata con tasa base de la fuente, potencia medida antes, FDR de una confirmación y costo por evento contra bruto esperado; mide la concentración de la cartera. Triage barato antes de probar: puntaje de señales declaradas (mecanismo, prima, búsqueda, intradía, complejidad, antecedentes) y efecto achicado por publicación. Cartera de ventajas débiles sin confirmación: posterior por valor esperado neto con prior por tipo, Kelly fraccional por incertidumbre, filtro de correlación y freno de futilidad por celda en el forward. Uso: las candidatas sin potencia (SUBIR_N, BAJA_PRIOR) se miden igual y van a la cartera con π del asignador; cada celda lleva el freno congelado en el forward. | config-core | `docs/research/generador_ronda2_20261211/RONDA2.md` | `tests/generador_prior/test_presupuesto.py`, `tests/generador_prior/test_concentracion.py`, `tests/generador_prior/test_triage.py`, `tests/generador_prior/test_cartera_debil.py`, `tests/generador_prior/test_cartera_debil_uso.py` |
| 4 | `generador-transferencia` | Generador por transferencia | experimental | Aplica mecanismos del libro (config/cartera/edges_probables.json) con regla congelada a los futuros donde nunca se midieron; mide cada mecanismo por su canasta de transferencia (por fecha de evento), el N efectivo que agrega y una contracción bayes empírica mercado → clase → mecanismo. Sólo sesiones DESC de A5. | research, holdout, costos, metasimu | `docs/research/transferencia_generador_20261211/PREREGISTRO.md` | `tests/generador_prior/test_transferir.py` |
| 4 | `gex` | GEX (exposicion gamma) | experimental | Reconstruccion diaria de niveles de gamma para condicionar regimenes. | data-custody | `docs/research/GEX_FUENTES_Y_GATES_2026-08-13.md` | **sin tests** |
| 4 | `holdout` | Frontera unica del holdout | experimental | Fuente unica de la frontera del holdout (sesion CME del 2026-10-01, todos los activos y L2; HOLDOUT-A4) y del corte fisico de los datasets viejos. | - | `docs/incidents/AMENDMENT_HOLDOUT-A4_2026-10-22.md` | `tests/test_holdout_unico.py` |
| 4 | `metasimu` | Meta-simulador histórico de EdgeLab | experimental | Simula EdgeLab en orígenes 2012-2024: universo multi-activo, catálogo de reglas fechado, motor causal vectorizado, máquina del tiempo (protocolos P1-P5, ejes de N) y nulo de desplazamiento circular para separar timing de exposición. | config-core, fabrica-bloques | `docs/research/metasimu_edgelab_20261128/ARQUITECTURA_MODULOS.md` | `tests/research/test_metasimu.py`, `tests/research/test_metasimu_nulo_timing.py`, `tests/research/test_metasimu_v2.py`, `tests/research/test_confianza_v3.py`, `tests/research/test_roll_nt8.py`, `tests/research/test_conexion_fabrica_20261205.py` |
| 4 | `research` | Embudo de investigacion | core | Campanas de medicion pre-registradas: nulos, geometria de zonas, embudos por familia, costos, potencia. Produce actas; no promueve edges por si mismo. | data-custody, bridge-kernels, stats, context | `docs/research_funnel_playbook.md` | `tests/research` |
| 4 | `stats` | Estadistica de validacion | core | Bootstrap estacionario, estimand por cluster/sesion, efecto minimo detectable y primitivos de auditoria estadistica (DSR, MCPT, PBO). | - | `docs/edge_validation_contract.md` | `tests/stats` |
| 5 | `cartera` | Cartera viva (centro de EdgeLab) | core | Mantiene las canastas al día con el régimen todos los días: seguimiento forward con e-procesos, retiros inmediatos, régimen de mañana, afinidad por régimen, contratos por cuenta (prop firms, Axi, propio), cola de investigación con plazos y plan del día con modo seguro. | research, funnel, propfirm | `docs/CARTERA_VIVA.md` | `tests/research/test_cartera_viva.py` |
| 5 | `execution-engine` | Motor de ejecucion tick | core | Motor compartido de fills a nivel tick (entrada al tick siguiente, ask/bid, TP con trade-through, costos). Se escribe una vez; las estrategias solo emiten senales. | config-core | `CONTRATO_LLM.md` | `tests/foundation` |
| 5 | `propfirm` | Prop firms y costos de cuenta | experimental | Reglas de props como datos, simulador del ciclo evaluacion-fondeo-retiro y esperanza matematica; referencia de comisiones. | config-core, execution-engine | `docs/research/REFERENCIA_COSTOS_PROPS_BROKERS_20261014.md` | `tests/propfirm` |
| 5 | `validation` | Validacion de estrategias | core | Arnes de auditoria: prefix_check (sin lookahead), mirror_check (simetria), MCPT, PBO, SPA y walk-forward sobre senales puras. | execution-engine, stats | `docs/edge_validation_contract.md` | `tests/foundation` |
| 6 | `component-registry` | Registro de componentes (linea main) | legacy | Catalogo previo de 17 componentes con chequeo de navegacion offline (PASS_NAVIGATION_ONLY). Lo supera config/modules.json como registro canonico; se conserva por sus pruebas de navegacion. | - | `docs/research/INVENTARIO_LINEA_MAIN_20261014.md` | **sin tests** |
| 6 | `edge-brain` | Memoria de investigacion (Edge Brain) | experimental | Hipocampo, ledger de resultados, invalidaciones, elegibilidad, cobertura y memoria de episodios: evita repetir lo muerto y conserva el linaje. | research | `docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md` | `tests` |
| 6 | `edge-factory` | Fabrica de hipotesis | experimental | Orquestador y esquemas para generar y registrar hipotesis con justificacion economica y condicion de refutacion. | edge-brain, config-core | `docs/HIPOTESIS_PENDIENTES.md` | `tests` |
| 6 | `edgelab-cripto-id17` | Campaña confirmatoria ID17 (cripto vol ratio XS) | experimental | Evalúa la regla congelada ID17 = log(qvol_7d/qvol_30d)*sign(ret_7d) dollar-neutral >= $50M/d en DESC y una lectura única en REP reservada en LibroLord. | research, edgelab-sdk | `docs/research/cripto_id17_vol_ratio_20261220/PREREGISTRO.md` | `tests/research/test_cripto_id17_vol_ratio.py` |
| 6 | `edgelab-encaje-ideas` | Encaje con las necesidades de Nico y contexto para proponer ideas | experimental | Antes de diseñar: compara cuenta, operaciones por mes, operaciones en REP y bruto necesario contra config/necesidades.json; exige la línea «Encaje:» en los pre-registros y arma el contexto (necesidades, NO_REPETIR, vivo, costo de hoy) para el proponente o un deep research externo. | edgelab-sdk | `docs/research/CONTEXTO_PARA_PROPONER.md` | `tests/test_encaje.py`, `tests/test_triage_ideas.py` |
| 6 | `edgelab-lente-direccional` | Lente direccional | experimental | Mide un catálogo fijo de entradas técnicas en la dirección de una señal con ventaja contra la entrada base, por diferencia pareada | edgelab-sdk | `docs/research/ibs_lente_direccional_20261217/PREREGISTRO.md` | `tests/research/test_lente_direccional.py` |
| 6 | `edgelab-m1-history` | Descarga NT8 por contrato a parquet M1 canónico | experimental | Convierte E:/DatosNT8/m1_history/<SYM>_MM-AA/*.m1.utc.csv (hora de cierre) en data/m1nt8/<SYM>_M1_nonadj_utc.parquet: contrato líder con roll 8 días antes del tercer viernes, índice a la apertura y sin la sesión sellada. | edgelab-sdk | `edgelab/research/m1_history.py` | `tests/test_m1_history.py` |
| 6 | `edgelab-macro-a-intradia` | Frente Macro → Intradía Prop | experimental | Descompone ventajas macro/swing en sub-ventanas intradía (< 16:40 ET) midiendo bruto/costo, placebo pareado, MAE intradía en USD y viabilidad en cuentas LucidFlex EOD. | research, edgelab-sdk | `docs/SDK_QUICKSTART.md` | `tests/research/test_macro_a_intradia.py` |
| 6 | `edgelab-macro-intradia-limpia7p` | Macro a Intradia limpia 7 patas | experimental | Evalua en edge puro (DESC y lectura unica confirmatoria REP con LibroLord) la cartera congelada de 7 patas intradia disjuntas (< 16:40 ET) con stop barra-a-barra M1 de $150/micro y placebo de fechas permutadas. | edgelab-sdk | `docs/research/macro_intradia_limpia7p_20261220/PREREGISTRO.md` | `tests/research/test_macro_intradia_limpia7p.py` |
| 6 | `edgelab-research-index` | Índice FTS5 anti-amnesia y guarda PreToolUse | core | Construye, audita y consulta docs/research/research_index.sqlite (FTS5/BM25 sobre md, json, factores, trials y ramas, excluyendo rutas selladas) y aplica bloqueo fail-closed PreToolUse. | research | `docs/SDK_QUICKSTART.md` | `tests/research/test_research_index.py`, `tests/test_hygiene_guards.py` |
| 6 | `edgelab-s2i-caida-previa` | Campana REP S2I caida previa | experimental | Evalua en lectura unica confirmatoria REP (m=2 en LibroLord) la hipotesis causal de caida/retroceso previo en IBS_US (CME_FULL lim025) y C2_VZ (LONDON Asia roja vs verde), mas diagnosticos secundarios PRE_FOMC y canasta 2P. | edgelab-s2i-protocolo | `docs/research/s2i_caida_previa_rep_20261220/PREREGISTRO.md` | `tests/research/test_s2i_caida_previa_rep.py` |
| 6 | `edgelab-s2i-protocolo` | Protocolo estandar Swing a Intradia (S2I) | experimental | Aplica de forma uniforme y fail-closed las compuertas G1..G4 (costos 0 alpha, anatomia horaria bruta, stop homogeneo en ATR20 con roll ajustado K68, placebo de fechas y estabilidad anual) para convertir edges swing en reglas intradia prop. | edgelab-sdk | `edgelab/research/s2i_protocolo.py` | `tests/research/test_s2i_protocolo.py` |
| 6 | `edgelab-sdk` | SDK unificado de research, costos/swap y gobernanza | core | Fachada canónica de carga segura (<2026-10-01), estadística BH/bootstrap, swap/carry, cartera ex-ante 1/SD y pre-registros. | config-core, research | `docs/SDK_QUICKSTART.md` | `tests/test_sdk_y_live_swing.py`, `tests/test_cierre_campana.py`, `tests/test_regla_fija.py`, `tests/test_sdk_ticks.py` |
| 6 | `governance` | Gobernanza y documentacion | core | North Star, protocolo de documentacion, registro de edges, canal auditor, contratos de validacion y compuertas de holdout. Define las reglas; ningun modulo las sobrescribe. | - | `docs/DOCUMENTATION_PROTOCOL.md` | `tests/test_north_star_hash.py` |
| 6 | `sinapsis` | Sinapsis: red que aprende de las corridas | experimental | Aprende de las operaciones guardadas en qué estados rinde cada estrategia; se examina y se apaga si reprueba. | edgelab-sdk | `docs/SINAPSIS.md` | `tests/test_sinapsis.py` |
| 7 | `agent-bridge` | Puente multi-IA (Drive/Kaggle) | experimental | Permite que agentes sin red o sin datos (Gemini, Notion) pidan lecturas y kernels a la PC local por una carpeta de Drive, con politica de acciones permitidas y parches solo para revision. | kaggle-custody | `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md` | `tests/bridge` |
| 7 | `autopilot` | Agente autonomo (autopilot) | experimental | Ciclo autonomo: paquete de contexto y lentes para el proponente, roles LLM aislados, criterio de friccion, promocion automatica con pre-registro committeado, ejecucion en Kaggle, sala de Chaski y mejora recursiva acotada. No promueve edges: lanza y registra corridas. Biblioteca trazable del proyecto, doble revisión, auditor post-corrida y abogado del diablo. | kaggle-custody, research | `docs/autopilot/ARQUITECTURA_MULTIAGENTE.md` | `tests/test_autopilot.py`, `tests/test_autopilot_promocion.py`, `tests/test_autopilot_contexto_mejora.py`, `tests/test_autopilot_roles.py`, `tests/test_autopilot_sala.py`, `tests/test_autopilot_conocimiento.py`, `tests/test_autopilot_auditoria.py`, `tests/test_autopilot_pedidos.py`, `tests/test_autopilot_holdout_apertura.py`, `tests/test_autopilot_escalera.py` |
| 7 | `edgelab-cli-workflow` | CLI transaccional unificado python -m edgelab | core | Subcomandos inicio, buscar, indexar-investigacion, encaje, contexto-ideas, triage, m1-a-parquet, puerta, movimiento, potencia, cerrar, cuenta, doctor-datos, nueva-campana, bloquear, auditar y recursos sobre edgelab.sdk. | edgelab-sdk, edgelab-research-index | `docs/SDK_QUICKSTART.md` | `tests/test_sdk_y_live_swing.py` |
| 7 | `edgelab-live-swing` | Puente operativo en vivo Núcleo 3P (IBKR + SGOV + Lighter) | experimental | Evalúa señales congeladas IBS_US2, TEMPORADA_INTL4 y CRIPTO_COMBO, aplica frenos DD y emite boleta operativa sin swap. | edgelab-sdk | `docs/research/holdout_a6_div_ort_20261213/IMPLEMENTACION_VENUES_Y_SWAP.md` | `tests/test_sdk_y_live_swing.py`, `tests/test_boleta_viva.py`, `tests/test_boleta_t.py` |
| 7 | `forja` | Forja: fabrica automatica de estrategias | experimental | Genera estrategias intradia al azar y por mutacion, las mide por etapas contra un doble falso, cierra brazos sin ventaja, lanza y recoge kernels privados y arma la canasta. Sin modelo de lenguaje. | config-core | `docs/FORJA.md` | `tests/test_forja.py` |
| 7 | `notion-workers` | Workers de Notion (linea main) | experimental | Integraciones de Notion (auditor y operaciones de investigacion). Traidos de main el 2026-10-14; el auditor de datos vive ademas en la rama feat/research-ops-supervisor-mvp. | - | `docs/research/INVENTARIO_LINEA_MAIN_20261014.md` | **sin tests** |
| 7 | `viewer` | Visor | experimental | Visualizacion de barras, zonas y L2 para inspeccion humana. | bridge-kernels | `docs/research/VIEWER_UNIFICATION_PROPOSAL_20260921.md` | **sin tests** |

## Conexiones (flujo de datos)

```mermaid
graph LR
  sessions --> config_core
  data_catalog --> data_custody
  data_custody --> config_core
  data_custody --> sessions
  data_custody --> nt8_capture
  kaggle_custody --> config_core
  liquid_release --> data_custody
  liquid_release --> sessions
  liquid_release --> kaggle_custody
  research_data_gate --> data_custody
  bridge_kernels --> data_custody
  bridge_kernels --> sessions
  banco_eventos --> research
  banco_eventos --> funnel
  banco_eventos --> holdout
  cadena_de_corrida --> research
  cadena_de_corrida --> funnel
  cadena_de_corrida --> holdout
  context --> bridge_kernels
  context --> data_custody
  discovery --> stats
  discovery --> funnel
  equivalence --> data_custody
  external_models --> data_custody
  fabrica_bloques --> config_core
  fichas --> calendario_fomc
  funnel --> stats
  generador_prior_asignador --> config_core
  generador_transferencia --> research
  generador_transferencia --> holdout
  generador_transferencia --> costos
  generador_transferencia --> metasimu
  gex --> data_custody
  metasimu --> config_core
  metasimu --> fabrica_bloques
  research --> data_custody
  research --> bridge_kernels
  research --> stats
  research --> context
  cartera --> research
  cartera --> funnel
  cartera --> propfirm
  execution_engine --> config_core
  propfirm --> config_core
  propfirm --> execution_engine
  validation --> execution_engine
  validation --> stats
  edge_brain --> research
  edge_factory --> edge_brain
  edge_factory --> config_core
  edgelab_cripto_id17 --> research
  edgelab_cripto_id17 --> edgelab_sdk
  edgelab_encaje_ideas --> edgelab_sdk
  edgelab_lente_direccional --> edgelab_sdk
  edgelab_m1_history --> edgelab_sdk
  edgelab_macro_a_intradia --> research
  edgelab_macro_a_intradia --> edgelab_sdk
  edgelab_macro_intradia_limpia7p --> edgelab_sdk
  edgelab_research_index --> research
  edgelab_s2i_caida_previa --> edgelab_s2i_protocolo
  edgelab_s2i_protocolo --> edgelab_sdk
  edgelab_sdk --> config_core
  edgelab_sdk --> research
  sinapsis --> edgelab_sdk
  agent_bridge --> kaggle_custody
  autopilot --> kaggle_custody
  autopilot --> research
  edgelab_cli_workflow --> edgelab_sdk
  edgelab_cli_workflow --> edgelab_research_index
  edgelab_live_swing --> edgelab_sdk
  forja --> config_core
  viewer --> bridge_kernels
```

(La flecha va del consumidor al proveedor.)

## Entradas y salidas por modulo

- **nt8-capture** — entra: NinjaTrader 8; sale: exports de ticks, CSV de oraculo, L2 CSV.
- **config-core** — entra: config/*.toml; sale: Config, especificaciones de instrumento.
- **sessions** — entra: calendario de sesiones, precios; sale: matrices de sesion, estado de regimen.
- **data-catalog** — entra: listados de Kaggle, archivos locales; sale: docs/data_catalog/RESOLVER.json, DATASETS.md.
- **data-custody** — entra: exports NT8, calendario oficial CME; sale: series de contrato, decisiones de sesion, gates de datos.
- **kaggle-custody** — entra: datasets Kaggle; sale: inventarios, sellos, indice del espacio.
- **liquid-release** — entra: exports NT8 por contrato, calendario; sale: release_manifest.json, Parquet por activo, metadata/*.
- **research-data-gate** — entra: pines SHA-256, manifiestos de campana; sale: admision de lectura.
- **bridge-kernels** — entra: ticks, oraculos NT8; sale: barras, zonas, reportes de paridad.
- **banco-eventos** — entra: tablas de eventos de los generadores (GENERADORES), docs/research/banco_eventos/specs/*.json; sale: HIPOTESIS_CONGELADAS.json, RESULTADO.json, RECOMENDACIONES.md, USOS.jsonl, entradas en TRIAL_REGISTRY_GLOBAL.jsonl.
- **cadena-de-corrida** — entra: módulo de familia con el contrato de edgelab/research/tablas.py, ticks del release y de Dukascopy (fuentes_ticks); sale: TABLA_<NOMBRE>_<fuente>_<desde>_<hasta>.csv.gz/json, EXPLORACION.md/json, CONGELADAS_*.json, RESULTADO_CONFIRMACION_*.md/json, CURVA_*.svg, docs/research/tablas/LANZADAS.jsonl.
- **calendario-fomc** — entra: config/calendarios/fomc.json; sale: anuncios, sesiones previas y columnas corregidas.
- **context** — entra: barras, L2; sale: etiquetas de contexto.
- **costos** — entra: REFERENCIA_COSTOS_PROPS_BROKERS_20261014.md, config/noticias/crudo (BLS, BEA, Census, Fed, ISM, ForexFactory); sale: friccion por viaje en ticks/puntos/USD, ventanas de noticia bloqueadas y mascara por operacion o por minuto.
- **discovery** — entra: arrays por sesión; sale: resultados de escaneo.
- **equivalence** — entra: ticks/M1 de proxy y futuro; sale: informes de equivalencia.
- **external-models** — entra: series; sale: features PIT.
- **fabrica-bloques** — entra: data/m1nt8, config/costos/costos_canonicos.json; sale: config/bloques_estado.json, candidatas STOP filtradas por estabilidad y friccion.
- **fichas** — entra: docs/research/<lote>/FICHAS.json, data/m1nt8; sale: MEDIDAS.json, TABLA.md, docs/research/FICHAS_MEDIDAS.jsonl.
- **funnel** — entra: tablas de eventos; sale: screens exploratorios.
- **generador-prior-asignador** — entra: metadatos declarados de cada candidata, docs/research/generador_ronda2_20261211/MAPA_POTENCIA.json, config/costos/costos_canonicos.json, docs/research/FACTORES.jsonl (sólo el texto `factor`); sale: cola ordenada de candidatas con su decisión, cartera débil: peso, P(real) y cotas del freno por candidata medida.
- **generador-transferencia** — entra: M1 de NT8 (edgelab-nt8-m1-futuros), us_market_events_calendar_2006_2026.parquet, config/cartera/edges_probables.json; sale: EVENTOS.csv.gz, RESULTADO.json.
- **gex** — entra: cadenas de opciones; sale: niveles GEX diarios.
- **holdout** — entra: docs/incidents/AMENDMENT_HOLDOUT-A4_2026-10-22.md; sale: constantes de frontera.
- **metasimu** — entra: data/m1nt8, data/m1dk, data/macro_risk_premia; sale: universo de estrategias, métricas fuera de muestra por origen.
- **research** — entra: release de ticks, manifiestos de campana; sale: actas MEDIDO/NO MEDIDO, landscapes target-free.
- **stats** — entra: series de resultados; sale: IC, p-valores, MDE.
- **cartera** — entra: fichas pre-registradas, datos del día, reglas de las cuentas; sale: PLAN.json/PLAN.md del día, alertas, cola de investigación.
- **execution-engine** — entra: senales (idx, dirs), ticks con bid/ask; sale: ledger de trades.
- **propfirm** — entra: reglas scrapeadas, resultados de estrategia; sale: EV por cuenta, filtros de admisibilidad.
- **validation** — entra: funciones de senal; sale: veredicto de preflight y de robustez.
- **component-registry** — entra: arbol del repo; sale: PASS_NAVIGATION_ONLY.
- **edge-brain** — entra: actas, resultados; sale: linaje, invalidaciones, elegibilidad.
- **edge-factory** — entra: ideas, especificaciones de instrumento; sale: hipotesis registradas.
- **edgelab-cripto-id17** — entra: data/crypto_binance_pit_4h, funding_1d_panel_pre20261001.parquet; sale: docs/research/cripto_id17_vol_ratio_20261220/RESULTADO.json, SERIES_DESC_REP.csv.gz.
- **edgelab-encaje-ideas** — entra: config/necesidades.json, docs/research/FACTORES.jsonl, data/m1nt8; sale: docs/research/CONTEXTO_PARA_PROPONER.md.
- **edgelab-lente-direccional** — entra: velas M1 NT8, tabla de señal (d, clase, unidad_pb, bloque); sale: filas por sesión y entrada con R y R_base.
- **edgelab-m1-history** — entra: E:/DatosNT8/m1_history; sale: data/m1nt8/<SYM>_M1_nonadj_utc.parquet.
- **edgelab-macro-a-intradia** — entra: velas M1 NT8 (< 2026-10-01), señales macro causales lag-1, costos canónicos K33; sale: métricas DESC por sub-ventana y viabilidad prop EOD con MAE intradía.
- **edgelab-macro-intradia-limpia7p** — entra: data/m1nt8/{RTY,NQ,YM,ES}_M1_nonadj_utc.parquet, data/m1nt8/cboe_volatility_daily.parquet, data/m1nt8/us_market_events_calendar_2006_2026.parquet; sale: RESULTADO.json, SERIES_DESC_REP.csv.gz, LIBRO_LORD.json.
- **edgelab-research-index** — entra: docs/research/**, docs/research/FACTORES.jsonl, docs/research/TRIAL_REGISTRY_GLOBAL.jsonl, config/indices.json; sale: docs/research/research_index.sqlite, auditoría de carpetas huérfanas y preregistros abiertos.
- **edgelab-s2i-caida-previa** — entra: data/m1nt8/{ES,NQ,YM,RTY}_M1_nonadj_utc.parquet, data/m1nt8/cboe_volatility_daily.parquet, data/m1nt8/us_market_events_calendar_2006_2026.parquet; sale: RESULTADO.json, SERIES_DESC_REP.csv.gz, LIBRO_LORD.json.
- **edgelab-s2i-protocolo** — entra: data/m1nt8/*_M1_nonadj_utc.parquet, senales diarias causales por activo; sale: metricas G1..G4 en R homogeneo, series diarias 1x/2x.
- **edgelab-sdk** — entra: data/m1nt8, config/costos/costos_canonicos.json, config/datasets_locales.json; sale: sesiones limpias, métricas estadísticas BH/IC90, preregistros y trial_shard.json.
- **governance** — entra: decisiones de Nico; sale: reglas, estado vivo.
- **sinapsis** — entra: docs/research/*/OPS*.csv.gz, config/sinapsis.json; sale: docs/sinapsis.
- **agent-bridge** — entra: pedidos JSON; sale: respuestas JSON, snapshots de codigo.
- **autopilot** — entra: candidatas, tablero y fichas de literatura, config/autopilot/*.json; sale: pre-registros, candidates.json, promociones.jsonl, llm_calls.sqlite.
- **edgelab-cli-workflow** — entra: config/datasets_locales.json, docs/research/*/PREREGISTRO.md; sale: diagnóstico de datasets y bloqueos pre-registrados.
- **edgelab-live-swing** — entra: data/m1nt8, E:/dukascopy_parquet_dev; sale: boleta operativa JSON/MD.
- **forja** — entra: M1 sin ajustar de 16 futuros; sale: EDGELAB_FORJA (fuera del repo).
- **notion-workers** — entra: paginas de Notion; sale: auditorias.
- **viewer** — entra: bundles de barras y zonas; sale: vistas HTML.
