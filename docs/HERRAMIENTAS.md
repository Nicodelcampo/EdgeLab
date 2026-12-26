# Herramientas del repo (`tools/`)

Estado: VIGENTE. Generado por `python tools/existente.py catalogo --write`; no editar a mano.

**Antes de escribir un script, módulo o función:** `python tools/existente.py buscar "qué querés hacer"`. Si algo de acá o de `docs/MODULES.md` ya lo hace, se reutiliza (importándolo o reemplazando su lector, como `tools/barrido_horario_etapa_c_parquet.py` hace con `one`). Si se construye igual, el commit dice qué se encontró y por qué no sirve. `tests/test_existente.py` falla si un script nuevo no está acá o si aparece una función copiada.

1137 scripts.

| script | qué hace (primera línea del docstring) |
|---|---|
| `tools/_manifiesto_comun.py` | Lógica compartida de los manifiestos de identidad. **Un solo lugar.** |
| `tools/a20_cobertura_20261130.py` | A20_COBERTURA: correlación mensual de A20 con Carril 2 (DESC+REP) y cartera descriptiva con 20 % del riesgo en A20. |
| `tools/a20_multiactivo.py` | A20-MULTIACTIVO (2026-11-19): A20 de FundedSync (fábrica + 8 vecinos a un paso) en índices donde nunca se midió (YM, RTY, EMD), con el |
| `tools/a20_terminal.py` | A20 NQ en el holdout terminal (desde la sesión CME del 2026-10-01), apertura pedida por Nico el 2026-11-20. |
| `tools/a5_campana.py` | Campaña con la partición HOLDOUT-A5 sobre M1 real de futuros (NT8) para un módulo con el contrato de `edgelab/research/tablas.py`. |
| `tools/a5_desde_tabla.py` | Paso «correr» de `a5_campana` cuando la tabla se calculó en Kaggle (`tools/tablas.py lanzar <modulo> M1NT8:<INST>:D0:D1`). |
| `tools/actualizar_libro_y_solapamiento_20261214.py` | §1.1 — Medición de solapamiento Carril2 vs Núcleo 3P y actualización del Libro de Evidencia (< 2026-10-01). |
| `tools/actualizar_y_arrancar_debian_v2.py` | Bootstrap de un solo paso para que el Agente del Debian se actualice a la troncal y arranque en Modo Multi-Agente Espiral v2. |
| `tools/adaptar_presente.py` | ADAPTAR-PRESENTE 1 (2026-11-26): T y F de FundedSync con el tope en puntos escalado por el precio (escala_precio_ref = mediana del |
| `tools/adaptar_presente_v2.py` | ADAPTAR-PRESENTE 2 (2026-11-26): Auditoria estructural de limites fijos en puntos/USD en V, C, N y O |
| `tools/agentes.py` | Tabla de agentes del Debian (config/autopilot/AGENTES.json): imprime o regenera docs/autopilot/AGENTES.md. |
| `tools/aggressor_validate.py` | Valida la columna `aggressor` de research-v2 contra el agresor por cotización del L2 (target-free). |
| `tools/agotamiento.py` | AGOT-EXT: agotamiento en extremo (divergencia de RSI y de delta). Manifiesto aprobado por Nico el 25/09 |
| `tools/agregar_velas.py` | Bundle de velas Nt a partir de un bundle 25t, agrupando de a k velas DENTRO de cada sesión (como el 100t del visor). |
| `tools/amplitud_es_emd.py` | Amplitud de mercado ES / EMD / RTY (2026-12-12): (a) quién lidera a quién en 1 y 5 minutos; (b) filtros de amplitud y rotación. |
| `tools/analisis_profundo_corredores.py` | tools/analisis_profundo_corredores.py |
| `tools/analizar.py` | Analizador de estrategias (como el Strategy Analyzer de NT8) sobre el simulador sellado y los costos canónicos. |
| `tools/analizar_embudo.py` | Reporte del analizador (estilo Strategy Analyzer) de las celdas que dieron positivo en el backtest y no confirmaron en el embudo. |
| `tools/analizar_hft_gc_cluster_p10.py` | Análisis estructurado en EdgeLab para HFTZonesGCClusterP10 (SQLite Logger NT8). |
| `tools/anclaje_proxy.py` | Proxy de gamma desde 2006 y el filtro de exclusión en T + Franklin + SOM (pre-registro docs/research/anclaje_proxy_20261118/PREREGISTRO.md). |
| `tools/antecedentes.py` | Ficha de antecedentes de una idea y presupuesto de datos de su linaje, en una página (AUTOMATIZACION_PROCESOS_20261111 R1/R2). |
| `tools/apply_hft_v2_headless_patch.py` | Fail-closed source patch for HFTZonesNQPureV4_V2 export mode. |
| `tools/asia_noche.py` | ASIA-NQ y la «noche movida», versión causal (pre-registro docs/research/asia_noche_20261118/PREREGISTRO.md). |
| `tools/ath_donch_transfer.py` | DONCH-TRANSFER (pre-registro docs/research/donch_transfer_20261209/PREREGISTRO.md): el Donchian de AlgoTradingHub en 14 futuros |
| `tools/ath_lote2.py` | ATH-PLANTILLAS lote 2 (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO_LOTE2.md). |
| `tools/ath_plantillas.py` | ATH-PLANTILLAS (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO.md): IBS en NQ y ATR-oro en GC, reglas fijas de |
| `tools/ath_rb_usdjpy.py` | RB-USDJPY (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO.md): ruptura del rango de 180 M1 que cierra a las 06:00 |
| `tools/ath_robustez.py` | Robustez de las candidatas ATH (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO_ROBUSTEZ.md): mesetas en DESC, |
| `tools/atlas_asimetrico.py` | Atlas nulo — grilla ASIMÉTRICA P/N y horizontes finos. **NULL / DESCRIPTIVO.** |
| `tools/atlas_barreras_hft_r.py` | Atlas transversal de Barreras HFT frontales en R (Vía 2, 2026-11-05). |
| `tools/atlas_contexto_r.py` | Atlas de Contexto Causal Común y Vetos Estructurales en R (2026-11-04). |
| `tools/atlas_excursiones_nulas.py` | ATLAS DE EXCURSIONES NULAS — **NULL / DESCRIPTIVO. NO ES UN EDGE.** |
| `tools/atlas_ideas_r.py` | Atlas de ideas transferibles en R (docs/research/atlas_ideas_r_20261102/PREREGISTRO_ATLAS_IDEAS_R.md): etapa MARGINALES con |
| `tools/atras_celdas.py` | ATRAS (2026-10-26): celdas positivas sin señal de las campañas con señal en CFD, sobre la historia NUNCA mirada antes de su DESC. |
| `tools/atras_m1.py` | «Atrás» de reglas YA CONGELADAS (v2 y v4) sobre M1 real de futuros de NT8 (pre-registro docs/research/atras_m1_20261117/PREREGISTRO.md). |
| `tools/audit_analytical_store_parity.py` | (sin docstring) |
| `tools/audit_avzvol_mnq_metadata.py` | Read-only AVZVOL candidate MNQ metadata review. NEVER a quality/research PASS. |
| `tools/audit_avzvol_o5_boundary_exports.py` | Opt-in internal-label boundary audit of exposed O5; no prices/new endpoints. |
| `tools/audit_avzvol_o5_postwindow_labels.py` | Audit all 200 existing post-window bar labels, never optimize/filter O5 effects. |
| `tools/audit_avzvol_outputs.py` | Audit pinned preholdout AVZVOL event covariates; no tests/returns/controls. |
| `tools/audit_avzvol_trigger_observability.py` | Pinned exposed-export FOOTER audit; no price/outcome payload or market replay. |
| `tools/audit_bundle_compression.py` | (sin docstring) |
| `tools/audit_canonical_ticks.py` | (sin docstring) |
| `tools/audit_capture_event_v2.py` | CLI mínima para auditar un TSV de CaptureEventProbeV2. |
| `tools/audit_censo_gate.py` | Gate fail-closed entre censo_integridad y cualquier análisis de señales. |
| `tools/audit_consolidated.py` | Auditoría de datasets de ticks consolidados por activo (corre en Kaggle con los datasets adjuntos y edgelab-data-catalog). |
| `tools/audit_edge_factory_schemas.py` | (sin docstring) |
| `tools/audit_es_escalonadas_targetfree.py` | Target-free custody/geometry audit. No raw price trajectories or returns. |
| `tools/audit_foundation_comprehensive.py` | (sin docstring) |
| `tools/audit_kaggle_aggregates.py` | Structural QA only. Never emits sanitation/liquidity certification or permission. |
| `tools/audit_kaggle_coverage.py` | Full date/interval diagnostics, never calendar/liquidity certification. |
| `tools/audit_kaggle_notebook_source.py` | Inspect a saved Kaggle get_notebook_info JSON; NEVER execute its source. |
| `tools/audit_kaggle_raw_ticks.py` | Structural canonical_tick_v1 QA only, never sanitation/liquidity approval. |
| `tools/audit_live_execution.py` | Audit live/demo NT8 execution quality CSVs emitted by EdgeLabFundedSyncPortfolio & EdgeLabExecutionProbe. |
| `tools/audit_mnq_l2_v2_first_session.py` | (sin docstring) |
| `tools/audit_regla_cartera.py` | Auditoria forense completa de REGLA-CARTERA / ESTABILIDAD-CARTERA / FS-NFCO-A5 / EdgeLabCartera (Claude 709ef588). |
| `tools/auditar_algocloud_233.py` | Auditor completo de los 233 bloques AlgoCloud (CustomBlocksImport.xml y RandomGroupsImport.xml). |
| `tools/auditar_canasta.py` | Experimento 4 (canasta_7_20261030/auditoria_vela_a_vela/PREREGISTRO.md): auditoría vela a vela de las 7 reglas de la canasta |
| `tools/auditar_corridas_historicas_2etapas.py` | Auditoría integral de corridas históricas bajo el criterio Motor 2 Etapas + U1-CRUZADO. |
| `tools/auditar_corridas_nube_20261029.py` | Herramienta ejecutable de auditoría de las corridas cosechadas y preparadas desde la sesión en la nube (Olas 1-10). |
| `tools/auditar_generador_pool_curado.py` | Auditoría de profundidad del generador de regímenes (G3) y de U1-CRUZADO en R. |
| `tools/auditar_procedencia.py` | Barre un directorio temporal y busca evidencia que sostenga afirmaciones vivas. |
| `tools/auditar_sesgos_ibs11_y_taker7d_20261214.py` | Auditoría forense anti-sesgos: IBS_U20_SECTORES_11ETF (R vs % dólar, cierre vs open+1) y XS_TAKER_FLOW_7D_DB (prefijo, sin look-ahead D+1, delay 4H, estrés delist). |
| `tools/auditoria_bloques_builder.py` | Auditoría de bloques del Mini-Builder contra la regla fuente (2026-12-08): paridad de DISPAROS, sin retornos (target-free). |
| `tools/auditoria_claude_20261127.py` | Auditoria forense de los 33 commits de Claude (8d7706d4 -> 80164f3d, PR #203). |
| `tools/auditoria_ejecucion_ibkr_lighter_20261214.py` | §1.2 — Auditoría de ejecución real: IBKR horario NY vs local (`TEMPORADA_INTL4`) y Post-Only Cripto (< 2026-10-01). |
| `tools/auditoria_espiral_20261128.py` | Auditoría Claude 2026-11-28 de la Espiral (Antigravity): re-mide CARRIL2_VOL_LOCAL sólo con meses DESC+REP de A5. |
| `tools/auditoria_exclusiones_fs.py` | AUDITORIA-EXCLUSIONES (pre-registro docs/research/auditoria_exclusiones_fs_20261119/PREREGISTRO.md): T y R de FundedSync en NQ con las |
| `tools/auditoria_forense_pilares_20261213.py` | Auditoría forense multi-método (EdgeLab `lectura_dos_preguntas`, `vida_ventaja`, |
| `tools/auditoria_y_metasimu_v2_unificado_20261128.py` | Suite unificada de auditoria a Claude + M5 --completo (V1) + META_SIMULADOR_EDGELAB_V2 (56 series, 100 despl., fechado). |
| `tools/autopilot_activar_escalera.py` | Activa la regla de decisión `escalera_v1` en el autopilot del Debian, en dos pasos (decisión de Nico, 2026-10-22: «hacé lo que |
| `tools/autopilot_doctor.py` | Chequeo previo al arranque del autopilot en el Debian (solo lectura). Sale con 0 si todo lo imprescindible está bien. |
| `tools/autopilot_generate.py` | Genera candidatas (borradores) a partir de la evidencia propia, la literatura y los resultados vivos; las ordena por valor esperado de información. |
| `tools/autopilot_protect.py` | SOLO HUMANO: regenera config/autopilot/protected.json (hashes de gates, guardas del propio autopilot, pre-registros ya usados). |
| `tools/autopilot_smoke.py` | Corrida de humo del autopilot (benchmark, sin hipótesis): carga una semana de M1 de GC por la ruta normal (verifica el manifiesto de lanzamiento) y escribe un JSON mínimo. |
| `tools/autopilot_watchdog.py` | Vigilante EXTERNO del autopilot: corre en su propio timer, así detecta lo que el ciclo no puede ver de sí mismo. |
| `tools/avcl_cache_stage1.py` | AVCL cache etapa 1 (AVCL-VOL-2, manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avcl_cierre.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avcl_dist.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avcl_exit.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avcl_grid_stage1.py` | AVCL-CIERRE etapa 1 (manifiesto docs/research/AVCL_CIERRE_MANIFIESTO_20261006.md): 13 celdas + delta de zona. |
| `tools/avcl_pre.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avcl_racimo.py` | AVCL-RACIMO (manifiesto docs/research/AVCL_RACIMO_MANIFIESTO_20261006.md). Lee caches de zonas/barras |
| `tools/avcl_racimo_audit.py` | AVCL-RACIMO-AUDIT: aislada CAUSAL (sin look-ahead) + control de movimiento previo. Basado en AVCL-RACIMO. Lee caches de zonas/barras |
| `tools/avcl_racimo_audit_ypre.py` | AVCL-RACIMO-AUDIT: aislada CAUSAL (sin look-ahead) + control de movimiento previo. Basado en AVCL-RACIMO. Lee caches de zonas/barras |
| `tools/avcl_racimo_conf.py` | AVCL-RACIMO (manifiesto docs/research/AVCL_RACIMO_MANIFIESTO_20261006.md). Lee caches de zonas/barras |
| `tools/avcl_racimo_conf_stage1.py` | AVCL-RACIMO-CONF etapa 1 (pre-registro docs/research/AVCL_RACIMO_PREREGISTRO_20261006.md, a578a7a1): celda base 50t. |
| `tools/avcl_sr_dir.py` | AVCL-SR-DIR (manifiesto docs/research/AVCL_SR_DIR_MANIFIESTO_20261006.md). Lee el cache de AVCL-VOL-2. |
| `tools/avcl_vol1_fast.py` | AVCL-VOL-1 — etapa 1 (no direccional). Manifiesto: docs/research/AVCL_VOL1_MANIFIESTO_20261005.md (OK de Nico). |
| `tools/avcl_vol1_run.py` | AVCL-VOL-1 — etapa 1 (no direccional). Manifiesto: docs/research/AVCL_VOL1_MANIFIESTO_20261005.md (OK de Nico). |
| `tools/avcl_vol2_ab.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avcl_vol3_robust.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/avolcluster_census.py` | Censo Estructural Target-Free para export de aVolCellPOI2 / aVolCluster. |
| `tools/avzp2_ob_stage1.py` | AVZP2-REBOTE etapa 1 (manifiesto docs/research/AVZP2_REBOTE_MANIFIESTO_20261007.md): enmienda 1: rojas vs pseudo-zonas que cumplen la regla OB. |
| `tools/avzp2_pnl_sim.py` | AVZP2-PNL-ES: simulador de brackets tick a tick (docs/research/AVZP2_PNL_MANIFIESTO_PROPUESTO_20261014.md). |
| `tools/avzp2_racimo_grid_stage1.py` | AVZP2-RACIMO-GRILLA etapa 1 (36 definiciones de racimo) (manifiesto docs/research/AVZP2_RACIMO_MANIFIESTO_20261008.md): desenlaces desde la formación del racimo, real vs pseudo apareado por ocupación. |
| `tools/avzp2_racimo_grid_stage2.py` | AVZP2-RACIMO-GRILLA análisis (manifiesto docs/research/AVZP2_RACIMO_GRILLA_MANIFIESTO_20261008.md). |
| `tools/avzp2_racimo_grid_vol_stage2.py` | AVZP2-RACIMO-GRILLA, enmienda 2: auditoría de O5 por volumen e intensidad previos |
| `tools/avzp2_racimo_replica_stage1.py` | AVZP2-RACIMO-GRILLA etapa 1 (36 definiciones de racimo) (manifiesto docs/research/AVZP2_RACIMO_MANIFIESTO_20261008.md): desenlaces desde la formación del racimo, real vs pseudo apareado por ocupación. |
| `tools/avzp2_racimo_replica_stage2.py` | AVZP2-RACIMO-REPLICA análisis (manifiesto docs/research/AVZP2_RACIMO_REPLICA_ES_NQ_MANIFIESTO_20261014.md + enmienda de la auditoría externa). |
| `tools/avzp2_racimo_stage1.py` | AVZP2-RACIMO etapa 1 (manifiesto docs/research/AVZP2_RACIMO_MANIFIESTO_20261008.md): desenlaces desde la formación del racimo, real vs pseudo apareado por ocupación. |
| `tools/avzp2_racimo_stage2.py` | AVZP2-RACIMO análisis (manifiesto docs/research/AVZP2_RACIMO_MANIFIESTO_20261008.md). |
| `tools/avzp2_rebote_stage1.py` | AVZP2-REBOTE etapa 1 (manifiesto docs/research/AVZP2_REBOTE_MANIFIESTO_20261007.md): primer regreso y rebote, zonas reales vs pseudo. |
| `tools/avzp2_rebote_stage2.py` | AVZP2-REBOTE análisis (manifiesto docs/research/AVZP2_REBOTE_MANIFIESTO_20261007.md). |
| `tools/avzvol_design_smoke.py` | Synthetic AVZVOL match smoke only. Research STOP before input access. |
| `tools/avzvol_detector_tape_smoke.py` | Invented offline tape demonstration; no input path or market execution mode. |
| `tools/avzvol_reaction_smoke.py` | Synthetic continuation vs failed-break classifier; no market input support. |
| `tools/avzvol_response_smoke.py` | Synthetic measurement demo only, no market loader or implicit policies. |
| `tools/axf.py` | AXF: agotamiento por flujo → barrido del último extremo participante → reversión confirmada. NQ, exploración. |
| `tools/banco_eventos.py` | Banco de eventos: muchos experimentos sobre una tabla de eventos, con exploración libre en la mitad A y pocas pruebas congeladas |
| `tools/banco_generadores.py` | Mini-Builder y SQX sobre el banco de señales plantadas (complemento de tools/banco_plantado.py, PR 210). |
| `tools/banco_generadores_comparar.py` | (sin docstring) |
| `tools/banco_generadores_leer_log.py` | Lee el log de Kaggle (JSON de list_notebook_session_output guardado en archivo) y reconstruye las tablas BP.resumir por familia. |
| `tools/banco_metamodelo_sin_friccion.py` | Reentreno del metamodelo de replicabilidad SIN fric_r (pedido de RONDA2.md, decisión 7) con la misma medición del banco (PR 210). |
| `tools/banco_plantado.py` | Corre el banco de señales plantadas (handoff 2026-12-11, puntos 2 y 12). Ver docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md. |
| `tools/banco_tenencia.py` | Banco de señales plantadas de tenencia overnight y multi-día (2026-12-12): corre las réplicas y escribe los agregados. |
| `tools/barreras_en_reglas_seguidas.py` | Barreras HFT frontales aplicadas a las reglas en seguimiento de `Estabilidad mensual en R2.html` (2026-11-05). |
| `tools/barrido_horario_dukascopy_fetch.py` | Descarga de ticks de XAU/USD de Dukascopy (solo las horas UTC que cubren la franja 04:15 CT). Uso: python tools/barrido_horario_dukascopy_fetch.py AAAA-MM-DD AAAA-MM-DD etiqueta  (escribe en ./raw/). Límite de velocidad  |
| `tools/barrido_horario_etapa_a.py` | Etapa A del barrido horario (PREREGISTRO_ETAPA_A.md). Solo datos previos al holdout. |
| `tools/barrido_horario_etapa_b_gc.py` | Etapa B GC (PREREGISTRO_ETAPA_B_GC.md). Solo datos previos al holdout. |
| `tools/barrido_horario_etapa_c_parquet.py` | Etapa C con el dataset unificado de Dukascopy (enmienda C3): usa la misma función `one` de barrido_horario_etapa_c_spot.py, con ticks leídos del parquet. |
| `tools/barrido_horario_etapa_c_spot.py` | Etapa C (PREREGISTRO_ETAPA_C_GC_SPOT.md + enmienda C1): celda GC 04:15 CT sobre XAU/USD spot de Dukascopy. |
| `tools/barrido_horario_p1_h1h2.py` | Enmienda P1 (REVISION_EMBUDO_DISCOVERY_Y_PLAN_ORO_20261004.md §3.2/§4): H1 (celda congelada) y H2 (corto sin condición) a las 04:15 CT sobre XAU/USD spot, |
| `tools/barrido_opp_tables.py` | LOCAL ONLY. Independent-opportunity outcome tables for ANY (weekday, slot, hold, filter, direction), same timing semantics as the replica. |
| `tools/bateria_cobertura_bootstrap.py` | BATERÍA DE COBERTURA — auditoría de F-MET 3 antes de congelarlo. |
| `tools/bateria_cobertura_estimando_ratio.py` | Cobertura de G2 para theta_trade=sum_d(u_d)/sum_d(v_d). |
| `tools/bench_grilla.py` | Benchmark reproducible del núcleo de grilla masiva (2026-10-24). Datos sintéticos, sin mercado: mide tiempo, no edges. |
| `tools/bigtrap2_inventory.py` | Inventario TARGET-FREE de BigTrap2 sobre los folds de desarrollo (time:1). |
| `tools/binance_m1.py` | Velas M1 de perpetuos USDT-M de Binance desde el archivo público oficial (data.binance.vision), corte estricto < 2026-10-01 (A4). |
| `tools/blind_espejo_eventos.py` | Eventos de espejo para la calibración A CIEGAS «¿hay picos acumulados antes de A?» (idea de Nico, 30/09). |
| `tools/blind_espejo_outcomes.py` | Exploración pedida por Nico (30/09): ¿los espejos que juzgó «con picos» antes de A tienen ventaja sobre los «sin picos»? |
| `tools/boleta_diaria_nucleo3p.py` | §3.4 — Emisor diario de boleta operativa para el Núcleo 3P (`IBKR + SGOV + Lighter/Binance`). |
| `tools/bonos_masella_grabar.py` | Graba cada día la planilla pública «Arbitraje Ratios» de Martín Masella (Google Sheets), que guarda SÓLO la rueda en curso. |
| `tools/bonos_ratios.py` | BONOS-RATIOS (pre-registro docs/research/bonos_ratios_20261127/PREREGISTRO.md): ¿el ratio ley NY / ley local de bonos argentinos con |
| `tools/bonos_rotacion.py` | BONOS-ROTACION (pre-registro docs/research/bonos_rotacion_20261127/PREREGISTRO.md): la versión swing de la técnica de Gus Lucioni |
| `tools/brain_register_20260928.py` | Registro en el Cerebro (hipocampo) de lo medido y aprendido el 27–28/09/2026. Idempotente por episodio: si un |
| `tools/bruto_neto_pistas.py` | ¿Señal bruta o fricción? Bruto contra neto de las pistas en la réplica (protocolo: docs/research/bruto_neto_pistas_20261108/). |
| `tools/bt2_absorption_audit_rolls.py` | (sin docstring) |
| `tools/bt2_absorption_b9_context.py` | (sin docstring) |
| `tools/bt2_absorption_census.py` | Censo target-free de BigTrap2Absorption. |
| `tools/bt2_absorption_frontmonth_chain.py` | (sin docstring) |
| `tools/bt2_absorption_nrand_capacity.py` | (sin docstring) |
| `tools/bt2_absorption_param_sweep.py` | Barrido target-free, reanudable y fail-closed de BigTrap2Absorption. |
| `tools/bt2_absorption_power.py` | Auditoria reproducible de potencia para Puerta 1 de BigTrap2Absorption. |
| `tools/build_agg_tick_bundle.py` | Bundle de velas de N·25 ticks a partir del bundle de 25t (IPC macro, etiquetado). |
| `tools/build_avzp2_kernels.py` | Arma (y opcionalmente sube) los kernels de Kaggle de la familia AVZP2 a partir de un script de etapa 1 del repo. |
| `tools/build_avzp2_replica_kernel.py` | Arma el kernel de Kaggle de la réplica AVZP2 (etapa 1 + análisis integrados) para UN instrumento, con el detector VALIDADO. |
| `tools/build_delta_layer.py` | Capa de delta por vela (volumen agresor comprador y vendedor) para un bundle de 25 ticks del visor. |
| `tools/build_edge_factory_target_free_store.py` | (sin docstring) |
| `tools/build_emacorridortrendvol.py` | (sin docstring) |
| `tools/build_es_espejo_bundle.py` | (sin docstring) |
| `tools/build_es_ext_2026q3.py` | Canoniza la extensión jul-sep 2026 de ES o NQ (enmienda HOLDOUT-A1, 26/09) desde la historia del AddOn de NT8. |
| `tools/build_espejo_slice_bundle.py` | Bundle liviano para ver espejos en el visor (28/09, pedido de Nico): toma un bundle mensual de 25t y conserva las |
| `tools/build_espejo_triads.py` | Tandas de a tres espejos para que Nico los ORDENE por semejanza (target-free, a ciegas). Pedido de Nico, 28/09. |
| `tools/build_event_store_all5.py` | Build canonical Event Store coordinates for GC all 5 contracts. |
| `tools/build_gex_viewer_layer.py` | Capa GEX del visor (sólo dibujo, target-free) + bundle ES 09-26 de 1m/5m para verla. |
| `tools/build_hft_corridor_bundle.py` | Build a target-free NQ HFT corridor bundle. |
| `tools/build_hft_corridor_bundle_from_sqlite.py` | Build a causal, target-free viewer bundle from the frozen HFT V2 SQLite. |
| `tools/build_ipc_spec_preview.py` | Vista previa CIEGA de la replicación IPC (modo «race» de spec_review.html). |
| `tools/build_kaggle_audit_manifest.py` | Manifiesto auditable, por archivo, para un paquete de dataset de Kaggle con datos L2. |
| `tools/build_kaggle_bundle.py` | Indice, sello y staging del bundle de Kaggle - v2 fail-closed. |
| `tools/build_l2_catalog.py` | Catálogo canónico de sesiones L2 (E:\l2_parquet): contrato líder por sesión CME y exclusión de sesiones ilíquidas. |
| `tools/build_l2_contexts.py` | Contextos L2 (4 climas) para ES, MES y MNQ: mismo pipeline que tools/build_l2_contexts_nq.py (sin cambios de |
| `tools/build_l2_contexts_nq.py` | Contextos L2 (4 climas) en NQ según docs/research/PROTOCOLO_CONTEXTOS_L2_NQ_20260928.md (auditoría 051 §1). |
| `tools/build_l2_gate_contexts.py` | Build causal GC L2 GATE contexts from paired nt8_l1/l2 v2 Parquets. |
| `tools/build_l2_release.py` | Arma (y opcionalmente publica) un dataset PRIVADO de Kaggle con el L2 de UN instrumento. |
| `tools/build_l2_viewer_bundle.py` | Bundle de visor con PROFUNDIDAD L2 de una sesion: heatmap del libro (Bookmap-like) + cinta de trades + velas. |
| `tools/build_lux_imb_m1_bundles.py` | Barras M1 desde ticks pre-holdout + zonas LUX-IMB (OG + VI) para todos los activos, como bundles del visor. |
| `tools/build_mes_nqlit_bundles.py` | Bundles de MES 25 ticks con las zonas HFT calculadas con los parámetros LITERALES de NQ (`NQ_LITERAL_TRANSFER`), como |
| `tools/build_mgc_25t_arrays.py` | (sin docstring) |
| `tools/build_mgc_tick_arrays.py` | (sin docstring) |
| `tools/build_multiasset_25t_hft_bundles.py` | Build viewer-ready 25-tick + HFT bundles from an explicit audited plan. |
| `tools/build_mym_canonical.py` | Constructor y canonizador de ticks y régimen contractual para MYM (Micro E-mini Dow). |
| `tools/build_mym_viewer_bundle.py` | Generador del bundle de visor para MYM (Micro E-mini Dow). |
| `tools/build_nt8_ticks.py` | Reconstruye el parquet canónico F2 desde el `.Last.txt` de NT8. |
| `tools/build_release.py` | Arma la release líquida: UN Parquet de ticks por activo, sólo sesiones con contrato líquido elegido causalmente. |
| `tools/build_research_history_ledger.py` | Ingesta retroactiva al Hipocampo durable: hipótesis de research ya cerradas o falsadas. |
| `tools/build_spec_preview.py` | Vista previa CIEGA de una especificación de entradas, para revisión visual antes de correr (Nico confirma). |
| `tools/build_tbz_e2_layer.py` | Capa TBZ-E2 para el visor unificado: TODA la lógica medida, sobre el gráfico continuo de 25 ticks. |
| `tools/build_viewer.py` | build_viewer.py — exporta un STORE a un bundle para el visor v2 (F6.5). |
| `tools/build_zone_def_batch.py` | Tanda ✓/✗ para validar definiciones de zona de IPC (target-free, a ciegas). Diseño: DISENO_IPC_ABANICO_DE_MECANISMOS_20260927.md §5. |
| `tools/builder_v2_validacion_20261203.py` | BUILDER_V2_VALIDACION (EF3): los 14 mecanismos del Builder SQX V2 en EURUSD H1, 2012-01 → 2026-09, meses DESC de A5. |
| `tools/buscar_mesetas_decorrelacionadas.py` | Escaneo de pares de meseta amplia decorrelacionados, mapa causal de regímenes y benchmark del generador (2026-12-08). |
| `tools/c2vz_globex_20261130.py` | C2VZ_GLOBEX (EF3, sólo meses REP de A5): la señal C2_VZ llevada dentro de la sesión CME, de la apertura de Globex a la apertura regular. |
| `tools/c2vz_globex_holdout_a6.py` | C2VZ_GLOBEX_HOLDOUT_A6: lectura informativa (HOLDOUT-A6 §A6-2) del HOLDOUT A5 de C2VZ_GLOBEX (familia C2VZ_INTRADIA), roll ajustado. |
| `tools/c2vz_intradia_20261130.py` | C2VZ_INTRADIA (EF2, sólo meses DESC de A5): ¿la ventaja de C2_VZ se cobra en la sesión regular o de noche? y versión intradía. |
| `tools/calibrar_confianza_v3.py` | CLI del Calibrador Histórico de Canastas por Nivel de Confianza (V3). |
| `tools/calibrar_generador_a5.py` | Calibración causal del Generador de Regímenes bajo `HOLDOUT-A5` (2019-07 .. 2026-09). |
| `tools/calibrate_hftzones_universal_profiles.py` | Perfiles escalados de HFTZones (motor NQ congelado) para todos los activos. **Target-free**: solo ticks. |
| `tools/camp001_dryrun.py` | Dry run de CAMP-001 — SIN acceso a retornos ni P&L. |
| `tools/camp001_integrity.py` | CAMP-001 A3 — INTEGRIDAD ANTES DE ABRIR. |
| `tools/camp001_preflight.py` | CAMP-001 A1 — PREFLIGHT. Resuelve la configuración EFECTIVA y la contrasta |
| `tools/camp001_report.py` | CAMP-001 A4 — REPORTE EN UNIDADES DE EDGE. |
| `tools/camp001_run.py` | CAMP-001 A2 — EJECUCIÓN INMUTABLE. |
| `tools/campaign_ticks_multi.py` | Campaña multi-instrumento sobre ticks (5 familias x 4 variantes x 5 instrumentos = 100 pruebas). |
| `tools/campaign_ticks_multi_rerun.py` | Re-corrida CORREGIDA de F3/F4 de la campaña multi-instrumento (bug de apertura RTH, 2026-09-23). |
| `tools/canasta.py` | Canasta de estrategias de régimen (edgelab/funnel/canasta.py): estado, altas desde el embudo, operaciones forward y retiros. |
| `tools/canasta_amplia.py` | CANASTA-AMPLIA (2026-11-27): la ventaja medida a nivel canasta, donde el N de operaciones y el N de estrategias se suman |
| `tools/canasta_banco.py` | Corre el evaluador que agrupa la canasta de mercados contra E0 en el banco de señales plantadas (2026-12-11). |
| `tools/canasta_correlacion.py` | CANASTA-CORRELACION (2026-11-20): correlación diaria y mensual entre A20, T, R, Z-banda y RQ5 (fábricas, R neto) y la canasta |
| `tools/canasta_estatica_ledger.py` | Libro de la canasta estática PREAPERTURA-ES, PREAPERTURA-NQ, DRC-YM-4. |
| `tools/canasta_global.py` | CANASTA-GLOBAL en tandas paralelas (docs/research/canasta_global_20261108/PREREGISTRO.md). |
| `tools/canasta_orb.py` | CANASTA-ORB: selección por estabilidad en sub-bloques, correlación y diversificación, con el nulo de la selección completa. |
| `tools/canasta_v3_holdout.py` | Holdout de la canasta v3 (ACTA_APERTURA_V3_20261102.md). Cada regla con su celda, cortes y tope congelados, sobre el dataset |
| `tools/canastas_vigentes.py` | Documento único y auditable de las canastas vigentes (pedido de Nico, 2026-11-17: «subí las canastas a donde se lean y puedan auditar»). |
| `tools/candidata_referencia.py` | Referencia Python de una variante FundedSync tal como la corre `EdgeLabCandidataFS` en NT8 (para la paridad). |
| `tools/carril2.py` | CARRIL2-LOTE1: IBS+VIX, Double Seven, Turnaround Tuesday y cambio de mes sobre el motor de barras calibrado |
| `tools/carril2_canonica_h3_20261127.py` | CARRIL2-CANONICA-H3: Reconciliación descriptiva (#7 de PLAN_ESPIRAL_20261127.md) entre OPS_H3_PLACEBO y OPS_LOTE1/2. |
| `tools/carril2_cierre.py` | CARRIL2-CIERRE (pre-registro docs/research/carril2_20261119/PREREGISTRO_CIERRE.md): las reglas del lote 1 entrando a las 15:56 (cierre RTH) |
| `tools/carril2_crash.py` | CARRIL2-CRASH (pre-registro docs/research/carril2_20261119/PREREGISTRO_CRASH.md): IBS, Double Seven y pico de VIX con el filtro «no comprar con |
| `tools/carril2_emd_20261127.py` | CARRIL2-EMD: Transferencia congelada de Carril 2 a E-mini S&P MidCap 400 (EMD, M1 NT8, 2006–2026-09). |
| `tools/carril2_etf.py` | CARRIL2-ETF (pre-registro docs/research/carril2_etf_20261209/PREREGISTRO.md): las reglas de Carril 2, congeladas, en 21 ETF que |
| `tools/carril2_extension.py` | CARRIL2-EXTENSION (2026-11-26): las definiciones de Carril 2 (lotes 1 y 2) hasta 2026-09-30 con `tools/carril2.py::correr` sin |
| `tools/carril2_multiclase_20261130.py` | CARRIL2_MULTICLASE: reglas congeladas de Carril 2 (IBS, D7, TT, TOM) en ETF de tasas, materias primas y FX, en exceso de caja. |
| `tools/carril2_vol_local_20261127.py` | CARRIL2-VOL-LOCAL: Corrección K61 de volatilidad implícita local en C2_VBB, C2_VZ y C2_EVRP. |
| `tools/cartera_cripto_binance.py` | NUEVO FRENTE CRIPTO (2026-11-26): Descarga historica limpia de Binance Futures USDT-M (2020-09 -> 2026-09, |
| `tools/cartera_debil_banco.py` | ¿Una cartera de muchas ventajas débiles, elegidas por valor esperado con prior y sin confirmación, gana neto en el forward? |
| `tools/cartera_diaria.py` | Ciclo diario de la cartera viva (docs/CARTERA_VIVA.md). Lo corre el Debian después del cierre de CME (timer |
| `tools/cartera_gestion_analisis.py` | Lectura de RESULTADOS_GESTION.json (kernel Kaggle edgelab-cartera-gestion-20261125) con el criterio pre-registrado |
| `tools/cartera_lucid.py` | Cartera Lucid inverso-volatilidad (plan `docs/research/cartera_lucid_20261125/PLAN.md`). |
| `tools/cartera_matriz_diaria.py` | Matriz diaria de P&L por estrategia y activo, 1 micro, costos canónicos de micros (pre-registro |
| `tools/cartera_nov.py` | Cartera con el período nuevo (pre-registro docs/research/cartera_20261116/PREREGISTRO.md, 2026-11-16). |
| `tools/cartera_nov_analisis.py` | Análisis de la cartera del período nuevo (pre-registro docs/research/cartera_20261116/PREREGISTRO.md). |
| `tools/cartera_operativa_20261127.py` | PLAN_ESPIRAL #6: Cartera Operativa Calibrada en Vivo por Cuenta + Protocolo Congelado de Forward. |
| `tools/cartera_pilares_20261212.py` | Síntesis de cartera multi-pilar (`IBS` + `TEMPORADA_RESULTADOS` + `Cripto Combo 1D+4H`). |
| `tools/cartera_provisional_r2_20261212.py` | Cartera débil provisional, segunda versión (2026-12-12): la regla final (RESULTADO_R6 y R7, tope con holgura 1,44) aplicada a |
| `tools/cartera_tanda4.py` | Tanda 4 (pre-registro docs/research/cartera_20261116/PREREGISTRO_TANDA4.md). |
| `tools/cartera_v2_forward.py` | Seguimiento forward de la cartera v2 con e-proceso (pre-registro docs/research/cartera_20261116/PREREGISTRO_FORWARD_V2.md). |
| `tools/carteras_locales_correlacion.py` | CARTERAS-LOCALES-CORRELACION (2026-11-26): correlación y curvas de capital de las carteras de la sesión local (INTRADIA8, INTERDIA3, |
| `tools/catalogo_calendario_20261212.py` | Parte de calendario del catálogo de condiciones (2026-12-12), sin datos de mercado. |
| `tools/censo_es_nq.py` | CENSO DE INTEGRIDAD para `es_full_ticks` y `nq_ticks_clean`. |
| `tools/censo_integridad.py` | CENSO DE INTEGRIDAD — todos los días de todos los parquets. |
| `tools/censo_prop_swing_intradia.py` | Censo Unificado Swing + Intradia y Evaluador de Cuentas Prop (FTMO Swing + Lucid). |
| `tools/censo_zonas_nq.py` | Censo target-free de zonas HFT sobre NQ, con barrido de umbrales gratis. |
| `tools/check_installed_core.py` | Core-only installed-wheel smoke; no Arrow, CUDA, network or market data. |
| `tools/check_installed_kaggle_quality.py` | Installed wheel functional smoke: invented timestamps only, no network/prices. |
| `tools/check_installed_runtime.py` | Installed-wheel import smoke. No market-data read; run outside source tree. |
| `tools/check_modules.py` | Valida config/modules.json contra el arbol real del repo y genera docs/MODULES.md. |
| `tools/check_nt8_cs.py` | Verifica un `.cs` de NinjaScript antes de instalarlo en NT8. |
| `tools/check_remote_metadata.py` | (sin docstring) |
| `tools/check_research_data_gate.py` | Check pinned eligibility metadata only. Never opens market-data source files. |
| `tools/cierre.py` | Cierre de un turno de trabajo en UN comando (AUTOMATIZACION_PROCESOS_20261111 C3): regenera todos los archivos generados y |
| `tools/cobertura_release_preholdout.py` | Cobertura por activo del release líquido de Kaggle hasta la apertura del holdout, desde su índice de sesiones (sin ticks). |
| `tools/commodities_intradia_20261217.py` | COMMODITIES_INTRADIA_20261217: relevo Londres–NY en CL, HG y SI (idea ID05 de Gemini); ID27, ID60 e ID61 se contaron y quedaron |
| `tools/comparar_candidata.py` | Compara una corrida de `EdgeLabCandidataFS` en NT8 contra la referencia Python (`tools/candidata_referencia.py`). |
| `tools/compare_session_parity.py` | Comparador de paridad por sesion CME, con veredictos separados por capa. |
| `tools/compilar_nt8_cs.py` | T6 — gate REAL de compilación de un NinjaScript. Sin abrir NinjaTrader. |
| `tools/compile_emacorridortrendvol.py` | (sin docstring) |
| `tools/confianza_sin_forward.py` | CONFIANZA-SIN-FORWARD (pre-registro docs/research/confianza_sin_forward_20261127/PREREGISTRO.md): subir o bajar la confianza en |
| `tools/confirmar_no_defiende.py` | Análisis CONGELADO de la confirmación «el cluster HFT grande no defiende» (docs/research/hft_clusters_u1_20261110/CONFIRMACION_NO_DEFIENDE.md). |
| `tools/confluencia.py` | CONFLUENCIA (pre-registro docs/research/confluencia_20261119/PREREGISTRO.md): señales intradía con bruto real (SOM, Franklin, FM1, FM2, |
| `tools/contexto_vivo.py` | Genera o verifica `docs/ESTADO_VIVO.md`, el snapshot compacto de contexto (<= 150 lineas). |
| `tools/contraccion_empirica.py` | Paso 2 de docs/research/urgencia_vs_evidencia_20261117/PROPUESTA.md: contracción empírica por selección (edgelab/research/contraccion.py) |
| `tools/contraste_iv_05.py` | Una sola lectura DESC. No accede a REP. Ver PREREGISTRO. |
| `tools/convert_l2_to_parquet.py` | Batch conversion script for CME Level 2 depth CSV files to compressed Parquets. |
| `tools/correlacion_nominadas.py` | Correlación entre las 12 nominadas al holdout + U1-CRUZADO, con su P&L CAUSAL de DESC + réplica (nunca el holdout). |
| `tools/correlaciones_vias_20261129.py` | Correlaciones mensuales entre las patas de las vías de rentabilidad (sólo días DESC+REP de A5; nada del HOLDOUT, EMBARGO ni TERMINAL). |
| `tools/correr_gates.py` | Corre los gates de paridad de todos los oráculos y clasifica los FAIL. |
| `tools/corrida_mecanismos_v5.py` | Corrida de CATALOGO_MECANISMOS_V5 (pre-registro `docs/research/catalogo_mecanismos_v5_20261208/PREREGISTRO.md`, enmienda 2). |
| `tools/corridor_anchors.py` | Anclas del sector de volumen de EmaCorridorTrendVol (espejo en Python de ComputeAnchors del indicador de NT8). |
| `tools/corridor_hft_census/build_census_script.py` | Arma el kernel de Kaggle del censo corredor x HFT: Pasada 2 + DET_NT8 + dev addon (sin main_dev) + port HFT Flat + census_addon. |
| `tools/corridor_hft_census/census_addon.py` | (sin docstring) |
| `tools/corridor_pass2/build_dev_script.py` | Construye el script de Kaggle de la Adenda D: Pasada 2 (sin su main) + variante de detector DET_NT8 + adenda + main_dev(). |
| `tools/corridor_pass2/corridor_dev_events_addon.py` | (sin docstring) |
| `tools/corridor_pass2/dev_filters_analysis.py` | Adenda D — analisis local de la tabla de eventos de desarrollo (ES, 299 sesiones). |
| `tools/corridor_pass2/edgelab_es_corridor_pass2_falsification_v4_sym.py` | EDGELAB — PASADA 2: BATERÍA COMPLETA ANTI-OVERFIT Y FALSACIÓN DE FALSOS EDGES |
| `tools/corridor_pass2/ema_corridor_trend.py` | EmaCorridorTrend v4.0 — Detector de Zonas y Corredores Tendenciales Estables sobre EMA. |
| `tools/cosecha_pozo.py` | Cosecha del pozo de pistas vivas (pre-registro docs/research/cosecha_pozo_20261117/PREREGISTRO.md, 2026-11-17). |
| `tools/cripto_cm4_pre_2017_2020_20261128.py` | CRIPTO-CM4-PRE-2017-2020: Prueba Pre-Muestra de CM4_Flow_Efficiency_14d en Binance Spot (2017-08 -> 2020-12). |
| `tools/cripto_deadband_v2.py` | CRIPTO_DEADBAND_V2 (pre-registro: docs/research/cripto_deadband_v2_20261206/PREREGISTRO.md). |
| `tools/cripto_funding_carry_20261127.py` | CRIPTO-FUNDING-CARRY-PIT: Carry de funding 8h, choques y crowding en 226 perpetuos PIT (2021-2026-09). |
| `tools/cripto_microestructura_20261128.py` | CRIPTO-MICROESTRUCTURA-PIT: 4 Mecanismos Estructurales No-OHLC en 226 Perpetuos PIT (2021 -> 2026-09). |
| `tools/cripto_ofi_20261127.py` | CRIPTO-OFI-PIT: Flujo de Ordenes Taker Buy/Sell (No-OHLC) en 226 Perpetuos PIT (2021-2026-09). |
| `tools/cripto_ofi_pre_2017_2020_20261128.py` | CRIPTO-OFI-PRE-2017-2020: Confirmacion Pre-Muestra de Flujo Taker (OFI1 y OFI_Canasta) en Binance Spot (2017-08 -> 2020-12). |
| `tools/cripto_oi_posicionamiento_20261205.py` | CRIPTO_OI_POSICIONAMIENTO: Open Interest + Top-Trader L/S + Retail Crowding en Perpetuos USDT-M PIT (no-OHLC). |
| `tools/cripto_pit.py` | CRIPTO-PIT (2026-11-27): universo punto en el tiempo de perpetuos USDT-M de Binance y réplica de las 3 reglas cripto de la |
| `tools/cripto_pit_v2.py` | CRIPTO-PIT v2 (2026-11-27): Universo PIT limpio + correccion del bug de neutralizacion + 5 mecanismos de baja rotacion. |
| `tools/cripto_pit_v3.py` | CRIPTO-PIT v3 (Pre-registrado): Microestructura Basis (premiumIndexKlines) + Beta-Neutralizacion + 5 Mecanismos Escalonados. |
| `tools/cripto_pre2021_universo_completo.py` | CRIPTO_PRE2021_UNIVERSO_COMPLETO (pre-registro: docs/research/cripto_pre2021_universo_completo_20261206/PREREGISTRO.md). |
| `tools/cripto_prop_hyro_1h_20261215.py` | Diagnóstico de CRIPTO_PROP_HYRO (no cuenta pruebas ni cambia su veredicto): el mínimo del día medido con velas de 1 h en vez de acotado. |
| `tools/cripto_prop_hyro_20261215.py` | CRIPTO_PROP_HYRO (2026-12-15): el CRIPTO_COMBO congelado, con sólo monedas operables en Bybit, costos de Bybit y las reglas de HyroTrader. |
| `tools/cripto_taker_auditoria_20261216.py` | CRIPTO_TAKER_AUDITORIA (2026-12-16): XS_TAKER_FLOW_7D_DB congelada, con universo limpio, funding real, deriva y monedas de Bybit. |
| `tools/cripto_terminal.py` | Cartera cripto congelada en TERMINAL (>= 2026-10-01) y su forward: arma el kernel, lo lanza en Kaggle y trae el resultado. |
| `tools/cripto_terminal_descarga.py` | Baja a la carpeta SELLADA los zips públicos de Binance UM (klines 1d y 4h, fundingRate) de los meses TERMINAL (>= 2026-10). |
| `tools/cripto_v3_2019.py` | CRIPTO-V3-2019 (pre-registro docs/research/cripto_v3_2019_20261127/PREREGISTRO.md): la canasta CRIPTO-PIT v3, sin cambios, en el |
| `tools/cripto_xsmom_spot_2017_2019.py` | CRIPTO-XSMOM-SPOT-PRE: CR3_XSMOM_21d_Stag5d y CR3_XSMOM_BetaNeut_Stag5d en Binance Spot (2017-08 → 2019-08). |
| `tools/cubos_regimen.py` | Cubos de operaciones para buscar regímenes offline (`edgelab/research/regimen_offline.py`). |
| `tools/curvas_confirma_forward.py` | Curvas de las canastas que confirman en HOLDOUT A5 o van a forward (lee series ya publicadas; no abre nada). Uso: PYTHONPATH=. python tools/curvas_confirma_forward.py |
| `tools/daily_data_health.py` | Chequeo diario de datos (R0: captura continua). Detecta que la captura se haya cortado y que el respaldo de L2 este al dia. |
| `tools/data_catalog_build.py` | Construye el catálogo legible (docs/data_catalog) desde el inventario crudo. |
| `tools/data_curate.py` | Selección de datos APROBADOS para análisis: aplica reglas fijas, por sesión, al catálogo y escribe docs/data_catalog/{curated.json,CURATED.md,REEXPORT.md}. |
| `tools/data_find.py` | Responde «¿qué datos hay de X entre estas fechas y de dónde los saco?» usando docs/data_catalog/catalog.json. |
| `tools/data_inventory.py` | Inventario crudo de TODOS los datasets propios de Kaggle: lista de archivos, textos pequeños (README, manifiestos) y un escaneo de cada parquet de ticks |
| `tools/data_resolver.py` | Genera docs/data_catalog/RESOLVER.json: UNA respuesta por (instrumento, sesión) — qué dataset/archivo/contrato leer y |
| `tools/datos.py` | Acceso estándar a los datos de research fuera de Kaggle: un nombre, una ruta canónica local, verificación contra el origen. |
| `tools/deep_falsification_probe.py` | tools/deep_falsification_probe.py |
| `tools/demo_vectorbt_zones.py` | Demo end-to-end (F8): estrategia vectorbt que combina zonas de 2+ indicadores |
| `tools/deploy_nq_25t_bundle.py` | Deploy NQ 25-tick candles and HFT certified zones (5,438 zones) to viewer bundles. |
| `tools/deriva_apertura_europea_20261217.py` | DERIVA_APERTURA_EUROPEA_20261217: compra índices US (micros) de 01:30 a 03:30 NY tras una venta en la sesión regular previa. |
| `tools/deriva_bots.py` | Deriva entre los bots del repo y lo instalado en NT8, MT5 y cTrader de esta PC. |
| `tools/desarrollo_en_r.py` | Desarrollo en R (Nico 2026-11-02): las 16 reglas del holdout (12 nominadas + U1-CRUZADO + 3 forzadas) re-corridas sobre DESC y réplica |
| `tools/descargar_primas_diarias.py` | Capa 1 de FABRICA_PRIMAS_PROP: descarga series diarias limpias FX G10 y ETFs macro (< 2026-10-01). |
| `tools/descargar_primas_forward.py` | Descarga con procedencia de las series diarias de la fábrica de primas (REENCAUCE 2026-12-08, acción 1). |
| `tools/detectores/piloto_adaptativo.py` | Piloto de detectores sobre paneles artificiales (plan: docs/research/OPUS_DETECTOR_ADAPTATIVO_V2.md). |
| `tools/dia_tendencia.py` | Día de tendencia: predictores causales NUEVOS, E0 sin retornos de estrategia (pre-registro docs/research/dia_tendencia_20261118/PREREGISTRO.md). |
| `tools/diag_caida_2026.py` | DIAG-CAIDA-2026 (pre-registro `docs/research/caida_2026_20261125/PREREGISTRO_DIAG_CAIDA_2026.md`, contado: 10 pruebas). |
| `tools/diagnose_es_context_intervals_20260929.py` | (sin docstring) |
| `tools/diagnostico_decaimiento_temporal.py` | tools/diagnostico_decaimiento_temporal.py |
| `tools/diagnostico_grilla.py` | Diagnóstico de mecanismo de una grilla y de episodios (K55/K56): imprime las líneas «Diagnóstico de grilla:» y «Episodios:» que todo |
| `tools/discovery_audit_report.py` | Convierte los JSON de auditoría (artifacts/discovery/audit/audit_*.json) en tablas Markdown. Descriptivo: no excluye nada. |
| `tools/discovery_cache.py` | Arma el caché (barras + filas de ejecución) y la auditoría de datos de uno o más activos. Una sola lectura de ticks para todas las familias. |
| `tools/discovery_scan.py` | Barrido de descubrimiento sobre un activo o un grupo de activos pre-fijado. Pasos: tensores -> (calibrar) -> barrer en D0 -> replicar en D1 (D2 sellado) -> registrar. |
| `tools/diversificacion_ortogonal_20261213.py` | Prueba pre-registrada de 14 celdas ortogonales multi-activo y mayor frecuencia (`DESC + REP` de A5). |
| `tools/docs_index.py` | Genera docs/INDEX.md y docs/INDEX.csv: catalogo de toda la documentacion del repo, por familia, con fecha, estado y titulo. |
| `tools/dos_meses_tercero.py` | DOS_MESES_TERCERO (EF2, sólo DESC de A5): ¿lo que se ve increíble en dos meses de backtest conserva algo en el tercero? |
| `tools/download_options_gex_history.py` | Downloads canonical historical options chains and computes daily GEX history (SPY / QQQ). |
| `tools/dukascopy_descarga.py` | Descarga autónoma de ticks de Dukascopy por HTTP (sin JForex; corre en el Debian). Formato público del datafeed: |
| `tools/dukascopy_diario.py` | Descarga diaria de Dukascopy para el embudo (la corre edgelab-datos-dukascopy.timer en el Debian). |
| `tools/dukascopy_m1_indices_eval.py` | Consolida los CSV M1 diarios de Dukascopy (`E:\dukascopy_desarrollo\<INST>\m1\`) a parquet dev |
| `tools/dukascopy_sondeo_cobertura.py` | Sondeo de cobertura M1 de Dukascopy (2026-12-11, item 11 del plan): primer día con velas y densidad por trimestre. |
| `tools/dukascopy_velas_m1.py` | Velas M1 BID y ASK de Dukascopy por día (datafeed público, 1 archivo por día y lado), sólo desarrollo (< 2026-10-01). |
| `tools/edge_brain_cli.py` | Command-line interface for the Edge Discovery Brain. |
| `tools/edge_brain_load_data_perf.py` | Carga en el Edge Brain (hipocampo durable, append-only y encadenado por hash) el aprendizaje de la corrida GEX-1 de Kaggle del 2026-10-05: |
| `tools/edge_brain_load_speed_pins_20261012.py` | Carga en el Edge Brain (append-only, idempotente) los aprendizajes de 2026-10-12: perfil a escala real, manifiesto de lanzamiento, estadísticos por construcción y fallos silenciosos en Kaggle. Lecciones solo PROPOSED/LOW |
| `tools/edgelab_catalog.py` | Read-only repository navigation. No market data, network or module imports. |
| `tools/edgereplica_usatech.py` | EdgeReplica (60 reglas) sobre USATECH CFD Dukascopy M1 bid/ask. Pre-registro: docs/research/edgereplica_usatech/PREREG.md. |
| `tools/edges_probables.py` | Edges probables: nivel OPERATIVO (PROBABLE / POSIBLE / PISTA) y tamaño por probabilidad posterior, calculado del libro de evidencia. |
| `tools/ema_calibrate_screens.py` | Calibra el detector de zonas EMA-estables contra las capturas del usuario (1 píxel ≈ 1 barra de 25 ticks; escala ajustada con la propia EMA dibujada). |
| `tools/ema_digitize.py` | Digitaliza capturas de NinjaTrader (velas rojo/verde, EMA naranja, línea azul del usuario) a series por columna de píxeles. |
| `tools/ema_feedback_lines.py` | Mide las líneas azules de las capturas del usuario (22-31): extensión, pendiente, desplazamiento en ATR, toques, distancia media y máxima al precio. Sirve para calibrar qué líneas el usuario considera buenas o malas. |
| `tools/ema_post_zone.py` | EMAZ-D3 — volumen tras el fin de la zona CON la corrección del sesgo: referencia en la barra de ruptura (conocida en tiempo real) y control emparejado por el contramovimiento previo. |
| `tools/ema_spot_t2.py` | EMA 200/500/2000 de MGC reproducida en XAU/USD spot (enmienda P1 §4.2): prueba primaria T2 (información direccional bruta por horizonte, sin SL/TP). |
| `tools/ema_zones_study.py` | Descriptivo (NO es una prueba de hipótesis): ¿cómo se comporta el detector de zonas EMA-estables en la HISTORIA de NQ (25 ticks, EMA 200, sesiones aprobadas hasta 2026-09-30)? |
| `tools/emaalign_stage1.py` | EMA-ALIGN etapa 1 (manifiesto docs/research/EMAALIGN_ESTRATEGIA_MANIFIESTO_20261007.md): EMA 200/500/2000 en 2t, 54 celdas, tick a tick. |
| `tools/emaalign_stage2.py` | EMA-ALIGN análisis (manifiesto docs/research/EMAALIGN_ESTRATEGIA_MANIFIESTO_20261007.md). |
| `tools/emasep_stage1.py` | EMA-SEP etapa 1 (manifiesto docs/research/EMASEP_CONTRA_MANIFIESTO_20261007.md): contrarian por separacion de 3 EMAs, 10t. |
| `tools/emasep_stage2.py` | EMA-SEP análisis (manifiesto docs/research/EMASEP_CONTRA_MANIFIESTO_20261007.md + enmienda de agotamiento). |
| `tools/embudo_correr.py` | Corre el embudo automático sobre una o más campañas hasta que terminan o quedan esperando datos del holdout (mismo código que |
| `tools/embudo_simulacion_potencia.py` | Simulación con verdad conocida: ¿cuántos edges reales confirma cada diseño de decisión y cuántos falsos deja pasar? |
| `tools/embudo_sistema.py` | Tablero ejecutable del Sistema de 4 Compuertas (EdgeLab 2026-12-03). |
| `tools/emisor_senales_nt8.py` | Emisor de Señales y Validador de Paridad para NinjaTrader 8 (`EdgeLabSpiralBasketExecutor.cs`, 2026-10-29). |
| `tools/empaquetar_dukascopy_jforex.py` | Empaqueta una descarga JForex de Dukascopy (<SIM>/ticks/YYYY-MM-DD.bin, 32 B big-endian) en parquet para Kaggle, día por día |
| `tools/eod_momentum_m1.py` | EOD_MOM_M1 (2026-12-05): momentum de la última media hora (Gao, Han, Li y Zhou 2018) re-medido sobre M1 largo de NT8 con el motor |
| `tools/equity_pistas.py` | Curvas de equity IS + OOS de las celdas congeladas (pistas/candidatas) de campañas del embudo (2026-11-01, pedido de Nico: «de las |
| `tools/equivalence_check.py` | Mide qué tan buen sustituto es una serie de ticks de otra fuente (p. ej. spot XAU/USD de Dukascopy) para la EMA 200/500/2000 de barras de 25 ticks de MGC. |
| `tools/equivalence_m1_gc.py` | Equivalencia de M1 spot (Dukascopy) con GC para horas fijas. Umbrales en docs/research/equivalence_20261004/PREREGISTRO_EQUIVALENCIA_M1.md. |
| `tools/es_escalonadas_outcomes.py` | ES-ESCALONADAS outcomes — docs/research/MANIFIESTO_ES_ESCALONADAS_OUTCOMES_20260930.md (OK de Nico 30/09). |
| `tools/es_escalonadas_v2.py` | ES-ESCALONADAS v2 — docs/research/MANIFIESTO_ES_ESCALONADAS_V2_20260930.md (OK de Nico 30/09, enmienda 100 celdas). |
| `tools/es_ipc_tick_support.py` | Frozen ES families on UTC-day 25-record bars; no return labels or L2 claims. |
| `tools/escalera_candidatos_20261022.py` | Aplica la escalera del embudo (edgelab/funnel/escalera.py) a los dos candidatos reales del sprint 20-22/10, con costos canónicos. |
| `tools/escalonadas_det.py` | Zonas escalonadas de ES (familias PLANAS y EMPINADAS) con su vela de DETECCIÓN en tiempo real. |
| `tools/escalonadas_exact4.py` | Exact-four completed-bar geometry. No backfill, fills or price outcomes. |
| `tools/escalonadas_posicion_visual.py` | Posición visual del visor (SL fijo en ticks, TP en R, BE en R) sobre las zonas escalonadas — exploración de Nico 30/09. |
| `tools/espejo_cont_100t.py` | ESPEJO-CONT-100T-FILTROS — pedido de Nico 28/09 (corrida en Kaggle, datos Lucid). |
| `tools/espejo_cont_tpsl.py` | ESPEJO-CONT-TPSL — OK de Nico 28/09. Manifiesto: docs/research/MANIFIESTO_ESPEJO_CONTINUACION_TPSL_20260928.md |
| `tools/espejo_curva.py` | Diagnóstico de la curva de ESPEJO-MACRO al 75 % (2026-09-27, pedido de Nico: «¿la curva parece pareja?»). |
| `tools/espejo_gc_p1p2.py` | Candidato GC (reversión tras el espejo) — controles P1 y P2 pedidos por el auditor (062/063), OK de Nico 29/09. |
| `tools/espejo_macro.py` | ESPEJO-MACRO: el espejo de impulsos grandes en velas de tiempo (5 y 15 min), SPY descubre y ES replica. |
| `tools/espejo_macro_10t_nq.py` | Candidatos a espejo en velas de 10 ticks de NQ, para clasificar a ojo. |
| `tools/espejo_mas_alla.py` | ESPEJO-MÁS-ALLÁ, Fase 0 (manifiesto `docs/research/MANIFIESTO_ESPEJO_MAS_ALLA_BORRADOR_20260927.md`). |
| `tools/espejo_nico_descubrimiento.py` | ESPEJO-NICO-100T — descubrimiento (OK de Nico 28/09). Manifiesto: docs/research/MANIFIESTO_ESPEJO_SEMEJANZA_NICO_100T_20260928.md |
| `tools/espejo_null_control.py` | Control empírico del nulo de CONT/REV (pedido de Nico 28/09, Kaggle). |
| `tools/espejo_nulo_sintetico.py` | Auditoría 056 §4/§6: ¿es P(completar)=f el nulo correcto con velas 100t, toque por mecha y horizonte censurado? |
| `tools/espejo_rev_100t.py` | ESPEJO-REV-100T — pedido de Nico 28/09 (Kaggle, datos Lucid). Manifiesto: docs/research/MANIFIESTO_ESPEJO_REV_100T_20260928.md |
| `tools/espejo_semejanza.py` | ESPEJO-SIM: ¿la vuelta que se parece al impulso (velocidad y forma de las ondas) completa el espejo? |
| `tools/espejo_semejanza_diag.py` | Diagnóstico target-free de la semejanza v1 vs v2 de ESPEJO-IND (2026-09-27). Sin desenlaces ni P&L. |
| `tools/espejo_semejanza_nico.py` | Semejanza «a lo Nico» entre la ida A→B y la vuelta, validada contra sus órdenes por tandas de a tres (target-free). |
| `tools/espejo_vollimp.py` | ESPEJO-VOLLIMP-100T — descubrimiento (OK de Nico 28/09). Manifiesto: docs/research/MANIFIESTO_ESPEJO_VOLUMEN_LIMPIEZA_100T_20260928.md |
| `tools/espiral_fase2_sintesis_20261127.py` | ESPIRAL-FASE2-SINTESIS: Síntesis descriptiva Multi-Frente Fase 1 + Fase 2 (estrictamente DESC+REP; HOLDOUT A5 sellado). |
| `tools/espiral_sintesis_20261127.py` | Espiral Fase 1 — Síntesis de correlación, N_eff y potencia K27 en DESC+REP (HOLDOUT A5 100% sellado). |
| `tools/estabilidad_cartera.py` | ESTABILIDAD-CARTERA (2026-11-26): caída del final de las carteras INTRADIA8/INTERDIA3, mitigaciones declaradas (inverso de |
| `tools/estado.py` | estado.py — UN comando que dice dónde estás parado. Correlo al abrir sesión. |
| `tools/estado_produccion.py` | Estado de producción: cuentas prop/demo, bot de cada una, reglas y auditorías de ejecución. |
| `tools/estudio_asignacion_riesgo.py` | Estudio Empírico de Asignación de Riesgo por Operación y Cartera Multi-Estrategia (2026-12-07). |
| `tools/eurusd_escalonadas_grid.py` | EURUSD-ESCALONADAS-ESCALAS — docs/research/eurusd_escalonadas_20261021/MANIFIESTO_EURUSD_ESCALONADAS_ESCALAS_20261021.md |
| `tools/evaluador/kaggle.py` | Empaqueta y lanza el evaluador de fuentes v3 congelado en Kaggle (kernel privado, sin internet ni GPU, cuentas |
| `tools/evaluador/lanzamiento.py` | Lanzamiento congelado del evaluador de fuentes v3 (plan: docs/research/OPUS_EVALUADOR_FUENTES_V1_PLAN.md). |
| `tools/evaluador/leer.py` | Lectura del evaluador de fuentes v3, fijada antes de ver resultados (plan: OPUS_EVALUADOR_FUENTES_V1_PLAN.md). |
| `tools/evaluar_agt_profundizacion_20261214.py` | Evaluación sin sesgos (DESC primero, REP congelado condicional) — `agt_profundizacion_20261214`. |
| `tools/evaluar_agt_tier1_desc_20261214.py` | Evaluación pre-registrada en DESC (< 2026-04-01) de los indicadores AGT Lite (#21, #25, #26, #33, #49). |
| `tools/evaluar_bots_descargas_hftcode.py` | Forensic Code Audit & Full EdgeLab Validation Chain for the 3 Downloaded HFTCode Bots: |
| `tools/evaluar_cobertura_cola_y_ibs_no_equity_20261214.py` | Campaña COBERTURA_COLA_IBS_20261214: IBS U20 en 6 ETFs no-equity + sizing dinámico VIX causal sobre IBS_11ETF. |
| `tools/evaluar_combinacion_terminal_20261206.py` | Evaluacion unica en TERMINAL (2026-10-01 -> 2026-11-23) de 70% Carril2_Sell15 + 30% INTRADIA8. |
| `tools/evaluar_cripto_mn_4h1d_20261214.py` | Campaña CRIPTO_MN_4H1D_20261214: evaluación causal DESC (+ REP condicional) de 3 factores cross-sectional dollar-neutral. |
| `tools/evaluar_cripto_mn_baja_rotacion_20261214.py` | Campaña CRIPTO_MN_BAJA_ROTACION_20261214: 3 factores 4H/1D dollar-neutral con banda muerta de ranking (top-6 / hold<=12). |
| `tools/evaluar_cripto_mn_ortogonal_db_20261214.py` | Campaña CRIPTO_MN_ORTOGONAL_DB_20261214: 2 factores ortogonales 4H/1D (Ticket Size 7d y Skew 14d) con banda muerta. |
| `tools/evaluar_cripto_taker_flow_7d_rep_20261214.py` | Lectura única congelada en `REP` A5 de `XS_TAKER_FLOW_7D_DB` (`CRIPTO_MN_BAJA_ROTACION_20261214`). |
| `tools/evaluar_defensivo_no_equity_20261214.py` | §1.4 — Evaluación pre-registrada de `TOM_DURACION_4` y `PRE_FOMC_NO_EQUITY_6` (`DESC + REP` de A5). |
| `tools/evaluar_flujos_primas_20261214.py` | Campaña FLUJOS_PRIMAS_20261214: flujos forzados y primas económicas multi-día (DESC primero, REP condicional). |
| `tools/evaluar_holdout_a5_segundo_intento.py` | Evaluación única confirmatoria en HOLDOUT A5 de `T3_2A_SEGUNDO_INTENTO_NQ` (2018-01 .. 2026-09). |
| `tools/evaluar_holdout_a5_zgap_m15.py` | Evaluación única confirmatoria en HOLDOUT A5 de `ZONAS_GAPS_M15` (`NQ` M15, 2018-01 .. 2026-09). |
| `tools/evaluar_holdout_a6_cripto_taker_flow_7d_20261214.py` | Lectura única HOLDOUT A5 (A6-2) de `XS_TAKER_FLOW_7D_DB` estrictamente causal (`CRIPTO_MN_BAJA_ROTACION_20261214`). |
| `tools/evaluar_holdout_a6_div_ort.py` | Lectura única HOLDOUT A5 bajo A6-2 para `DIVERSIFICACION_ORT_20261213` (5 celdas BH). |
| `tools/evaluar_holdout_a6_ibs_donch.py` | Lectura única HOLDOUT A5 bajo A6-2 para `IBS (YM, RTY, EMD)` y `DONCH-GC` (pre-registro 2026-12-12). |
| `tools/evaluar_holdout_a6_ibs_sectores_11etf_20261214.py` | Lectura única HOLDOUT A5 (A6-2) de `IBS_U20_SECTORES_11ETF` (`IBS_GLOBAL_SECTORES_20261214`). |
| `tools/evaluar_holdout_a6_intl_m1.py` | Lectura única HOLDOUT A5 bajo A6-2 para `INTL_MODERNO_IBS_TEMP` (5 celdas M1 reales Dukascopy). |
| `tools/evaluar_holdout_a6_prefomc_no_equity_20261214.py` | Lectura única HOLDOUT A5 (A6-2) de `PRE_FOMC_NO_EQUITY_6` (`DEFENSIVO_NO_EQUITY_20261214`). |
| `tools/evaluar_ibs_global_sectores_20261214.py` | Campaña IBS_GLOBAL_SECTORES_20261214: expansión global de IBS U20 a 6 índices M1 + 11 ETFs + XS Sector IBS MN. |
| `tools/evaluar_motor_builder.py` | Evaluador oficial de MOTOR_BUILDER (EF4): lectura unica en REP (2012-01 -> 2026-09) para EURUSD y USDJPY. |
| `tools/evaluar_tercer_frente_k27.py` | Evaluador de preparación K27 del 3er Frente Ortogonal (`Macro_MVC` vs `MetaSimu ETFs/Futuros D1`) + Sintesis Multi-Frente. |
| `tools/evaluar_u1_cruzado_traslado.py` | Evaluación de U1-CRUZADO trasladado (US500 → ES, USA30 → YM) sobre el TERMINAL sellado, según su pre-registro. |
| `tools/eventos_desde_noticias.py` | Genera `edgelab/research/eventos_datos.py` desde el calendario canónico de noticias (`edgelab/noticias.py`, |
| `tools/evx.py` | EVX: cruces EMA × VWAP de sesión. Etapas E0 (censo) y E1 (información, sin P&L). |
| `tools/exec_qi.py` | EXEC-QI: costo de entrar pasivo vs agresivo, condicionado al desequilibrio del libro (QI). |
| `tools/exec_qi_nt8_compare.py` | EXEC-QI, validación de fills: lee los CSV de EdgeLabExecQIProbe (NT8) y compara. |
| `tools/existente.py` | Antes de construir, buscar lo que ya existe (pedido de Nico, 2026-10-24: «la mayoría de las herramientas ya se encuentran |
| `tools/exp7_estabilizadores.py` | EXP-7 (pre-registro `docs/research/caida_2026_20261125/PREREGISTRO_EXP7_ESTABILIZADORES.md`, contado: 12 pruebas). |
| `tools/exp8_mitigacion.py` | EXP-8 (pre-registro `docs/research/caida_2026_20261125/PREREGISTRO_EXP8_MITIGACION.md`, contado: 24 pruebas). |
| `tools/expansion_cartera_multiactivo.py` | Paso 4: Expansion multi-activo y multi-estrategia (2026-11-26). |
| `tools/explo_asimetria_excursion.py` | Exploración (descriptiva, sin decisión): asimetría de la excursión posterior a la creación de zonas. |
| `tools/explo_edgereplica_mgc_20261006.py` | Exploración (decisión de Nico 2026-10-06, sin custodia de holdout): EdgeReplica en MNQ 12-26 y celda MGC 04:15 |
| `tools/exploracion_derivada_20261225.py` | Segunda exploración derivada (2026-12-25): construida directamente sobre los hallazgos de Phase 3 (RUPTURA_PREVIA). |
| `tools/export_head_snapshot.py` | Exporta un snapshot de CÓDIGO del commit HEAD como un .tar.gz chico, para que un auditor externo lo descargue de una vez y corra los tests. |
| `tools/exportar_vix_nt8.py` | Exporta series diarias causales de volatilidad CBOE (VIX, VXN, VIX9D) para `EdgeLabCandidataCarril2` en NT8. |
| `tools/externas_a5.py` | EXTERNAS-28, fase 0 (EF2, sin retornos): fricción en R de cada una de las 114 variantes (pre-registro |
| `tools/externas_escala_a5.py` | EXTERNAS-ESCALA, fase 0 (EF2, sin retornos): fricción en R por variante, con la MISMA regla de EXTERNAS-28 (mediana fricción canónica / |
| `tools/externas_escala_correr.py` | EXTERNAS-ESCALA, corrida DESC/REP: `a5_campana.correr` con el lector rápido de M1 (verificado igual al estándar por |
| `tools/externas_estructurales_a5.py` | Conductor vectorizado para EXTERNAS-ESTRUCTURALES-A5 y auditoría rápida de |
| `tools/fabrica_sqx.py` | FABRICA_SQX (2026-11-30): muchas estrategias simples generadas con grillas fijas (SQX o EdgeLab), elegidas con una regla simple sólo sobre |
| `tools/factores.py` | Registro de factores con ventaja (edgelab/research/factores.py). |
| `tools/falsification_battery.py` | tools/falsification_battery.py |
| `tools/familias.py` | Índice de FAMILIAS de investigación: un renglón por familia con su linaje, pruebas contadas, campañas, último desenlace del embudo |
| `tools/ff1_cierre_letf.py` | FF1: continuación del día en la última media hora (rebalanceo de ETF apalancados). Pre-registro |
| `tools/filtro_picos_a5.py` | FILTRO-PICOS con la partición A5 (pre-registro docs/research/filtro_picos_20261118/PREREGISTRO.md): análisis PAREADO por gatillo. |
| `tools/filtros_combinados.py` | Filtros combinados (2026-12-12): ¿varios filtros débiles juntos mejoran el Sharpe aunque ninguno pase solo? (PREREGISTRO_COMBINADOS.md) |
| `tools/filtros_combinados_rep.py` | Réplica en REP (una lectura) de la combinación de filtros en RQ5, ZB-NQ y TT-NQ (PREREGISTRO_COMBINADOS_REP.md). |
| `tools/filtros_contexto.py` | FILTROS-CONTEXTO (2026-11-20): ¿algún indicador de contexto diario (VIX, VVIX, GEX, DIX, SKEW, estructura VIX9D/VIX, COT) separa |
| `tools/filtros_masivos_correr.py` | Filtros masivos, lote 1 (series ATH con operaciones DESC guardadas): adaptador, tablas de condiciones y medición. |
| `tools/filtros_masivos_rep.py` | Confirmación en REP (una lectura) del nominado del lote 2: T-NQ sin `noche_estrecha` (PREREGISTRO_REP_T_NOCHE.md). |
| `tools/filtros_masivos_universo.py` | Universo de estrategias y matriz de filtros para FILTROS_MASIVOS (2026-12-12). Sin datos de mercado ni resultados: sólo |
| `tools/finalize_release.py` | Ensambla la release a partir de las partes por activo: manifiesto global, metadatos y README para agentes. |
| `tools/firma_regimen_generador.py` | Firma de régimen del generador sobre un pool as-of (Pool B): ¿lo elegido rinde más que lo elegido al azar, y cómo decae? |
| `tools/fixture_p0.py` | fixture_p0.py — Fase A del puente NT8 → EdgeLab: selección de fixture + gate P0. |
| `tools/flujo_por_minuto.py` | Resume ticks de NT8 (parquet `*_ticks*.parquet`) en velas de un minuto con compras y ventas agresivas. No publica ticks y no lee nada desde el 2026-10-01. |
| `tools/flujos_inst_20y_20261128.py` | FLUJOS-INST-20Y: Rebalanceo Pension 60/40, Ciclo OpEx/VIX-Expiry, Oro Overnight vs BH y eVRP CBOE Neutral (2006 -> 2026-09). |
| `tools/forward_diario_sellado.py` | FORWARD-DIARIO: cierres diarios de ETF, FX G10 y tasas cortas al MISMO espejo sellado que los ticks de NT8 y Dukascopy. |
| `tools/forward_eproceso.py` | FORWARD-EPROCESO: vigilancia con e-proceso (edge y futilidad, válida en todo momento) de las piezas diarias de ETF en el forward. |
| `tools/forward_mensual.py` | Forward automático: foto mensual congelada de lo que se opera y estado de frescura de cada serie de forward. |
| `tools/forward_nucleo3p_eproceso.py` | §1.3 — Calibración (< 2026-10-01) y Runner de Monitoreo TERMINAL (>= 2026-10-01) con e-proceso para el Núcleo 3P. |
| `tools/franklin_seguimiento.py` | FRANKLIN en datos no vistos: apertura del holdout y forward (docs/research/reels_20261116/ACTA_HOLDOUT_FRANKLIN.md, cartera PREREGISTRO_TANDA5). |
| `tools/frentes_ortogonales_20261127.py` | FRENTES-ORTOGONALES-20261127 (Pre-registrado): |
| `tools/friccion_rq.py` | FRICCION-RQ: curva bruto–stop y palancas de fricción de RQ2, RQ5 y RQ6 en DESC (pre-registro docs/research/friccion_rq_20261119/PREREGISTRO.md). |
| `tools/frontera/empaquetar.py` | Empaquetado del banco de frontera V2 para Kaggle (copia independiente del método de Astra: fuentes embebidas |
| `tools/frontera/lanzar.py` | Lanza la corrida completa en las cuentas secundarias, con a lo sumo `tope` kernels activos por cuenta. |
| `tools/frontera/probar_paquete.py` | Corre el paquete aislado (sólo las fuentes embebidas) sobre los datos locales: mundos dados, salida JSONL. |
| `tools/frontera/recolectar.py` | Espera los lotes lanzados (registro <nombre>_lanzamientos.jsonl) y baja mundos.jsonl y manifiesto.json de cada uno |
| `tools/fs_nfco_a5.py` | FS-NFCO-A5 (2026-11-26): N, F, C y O de FundedSync (traducción corregida) en R por bloque A5: DESC (BH q 0,10) → REP. |
| `tools/ftmo_swap_20261130.py` | Swaps de CFD en FTMO Swing 100K con Carril 2: arrastre de Sharpe por financiación nocturna y su efecto en la cuenta. |
| `tools/ftmo_swing_sin_swap_20261216.py` | FTMO_SWING_SIN_SWAP_20261216: IBS por sesión + PRE_FOMC + TEMPORADA_INTL4 con costos de CFD, en cuenta FTMO Swing. |
| `tools/fundedsync_anticopy_r2_trwn.py` | Round 2 Anti-Copy-Trading Engineering for FundedSync modules T, R, W, N. |
| `tools/fundedsync_anticopy_r2_zvs.py` | Round 2 Anti-Copy-Trading Engineering (STRICTLY DESC, < 2026-10-01) for FundedSync |
| `tools/fundedsync_anticopy_tr.py` | Fast, strictly causal anti-copy-trading study for FundedSync modules T, R, N, W. |
| `tools/fundedsync_anticopy_zv.py` | Anti-copy-trading engineering & backtest (STRICTLY DESC, < 2026-10-01) for FundedSync |
| `tools/fundedsync_bar_phase_shift.py` | Bar-open phase shift sensitivity analysis on real CME NQ and CFD USATECHIDXUSD ticks. |
| `tools/fundedsync_cadena.py` | FUNDEDSYNCSTACK por la cadena (pre-registro docs/research/fundedsyncstack_20261115/PREREGISTRO_CADENA.md). |
| `tools/fundedsync_frecuencia_y_roadmap.py` | Audit of Overnight O (2020..2026-11 + CFD Swaps), Anti-Overfit Structural Frequency Expansion, |
| `tools/fundedsync_integracion_multiprop.py` | Despliegue P_OPT_SF_v2 FUNDEDSYNC: Integracion LucidFlex, K30 Ticks, Holdout y Multi-Prop Firm. |
| `tools/fundedsync_iter2_cartera.py` | Iteracion 2 FUNDEDSYNC: V1 robustez, V2 rescate, bateria de permutaciones y cartera ponderada. |
| `tools/fundedsync_mecanismos.py` | FundedSync: mecanismos, contextos y combinaciones (pre-registro docs/research/fundedsyncstack_20261115/PREREGISTRO_MECANISMOS.md). |
| `tools/fundedsync_multiactivo_oro.py` | Iteracion 3 FUNDEDSYNC: matriz 15x6 multi-activo y adaptacion estructural para Oro (GC) e indices. |
| `tools/fundedsync_parity_sweep.py` | Barrido ordenado de paridad (Etapas 0 -> 1 -> 2) y graficado OOS de `fundedsyncstack`. |
| `tools/fundedsync_post_il_cadena.py` | Campana post-IL de `FUNDEDSYNCSTACK` sobre M1 real de futuros (NQ, ES, YM, RTY, EMD) en unidad R. |
| `tools/fundedsync_prop_opt.py` | Iteracion 4 FUNDEDSYNC: busqueda exhaustiva de factores de edge y optimizacion prop firm (LucidFlex). |
| `tools/fundedsync_r2_stack_resumen.py` | Combina los DAILY_R.json de Ronda 2 (T/R/W/N y Z/V/S) para evaluar Stack V2 vs Stack Original. |
| `tools/fundedsync_satelites_prop.py` | Quantified Monte Carlo & Portfolio proposals to monetize excluded profitable strategies. |
| `tools/fundedsync_tanda2.py` | FundedSync tanda 2 (pre-registro docs/research/fundedsyncstack_20261115/PREREGISTRO_TANDA2.md). |
| `tools/futuros_no_equity_v2.py` | FUTUROS-NO-EQUITY v2 (2026-11-27): 22 futuros continuos reales de 5 clases balanceadas (Energia, Metales, |
| `tools/fx_macro_fix_20261127.py` | FX-MACRO-FIX-20Y: Reloj de Sesión FX (K58), Oro Asia/Londres vs NY, Rebalanceo Treasury Fin de Mes y XS-Momentum No-Equity (2006–2026-09). |
| `tools/gaussian_h4_sin_forward.py` | GAUSSIAN-H4 sin forward (pre-registro: docs/research/gaussian_h4_sin_forward_20261201/PREREGISTRO.md). |
| `tools/gc_current_logic_l2_census.py` | GC May31 current-logic event census; target-free, never mirror.run/outcomes. |
| `tools/gc_exact4_prepare.py` | Local metadata capture / exact4 target-free census. Never computes outcomes. |
| `tools/gc_exact4_review.py` | Audit private exact4 census; bind layers to the original chart bundle. |
| `tools/gc_exact4_variants.py` | Resolve proposals only against an explicitly captured GC baseline. |
| `tools/gc_kaggle_tick_l2_probe.py` | Target-free exact-tape GC join; strict earlier publication, no same-ts book. |
| `tools/gc_l2_asof_smoke.py` | GC legacy-example QA ONLY; generic features are in l2_asof_features. |
| `tools/gc_l2_fixed_price_probe.py` | GC R02/I-3 feasibility probe. No price outcome, aggressor inference or P&L. |
| `tools/gc_l2_historical_controls.py` | Target-free P1: historical controls, observed recovery, not price prediction. |
| `tools/gc_pressure_atlas_v2.py` | GC: presión, avance y trayectorias — V2 sobre la release canónica (manifiesto docs/research/GC_PRESSURE_PROGRESS_V2_MANIFIESTO_20261014.md). |
| `tools/gc_pressure_panel.py` | C2 and prospective mirror50 pressure panel. No future labels or fitted model. |
| `tools/gen_avcl_sim.py` | Genera nt8/aVolClusterPOISim.cs a partir de aVolClusterPOI.cs (que NO se modifica: tiene paridad validada). |
| `tools/generador_viable.py` | Generador de estrategias con punto de partida válido (edgelab/research/generador_viable.py). |
| `tools/generar_graficos_audit_20261127.py` | Genera los 3 graficos dark-mode post-auditoria (Iteraciones 1 y 2) del Marco Sin Forward. |
| `tools/generar_graficos_cartera.py` | Paso 7: Genera las 4 figuras comparativas dark-mode de la auditoria, expansion, cripto y optimizacion OOS + Multi-Prop. |
| `tools/generar_graficos_frentes_20261127.py` | Genera 2 graficos dark-mode para CRIPTO-PIT v3 + Frentes Ortogonales y Super-Canasta v2. |
| `tools/generar_graficos_v3_20261127.py` | Genera 2 graficos dark-mode para MACRO_RISK_PREMIA, CRIPTO_OFI_PIT y SUPERCARTERA v3. |
| `tools/generate_cme_policy_pdf.py` | Generates an official, rigorous 1-page PDF compliance memorandum regarding CME Market Data & Kaggle policies. |
| `tools/generate_density_field_golden_vectors.py` | Genera los vectores dorados que atan `density_field.js` a `density_field.py`. |
| `tools/generate_hypothesis_backlog.py` | (sin docstring) |
| `tools/generate_kaggle_canonical_manifest.py` | EdgeLab Global Canonical Migration Manifest Generator |
| `tools/generate_parity_partial_json.py` | Fail-closed partial V2 parity census. Partial evidence never certifies globally. |
| `tools/generate_test_evidence.py` | Generates test execution evidence artifact conforming to test_execution_evidence_v2. |
| `tools/generate_visual_inspection_charts.py` | Visual inspection charts generator for HP007-CAMP-002 (Causal & Viewport-Invariant). |
| `tools/gex/gex_levels.py` | gex_levels.py — Genera el archivo de niveles GEX que lee el indicador NT8. |
| `tools/gex1_run.py` | GEX-1 (manifiesto docs/research/GEX1_REGISTRO_Y_MANIFIESTO_20261006.md, OK de Nico 2026-10-06). Sólo información. |
| `tools/gex1_run_kaggle.py` | GEX-1 (manifiesto docs/research/GEX1_REGISTRO_Y_MANIFIESTO_20261006.md, OK de Nico 2026-10-06). Sólo información. |
| `tools/gex1b_run.py` | GEX-1b (docs/research/GEX1B_PREREGISTRO_20261005.md): extensión por potencia de GEX-1. Sólo información. |
| `tools/gex_muros_nq_20261219.py` | GEX_MUROS_NQ_20261219: los muros de gamma de las opciones de QQQ (foto de cierre de D−1) como freno intradía en NQ el día D. |
| `tools/gex_regimen_intradia_20261217.py` | GEX_REGIMEN_INTRADIA_20261217: con la gamma de los dealers del cierre previo, sigue (GEX bajo) o revierte (GEX alto) la primera hora |
| `tools/gex_tendencia.py` | GEX a fondo (pre-registro docs/research/gex_tendencia_20261118/PREREGISTRO.md): variantes de gamma, desenlaces continuos y momentum |
| `tools/gex_u1.py` | GEX-U1 (pre-registro docs/research/gex_u1_20261108/PREREGISTRO.md): R de la canasta U1 de CANASTA-GLOBAL por tercil del GEX del día |
| `tools/ghost_cov_scan.py` | (sin docstring) |
| `tools/ghost_holdout_cesta.py` | Enmienda 5 (antes de HOLDOUT-A4; hoy jul-sep es desarrollo): cesta 1 MES + 1 RTY + 1 YM, holdout (sesiones >= 2026-07-01). Una sola apertura. |
| `tools/ghost_holdout_cesta_es_nq.py` | Enmienda 6: cesta 1 ES + 1 NQ, sesiones completas del catálogo (2026-07-01 a 2026-09-25). Una sola apertura. |
| `tools/gotobi_usdjpy_20261217.py` | GOTOBI_USDJPY_20261217: compra de USDJPY hacia el fixing de Tokio (09:55 JST) en días de pago, con bid/ask real. |
| `tools/grafo_integridad.py` | Grafo de integridad resultado ← datos ← código (ver `edgelab/research/grafo_integridad.py`). |
| `tools/grid_support_pilot/support_pilot_kernel.py` | Piloto de SOPORTE de etiquetas para EXP-REV-GRID (sin modelo, sin indicador, sin entrenar). |
| `tools/grid_support_pilot/support_pilot_l2window.py` | Soporte de etiquetas (primer paso) sobre la ventana L2 de ES usando los trades del L1 local (E:/l2_parquet). |
| `tools/hft_clusters_info.py` | HFT-CLUSTERS-INFO: construir y lanzar los kernels (docs/research/hft_clusters_u1_20261110/PREREGISTRO_E0_E_INFORMACION.md). |
| `tools/hft_reversion_cortes.py` | HFT-REV-EXP, enmienda 1: cortes por contexto de la reversión en el primer retorno (D = 20; R = 40 y 80). |
| `tools/hft_reversion_explore.py` | HFT-REV-EXP: ¿una zona HFTZonesNQPureV4 anticipa la reversión cuando el precio vuelve a ella? (exploratorio) |
| `tools/hftv4_retorno_stage1.py` | HFTV4-RETORNO etapa 1 (manifiesto docs/research/HFTV4_RETORNO_MANIFIESTO_20261006.md): zonas HFTZonesNQPureV4 + flecha + pseudo-zonas. |
| `tools/hftv4_retorno_stage2.py` | HFTV4-RETORNO análisis (manifiesto docs/research/HFTV4_RETORNO_MANIFIESTO_20261006.md). |
| `tools/holdout_a5_nocme_20261127.py` | HOLDOUT-A5-NOCME (EF4, 2026-11-27): Apertura unica conjunta de 4 frentes No-CME (< 2026-10-01) con K27 levantado por Nico. |
| `tools/holdout_canasta.py` | Holdout de la CANASTA de pistas de una familia que terminó PISTAS_VIVAS (decisión de Nico, 2026-10-26, auditoría del filtro: |
| `tools/holdout_canasta_global.py` | Holdout exploratorio de CANASTA-GLOBAL (pre-registro docs/research/canasta_global_20261108/PREREGISTRO_HOLDOUT.md). |
| `tools/holdout_en_r.py` | Holdout en R (pedido de Nico 2026-11-02): re-corre las 16 reglas congeladas sobre el mismo sellado (10-01 -> 10-30) con el riesgo |
| `tools/holdout_exploratorio.py` | Mirada EXPLORATORIA al holdout de una campaña del embudo (decisión de Nico, 2026-10-26: «mirar igual, sabiendo el costo»). |
| `tools/holdout_individual.py` | Evaluación de las aperturas INDIVIDUALES del holdout (canasta_7_20261030/ACTA_APERTURAS_INDIVIDUALES_20261102.md): cada nominada |
| `tools/holdout_vs_desarrollo.py` | ¿El holdout difiere del resto de los períodos con el código causal? Por regla (12 nominadas + U1-CRUZADO): media neta del holdout |
| `tools/hook_guard_agente.py` | Hook PreToolUse fail-closed para agentes (Claude Code) en EdgeLab. |
| `tools/hreg1_walkforward.py` | Walk-forward H-REG-1 congelado en PREREGISTRO_HREG1_WALKFORWARD_20261107.md. |
| `tools/hreg2_amplitud.py` | H-REG-2: el tercil del rango de la sesión previa, observable antes de operar. |
| `tools/huecos_intradia_prop_20261215.py` | HUECOS_INTRADIA_PROP_20261215: IBS partido por sesión CME, fixing de fin de mes en 6E/6B y gap del domingo en 6E/6B/GC. |
| `tools/huecos_intradia_prop_lucid_20261215.py` | Diagnóstico (no cuenta pruebas): ¿sumar IBS por sesión CME (H1) a los planes A y B ya publicados de LucidFlex mejora la cuenta? |
| `tools/ib_vwap_pmh_pml_nq_20260929.py` | Fixed NQ IB/VWAP and PMH/PML development backtest. |
| `tools/ib_vwap_pmh_pml_nq_raw_audit_20260929.py` | Independent trade execution check directly against raw Parquet ticks. |
| `tools/ibs_cuenta_lucid_20261217.py` | IBS_CUENTA_LUCID_20261217: la cartera Lucid de 8 estrategias (tools/cartera_lucid.py) con y sin la pata IBS de la sesión siguiente |
| `tools/ibs_dia_siguiente_rth_20261217.py` | IBS_DIA_SIGUIENTE_RTH_20261217: ¿cuánto del IBS de índices vive dentro de la sesión regular siguiente? Señal IBS < 0,10 del rango |
| `tools/ibs_ejecucion_real_20261215.py` | IBS_EJECUCION_REAL_20261215: ¿el IBS U20 sobrevive al control de exposición (11 ETF) y a una señal anticipada (4 futuros)? |
| `tools/ibs_intl_autocorr_20261219.py` | IBS_INTL_AUTOCORR_20261219: IBS bajo (< 0,10) en el cierre local → comprar la sesión local siguiente, en la canasta de 6 índices |
| `tools/ibs_lente_direccional_20261217.py` | IBS_LENTE_DIRECCIONAL_20261217: el IBS < 0,10 dice «compra la sesión siguiente» (F-IBS-SESION-SIGUIENTE-PROP); el catálogo técnico de |
| `tools/ibs_multiplicador_prop_20261217.py` | IBS_MULTIPLICADOR_PROP_20261217: ¿las estrategias prop intradía (corridas NT8 de la cartera Lucid) rinden más en la sesión que sigue a |
| `tools/ibs_retroceso_cuenta_lucid_20261219.py` | IBS_RETROCESO_CUENTA_LUCID_20261219: la pata IBS con entrada en retroceso de 0,25 U y fill «atraviesa» (ES, NQ, YM, RTY) dentro de la |
| `tools/ibs_retroceso_cuentas_20261219.py` | IBS_RETROCESO_CUENTAS_20261219: la cartera LucidFlex con la pata IBS retroceso en las cuentas 25K, 50K y 150K; cobrado esperado por |
| `tools/ibs_retroceso_ejecucion_20261219.py` | IBS_RETROCESO_EJECUCION_20261219: la entrada RETROCESO_025U de la lente IBS con fill «atraviesa» (límite al tick, un tick más allá) |
| `tools/ibs_retroceso_traslado_20261219.py` | IBS_RETROCESO_TRASLADO_20261219: la regla congelada RETROCESO_025U con fill «atraviesa» (tools/ibs_retroceso_ejecucion_20261219.py) |
| `tools/ibs_rth_intl_motor_20261219.py` | IBS_RTH_INTL_MOTOR_20261219: IBS bajo en el cierre local → comprar la sesión local siguiente (apertura → 5 min antes del cierre) |
| `tools/ideas.py` | Banco de ideas multi-fuente (edgelab/research/ideas.py). |
| `tools/implementacion_venues_swap_20261213.py` | Análisis cuantitativo de implementación por venue, carry/T-bills y swap overnight (2026-12-13). |
| `tools/impulso_0830_bonos_20261217.py` | IMPULSO_0830_BONOS_20261217: sigue en ZN y ZB el impulso del dato macro (08:25 → 08:45 NY) hasta las 15:00 NY. |
| `tools/indagar_n0_segundo_intento.py` | Indagación forense de `N0_r2_ah2_d0_CONF_2R` (`SEGUNDO_INTENTO_NQ`) + transferencia limpia a `ES` y `YM`. |
| `tools/indices.py` | Regenera (o verifica) todos los índices y documentos derivados de `config/indices.json`, en orden. |
| `tools/indices_tarde_opex_20261217.py` | INDICES_TARDE_OPEX_20261217: dos reglas fijas en ES/NQ/YM/RTY con micros (ideas ID58 e ID62 de Gemini). |
| `tools/ingest_cycle001_lessons.py` | Build the CYCLE-001 genesis ledger for the durable Experimental Hippocampus. |
| `tools/intl_moderno_ibs_temporada.py` | Transferencia internacional moderna (`2006–2026-09`, sólo `DESC + REP` de A5) de `IBS` y `TEMPORADA_RESULTADOS`. |
| `tools/intradia_min_cartera.py` | Camino intradía (minuto a minuto) del P&L de cada estrategia de la cartera NT8, por sesión, en USD con 1 micro |
| `tools/inventario_aperturas.py` | Inventario de aperturas: por clase de activo × mecanismo, cuántas campañas hubo, cuántas leyeron REP, cuántas abrieron HOLDOUT, |
| `tools/ipc.py` | IPC: ¿las acumulaciones de picos consecutivos son imanes? Etapa A (información), ES y NQ, exploración. |
| `tools/ipc_macro.py` | IPC macro: la misma lógica sobre ES en velas de 500 ticks. Etapa A. |
| `tools/ipc_mnq_hybrid.py` | MNQ IPC hybrid v0.1: geometry only, append-only causal events. |
| `tools/ipc_nivel.py` | IPC-NIVEL (Nico, 28/09): el precio se dio vuelta ≥ 2 veces en el mismo nivel, con mucho recorrido entre vueltas. |
| `tools/ipc_nivel_hft.py` | IPC-NIVEL × HFT (MES) — pedido prioritario de Nico 28/09: discriminar los niveles de picos según la cercanía y |
| `tools/ipc_nivel_regreso.py` | IPC-NIVEL-REGRESO (MES) — OK de Nico 28/09. Manifiesto: docs/research/MANIFIESTO_IPC_NIVEL_REGRESO_VIRGEN_MES_20260928.md |
| `tools/ipc_nivel_run.py` | IPC-NIVEL-MES — descubrimiento (OK de Nico 28/09). Manifiesto: docs/research/MANIFIESTO_IPC_NIVEL_MES_20260928.md |
| `tools/ipc_robust.py` | IPC-ROB: prueba de robustez del positivo de la etapa A 25t. Manifiesto: docs/research/MANIFIESTO_IPC_ROBUSTEZ_20260928.md. |
| `tools/ivc_largo.py` | IVC-L: información de horizonte largo con historia de años sobre proxies ETF (manifiesto |
| `tools/japon_nocturno_confirma_20261217.py` | JAPON_NOCTURNO_CONFIRMA_20261217: las reglas YEN_A_INDICES y NIKKEI_MENOS_ES_A_INDICES de senal_nocturna_cruzada_20261217, sin |
| `tools/k66_remedicion_etf_20261130.py` | K66: remedición en exceso de caja de las familias en ETF (Macro RP = RP4, MVC1), sin cambiar reglas. |
| `tools/kaggle_anuncios_macro_20261212.py` | Arma el script de Kaggle de ANUNCIOS-MACRO (pre-registro docs/research/anuncios_macro_20261212/PREREGISTRO.md). |
| `tools/kaggle_areas/areas_main.py` | (sin docstring) |
| `tools/kaggle_areas/construir_kernel.py` | Kernel de AREAS-EXP-1 con el empaquetador genérico (tools/kaggle_grilla/construir_kernel.py). |
| `tools/kaggle_armar_desarrollo.py` | Arma en Kaggle los datos de desarrollo del forward (< 2026-10-01) sin la PC de Nico, y calibra. |
| `tools/kaggle_auth.py` | Autenticación de curl contra la API de Kaggle, para los dos formatos de credencial. |
| `tools/kaggle_banco_tenencia_20261212.py` | Arma el script autocontenido que saca, en un notebook privado de Kaggle sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`, los |
| `tools/kaggle_banco_tenencia_corrida_20261212.py` | Arma el script autocontenido que corre en Kaggle la calibración del banco de tenencia (`tools/banco_tenencia.py`) sobre la salida |
| `tools/kaggle_carry_futuros_20261212.py` | Arma el script de Kaggle de CARRY-FUTUROS (pre-registro docs/research/carry_futuros_20261212/PREREGISTRO.md). |
| `tools/kaggle_cartera_gestion_kernel.py` | Kernel de Kaggle: gestión del tamaño de carteras en cuentas LucidFlex (pre-registro |
| `tools/kaggle_catalogo_condiciones_20261212.py` | Arma el script autocontenido del «catálogo de condiciones baratas» (insumo de la ronda 2 del generador, 2026-12-12) para un |
| `tools/kaggle_cobertura_preholdout.py` | Cobertura REAL de los datos en Kaggle hasta la apertura del holdout (pedido de Nico, 2026-10-22). Corre DENTRO de un kernel. |
| `tools/kaggle_copia_desc_20261212.py` | Arma el script de Kaggle que copia SÓLO las sesiones DESC de A5 de ES, RTY, ZN y ZB como salida del cuaderno (cuenta principal). |
| `tools/kaggle_cot_liquidez_20261211.py` | Arma el script de Kaggle de COT-LIQUIDEZ (pre-registro docs/research/cot_liquidez_20261211/PREREGISTRO.md). |
| `tools/kaggle_cripto_interdia.py` | Arma el script autocontenido que mide en Kaggle las 7 estrategias cripto interdía del pre-registro CRIPTO_INTERDIA_20261212. |
| `tools/kaggle_cripto_intradia.py` | Arma el script autocontenido que mide en Kaggle las 9 estrategias cripto intradía del pre-registro CRIPTO_INTRADIA_20261212. |
| `tools/kaggle_cripto_s3_rep_20261217.py` | CRIPTO_S3_REP_20261217: S3_LIQUIDACION_REBOTE congelada, medida sólo en la réplica ampliada (pre-registro |
| `tools/kaggle_data.py` | Baja un archivo de un dataset propio de Kaggle con la credencial que el entorno ya inyecta para www.kaggle.com (reintenta ante 429). |
| `tools/kaggle_data_entrypoint.py` | Offline Kaggle dataset discovery; no secret handling or research approval. |
| `tools/kaggle_dataset.py` | Sube una carpeta como NUEVA VERSIÓN de un dataset PRIVADO existente de Kaggle, con la credencial que el entorno ya inyecta para www.kaggle.com. |
| `tools/kaggle_datos_crudos_20261211.py` | Arma el script autocontenido que baja M1 bid/ask de Dukascopy para los mercados que faltan, dentro de un notebook de Kaggle. |
| `tools/kaggle_discovery_gpu.py` | Script para un kernel PRIVADO de Kaggle con GPU (T4). Sin internet; no lee datos de mercado, solo tensores ya construidos. |
| `tools/kaggle_discovery_parity_kernel.py` | (sin docstring) |
| `tools/kaggle_drive_bridge.py` | EdgeLab <-> Google Drive <-> Kaggle local bridge and chunked transfer tool (versión endurecida). |
| `tools/kaggle_e0_canastas_t2_20261212.py` | Arma el script autocontenido que corre en un notebook privado de Kaggle E0 por clase de activo sobre las canastas multi-día de la |
| `tools/kaggle_espejo_hf_20261211.py` | Arma el script autocontenido que suma M1 de los cruces del yen desde la copia pública de Dukascopy en Hugging Face, en un notebook de Kaggle. |
| `tools/kaggle_forward_desarrollo.py` | Corre en un notebook de Kaggle las dos piezas del forward que usan SÓLO datos de desarrollo (2026-12-11). |
| `tools/kaggle_forward_semanal.py` | FORWARD SEMANAL EN KAGGLE: ingesta diaria sellada + e-proceso, sin la PC de Nico (2026-12-11). |
| `tools/kaggle_grilla/almacen_zonas_main.py` | (sin docstring) |
| `tools/kaggle_grilla/canasta_frecuente_tanda0_main.py` | Kernel de Kaggle: CANASTA-GLOBAL-FRECUENTE, tanda 0 de 6 (docs/research/canasta_global_frecuente_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_frecuente_tanda1_main.py` | Kernel de Kaggle: CANASTA-GLOBAL-FRECUENTE, tanda 1 de 6 (docs/research/canasta_global_frecuente_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_frecuente_tanda2_main.py` | Kernel de Kaggle: CANASTA-GLOBAL-FRECUENTE, tanda 2 de 6 (docs/research/canasta_global_frecuente_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_frecuente_tanda3_main.py` | Kernel de Kaggle: CANASTA-GLOBAL-FRECUENTE, tanda 3 de 6 (docs/research/canasta_global_frecuente_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_frecuente_tanda4_main.py` | Kernel de Kaggle: CANASTA-GLOBAL-FRECUENTE, tanda 4 de 6 (docs/research/canasta_global_frecuente_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_frecuente_tanda5_main.py` | Kernel de Kaggle: CANASTA-GLOBAL-FRECUENTE, tanda 5 de 6 (docs/research/canasta_global_frecuente_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_global_main.py` | Kernel de Kaggle: CANASTA-GLOBAL (docs/research/canasta_global_20261108/PREREGISTRO.md) sobre nicolasbuttaro/edgelab-cubos-regimen. |
| `tools/kaggle_grilla/canasta_global_tanda0_main.py` | Kernel de Kaggle: CANASTA-GLOBAL, tanda 0 de 6 (docs/research/canasta_global_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_global_tanda1_main.py` | Kernel de Kaggle: CANASTA-GLOBAL, tanda 1 de 6 (docs/research/canasta_global_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_global_tanda2_main.py` | Kernel de Kaggle: CANASTA-GLOBAL, tanda 2 de 6 (docs/research/canasta_global_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_global_tanda3_main.py` | Kernel de Kaggle: CANASTA-GLOBAL, tanda 3 de 6 (docs/research/canasta_global_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_global_tanda4_main.py` | Kernel de Kaggle: CANASTA-GLOBAL, tanda 4 de 6 (docs/research/canasta_global_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_global_tanda5_main.py` | Kernel de Kaggle: CANASTA-GLOBAL, tanda 5 de 6 (docs/research/canasta_global_20261108/PREREGISTRO.md). Procesa sus cubos |
| `tools/kaggle_grilla/canasta_orb_holdout_main.py` | Kernel de Kaggle: HOLDOUT de CANASTA-ORB (decisión explícita de Nico, docs/research/orb_nq_20261108/PREREGISTRO_CANASTA.md). Base: ORB-VARIANTES (docs/research/orb_nq_20261108/PREREGISTRO_VARIANTES.md); base: ORB-NQ-FILT |
| `tools/kaggle_grilla/construir_kernel.py` | Empaquetador GENÉRICO de kernels de Kaggle autocontenidos (reutilizable por cualquier corrida de grilla masiva). |
| `tools/kaggle_grilla/construir_kernel_experimento.py` | Kernel autocontenido para CUALQUIER experimento de grilla genérica (edgelab/research/grilla_generica.py). |
| `tools/kaggle_grilla/construir_kernel_u1_combo_e0.py` | python tools/kaggle_grilla/construir_kernel_u1_combo_e0.py <salida.py> |
| `tools/kaggle_grilla/construir_kernel_u1_cruzado.py` | python tools/kaggle_grilla/construir_kernel_u1_cruzado.py tools/kaggle_grilla/kernel_u1_cruzado.py |
| `tools/kaggle_grilla/cripto_terminal_main.py` | Kernel: cartera cripto congelada (50% 1D V2_ENS_FAMILIA_NET + 50% 4H H4_ENS_SQUEEZE_CTRL) en TERMINAL (>= 2026-10-01). |
| `tools/kaggle_grilla/embudo_main.py` | (sin docstring) |
| `tools/kaggle_grilla/estrategias_scrapeadas_main.py` | (sin docstring) |
| `tools/kaggle_grilla/franklin_main.py` | Kernel: FRANKLIN (regla congelada) sobre desarrollo + spot sellado de Dukascopy (USATECH → NQ, USA500 → ES), más el sesgo por minuto de NQ |
| `tools/kaggle_grilla/fundedsync_main.py` | Kernel: los 15 módulos de FUNDEDSYNCSTACK (valores de fábrica, 1 contrato) sobre M1 del Nasdaq 2012 → 2026-09 con costos de NQ y el |
| `tools/kaggle_grilla/gap_continuacion_main.py` | (sin docstring) |
| `tools/kaggle_grilla/gap_rth_main.py` | (sin docstring) |
| `tools/kaggle_grilla/grilla_main.py` | (sin docstring) |
| `tools/kaggle_grilla/hft_clusters_info_main.py` | (sin docstring) |
| `tools/kaggle_grilla/luximb_hvn_main.py` | (sin docstring) |
| `tools/kaggle_grilla/m1_intradia_main.py` | Kernel: ORB y pre-rango 08:12–09:12 sobre M1 de Dukascopy (edgelab/research/m1_intradia.py), con nulo intradía (minuto del día de |
| `tools/kaggle_grilla/m1_vida_main.py` | Kernel del paso 1b de docs/research/urgencia_vs_evidencia_20261117 (PREREGISTRO_PASO1B.md): la grilla COMPLETA de M1 intradía |
| `tools/kaggle_grilla/macro_literatura_main.py` | Kernel de Kaggle: ideas de la literatura (edgelab/research/macro_literatura.py) sobre barras de Dukascopy exportadas de SQX, con el |
| `tools/kaggle_grilla/nul2_maxt_main.py` | (sin docstring) |
| `tools/kaggle_grilla/orb0100_atras_main.py` | (sin docstring) |
| `tools/kaggle_grilla/orb_nq_filtros_main.py` | Kernel de Kaggle: ORB-NQ-FILTROS exploratorio (docs/research/ORB_NQ_FILTROS_MANIFIESTO_20261108.md), lanzado por la sesión de |
| `tools/kaggle_grilla/orb_rr_menor_main.py` | Kernel de Kaggle: ORB-RR-MENOR (docs/research/orb_nq_20261108/PREREGISTRO_RR_MENOR.md), variante de ORB-VARIANTES; base: ORB-NQ-FILTROS exploratorio (docs/research/ORB_NQ_FILTROS_MANIFIESTO_20261108.md), lanzado por la s |
| `tools/kaggle_grilla/orb_series_last_main.py` | Kernel de Kaggle: ORB-VARIANTES (docs/research/orb_nq_20261108/PREREGISTRO_VARIANTES.md); base: ORB-NQ-FILTROS exploratorio (docs/research/ORB_NQ_FILTROS_MANIFIESTO_20261108.md), lanzado por la sesión de |
| `tools/kaggle_grilla/orb_series_main.py` | Kernel de Kaggle: ORB-VARIANTES (docs/research/orb_nq_20261108/PREREGISTRO_VARIANTES.md); base: ORB-NQ-FILTROS exploratorio (docs/research/ORB_NQ_FILTROS_MANIFIESTO_20261108.md), lanzado por la sesión de |
| `tools/kaggle_grilla/orb_variantes_main.py` | Kernel de Kaggle: ORB-VARIANTES (docs/research/orb_nq_20261108/PREREGISTRO_VARIANTES.md); base: ORB-NQ-FILTROS exploratorio (docs/research/ORB_NQ_FILTROS_MANIFIESTO_20261108.md), lanzado por la sesión de |
| `tools/kaggle_grilla/oro_0530_main.py` | (sin docstring) |
| `tools/kaggle_grilla/oro_0530_ruptura_main.py` | (sin docstring) |
| `tools/kaggle_grilla/prerange_hft_e0_main.py` | (sin docstring) |
| `tools/kaggle_grilla/prerange_zonas_e0_main.py` | (sin docstring) |
| `tools/kaggle_grilla/racimos_integridad_main.py` | (sin docstring) |
| `tools/kaggle_grilla/regimen_busqueda_main.py` | Kernel de Kaggle: búsqueda de régimen pre-registrada (docs/research/regimen_busqueda_20261108/PREREGISTRO.md) sobre el dataset |
| `tools/kaggle_grilla/sellado_cobertura_main.py` | (sin docstring) |
| `tools/kaggle_grilla/sellado_conteo_main.py` | (sin docstring) |
| `tools/kaggle_grilla/som_main.py` | Kernel: SessionOpenMomentum (celda sin_finde, congelada) en NQ sobre desarrollo + USATECH sellado (holdout o forward). Lo arma tools/som_seguimiento.py. |
| `tools/kaggle_grilla/tabla_main.py` | (sin docstring) |
| `tools/kaggle_grilla/turtles_oro_main.py` | Kernel: TURTLES-ORO (base congelada) sobre XAUUSD de desarrollo + sellado (holdout o forward). Lo arma tools/turtles_oro_seguimiento.py. |
| `tools/kaggle_grilla/u1_combo_e0_main.py` | (sin docstring) |
| `tools/kaggle_grilla/u1_cruzado_main.py` | (sin docstring) |
| `tools/kaggle_grilla/u1_oro_main.py` | (sin docstring) |
| `tools/kaggle_grilla/vwapb_holdout_main.py` | Kernel: holdout de la banda 3 del VWAP (reversión, objetivo VWAP, stop extremo; edgelab/research/m1_intradia.py::vwap_banda) sobre los |
| `tools/kaggle_grilla/vwapb_ops_main.py` | Kernel: operaciones POR DÍA de la reversión/continuación desde la banda del VWAP (edgelab/research/m1_intradia.py::vwap_banda) en |
| `tools/kaggle_hippocampus_ingest.py` | Verified aggregate evidence -> existing durable Hipocampo. Never a trial/edge. |
| `tools/kaggle_ideas_baratas_dax_desc_20261212.py` | Lote 8 de la ronda 2 del generador (2026-12-12): lectura DESC de las 5 celdas DAX de la tanda T1 de «ideas baratas» (IBS en el |
| `tools/kaggle_ideas_baratas_desc_20261212.py` | Lote 6 de la ronda 2 del generador (2026-12-12): lectura DESC de las celdas de las tandas T1 y T2 de «ideas baratas» que corren sobre |
| `tools/kaggle_ideas_baratas_variantes_desc_20261212.py` | Lote 9 de la ronda 2 (2026-12-12): variantes operables de las dos reglas madre que replicaron en REP (IBS en índices y temporada de |
| `tools/kaggle_ideas_t3_cripto.py` | Arma el script autocontenido que mide en Kaggle las 3 celdas cripto de la tanda 3 que pasaron la puerta de costo. |
| `tools/kaggle_kernel.py` | Lanza y consulta kernels PRIVADOS de Kaggle (con GPU opcional) por la API de www.kaggle.com, usando la credencial que el entorno inyecta |
| `tools/kaggle_launch.py` | Lanza un kernel de Kaggle SOLO si todos los datos que necesita existen hoy en Kaggle. Antes de gastar tiempo de kernel: |
| `tools/kaggle_leer_salida.py` | Arma un script de Kaggle que lee la salida de OTRO notebook (fuente de kernel) con código del repo embebido y vuelca al log |
| `tools/kaggle_lote_multiple.py` | Lote múltiple: muchas ideas baratas de un mercado por idea, en UNA sesión de Kaggle (diseño: docs/research/generador_ronda2_20261211/LOTE_MULTIPLE.md). |
| `tools/kaggle_mapa_potencia_20261211.py` | Arma el script autocontenido del «mapa de potencia y N efectivo por clase» (segunda ronda del generador, 2026-12-11) para un notebook |
| `tools/kaggle_mini_builder/__init__.py` | Mini-Builder vectorizado para Kaggle (Fase 1 GPU matricial + Fase 2 CPU Numba + bloques modulares). |
| `tools/kaggle_mini_builder/bloques_base.py` | Base modular para bloques del Mini-Builder Kaggle (registros tipo SQX + utilidades causales). |
| `tools/kaggle_mini_builder/bloques_contexto.py` | Implementación modular de los 11 bloques de CONTEXTO de `catalogo_bloques.json`. |
| `tools/kaggle_mini_builder/bloques_gatillo.py` | Implementación modular de los 12 bloques de GATILLO de `catalogo_bloques.json`. |
| `tools/kaggle_mini_builder/bloques_salida.py` | Implementación modular de los 6 bloques de SALIDA de `catalogo_bloques.json`. |
| `tools/kaggle_mini_builder/bloques_stop.py` | Módulo de órdenes STOP intrabarra (SQX + AlgoCloud ORDERS STOP) y selector por estabilidad temporal. |
| `tools/kaggle_mini_builder/compositor.py` | Compositor modular del Mini-Builder Kaggle: activa/desactiva bloques estilo SQX y corre Fase 1. |
| `tools/kaggle_mini_builder/contratos.py` | Contratos y validadores del catálogo de bloques del Mini-Builder Kaggle. |
| `tools/kaggle_mini_builder/empacar_kaggle.py` | Empaqueta el Mini-Builder en un script autocontenido de 1 archivo listo para `tools/kaggle_launch.py --gpu`. |
| `tools/kaggle_mini_builder/fase1_gpu_matricial.py` | Fase 1 (GPU matricial con fallback NumPy): barrido masivo REAL + N nulos + ortogonalidad. |
| `tools/kaggle_mini_builder/fase2_cpu_numba.py` | Fase 2 (CPU Numba con fallback Python): simulación secuencial estricta para sobrevivientes de Fase 1. |
| `tools/kaggle_mini_builder/loader_datos.py` | Cargador de datos DESC-only + generador de nulos por sesión para el Mini-Builder Kaggle. |
| `tools/kaggle_mini_builder/mini_builder_kaggle_bundle.py` | Bundle autocontenido del Mini-Builder Kaggle (Fase 1 GPU + 5 Nulos -> Fase 2 CPU Numba). |
| `tools/kaggle_mini_builder/motor_intradia.py` | Mini-Builder INTRADÍA con bloques de mecanismos con señal conocida (MOTOR_MINI_BUILDER_INTRADIA, 2026-12-05). |
| `tools/kaggle_mini_builder/orquestar_builder.py` | Orquestador CLI del Mini-Builder Kaggle (validación de catálogo y dimensionamiento). |
| `tools/kaggle_mini_builder/run_kaggle_mini_builder.py` | Runner extremo-a-extremo del Mini-Builder Kaggle (Fase 1 diaria + 20 Nulos por bloque -> Fase 2 CPU Numba). |
| `tools/kaggle_mini_builder/run_motor_mini_builder.py` | Validador del Mini-Builder como MOTOR (pre-registrable): Real vs >=39 corridas nulas por bloques de días. |
| `tools/kaggle_orquestador.py` | Orquestador automático zero-token para las 3 cuentas de Kaggle (EdgeLab 2026-12-03). |
| `tools/kaggle_publish_release.py` | Publica la release como dataset PRIVADO de Kaggle y verifica lo publicado. |
| `tools/kaggle_recorte_desc_20261212.py` | Cuaderno de una sola corrida (cuenta principal de Kaggle) que escribe los 14 archivos M1 de futuros NT8 recortados a las sesiones DESC |
| `tools/kaggle_ruptura3h_regimen_20261212.py` | Arma el script del cuaderno privado de Kaggle de RUPTURA3H-REGIMEN (pre-registro |
| `tools/kaggle_rupturas_historia_20261212.py` | Arma el script autocontenido del cuaderno privado de Kaggle de RUPTURAS-HISTORIA (pre-registro |
| `tools/kaggle_space_index.py` | Genera KAGGLE_SPACE_INDEX.md/json: el mapa del espacio de Kaggle (datasets por estado y kernels por familia). |
| `tools/kaggle_space_label.py` | Señaliza el espacio de datasets de Kaggle según config/kaggle_space_map_*.json. |
| `tools/kaggle_spec_v2.py` | Technical aggregate jobs only, NOT certified research data. |
| `tools/kaggle_subasta_tesoro_20261211.py` | Arma el script autocontenido de la medición pre-registrada SUBASTA_TESORO (ciclo de subastas del Tesoro en ZN y ZB) para un notebook |
| `tools/kaggle_subastas_tesoro_20261211.py` | Arma el script de Kaggle de SUBASTAS-TESORO (pre-registro docs/research/subastas_tesoro_20261211/PREREGISTRO.md). |
| `tools/kaggle_tick_microestructura_p3_20261225/run.py` | EdgeLab P3: Auditoria de spreads reales en ticks + 12 hipotesis de microestructura/OFI y limites pasivos. |
| `tools/kaggle_transferencia_20261211.py` | Arma el script autocontenido que corre la medición pre-registrada del generador por transferencia dentro de un notebook de Kaggle. |
| `tools/kaggle_volumen_reversion_20261211.py` | Arma el script de Kaggle de VOLUMEN-REVERSION (pre-registro docs/research/volumen_reversion_20261211/PREREGISTRO.md). |
| `tools/kernels_todos_los_activos.py` | ¿Corren los 6 kernels en TODOS los activos, o sólo en 6E? |
| `tools/l2_absorption_geometry_check.py` | Chequeo de construcción de SUG-ABS-BARRIER antes de gastar la partición reservada (2026-09-24). |
| `tools/l2_asof_features.py` | Causal, instrument-neutral MBP-10 observables; no forecast or price outcomes. |
| `tools/l2_atlas_absorption.py` | Atlas L2 — primer lote: absorción en GC 08-26 pre-holdout (docs/research/ATLAS_CAPA_DESCRIPTIVA_20260924.md). |
| `tools/l2_daily_intake.py` | Orquesta el intake de UNA sesion L2 nueva: CSV crudo ya presente en disco -> parquet |
| `tools/l2_detector_nulls.py` | Plan L2 0.6: ¿los detectores provisionales (iceberg, spoof, absorcion) superan a su nulo? TARGET-FREE. |
| `tools/l2_fast_book.py` | Reconstruccion rapida del libro L2 (MBP-10) por sesion con Numba: snapshots por segundo + celdas de trades. |
| `tools/l2_intake_sweep.py` | Barrido de intake L2: procesa todos los CSV nuevos de una carpeta y valida la continuidad. |
| `tools/l2_labels_utc.py` | Etiquetas de clima L2 NQ → versión UTC para research (Entrada 067, punto 2). |
| `tools/l2_pairing_preflight.py` | Instrument-neutral custody and exact ordered-tape preflight. Never outcomes. |
| `tools/l2_phase0_metrics.py` | Fase 0 L2 sobre sesiones PRE-HOLDOUT: QA por sesion, lista de dias defectuosos, tabla de costos y reloj. |
| `tools/l2_phase2_info.py` | L2 Fase 2 — informacion condicional del libro tras la latencia (GC 08-26, pre-holdout). |
| `tools/l2_public_pilot.py` | P0: exploratory BTC minute-flow proxies; no strategy or fill simulation. |
| `tools/literatura.py` | Búsqueda de literatura para EdgeLab con APIs oficiales y gratuitas (no Google Scholar: sus términos prohíben el |
| `tools/londres_revierte_asia_fx_20261217.py` | LONDRES_REVIERTE_ASIA_FX_20261217: en 6E y 6B, opera en contra de una sesión asiática grande (18:00 → 03:00 NY) desde 03:05 hasta 09:30 |
| `tools/lote10_mecanismos_desc.py` | LOTE10: de qué pieza sale la ganancia bruta de T, R, Z, SOM y Franklin en NQ, y si V tiene curva estable en algún mercado. Sólo DESC |
| `tools/lote10_regimen.py` | Lectura de régimen (desde 2020-01-01) de los lotes 9 y 10, sólo DESC, desde las operaciones que dejaron sus cuadernos de Kaggle. |
| `tools/lote10_som_rep.py` | SOM sin trailing en los meses REP de HOLDOUT-A5 (pre-registro docs/research/mecanismos_trz_20261212/PREREGISTRO_SOM_REP.md). |
| `tools/lote9_intradia_desc.py` | LOTE9_INTRADIA en DESC: las estrategias intradía sin IBS del pre-registro docs/research/ideas_baratas_20261212/PREREGISTRO_LOTE9.md |
| `tools/lucid_canastas.py` | Las canastas vigentes (cartera v2, v3, B y v2+B) en LucidFlex 25K con sus 4 configuraciones oficiales y variantes de tamaño y de retiro. |
| `tools/lucid_guia.py` | LucidFlex con el marco de la guía «Cómo exprimir a las casas de fondeo» (EV por examen comprado, cascada evaluación → primer retiro → |
| `tools/lucid_plan.py` | LUCID-PLAN: qué conviene hacer en LucidFlex para ganar más, con el piso y el DLL simulados DENTRO del día, y la reproducción del plan |
| `tools/lucidflex_rinse.py` | LucidFlex 25K «rinse» (reel @la.tradez, 2026-11-17, pedido de Nico: «hacé tu propia investigación y cálculos»). |
| `tools/luximb_a5.py` | LUXIMB-A5 (pre-registro docs/research/luximb_a5_20261118/PREREGISTRO.md): impulsos de LUX-IMB con zonas en el 25 % inicial, primera |
| `tools/luximb_hvn.py` | LUXIMB-HVN (docs/research/luximb_hvn_20261111/PREREGISTRO.md): construir, lanzar y traer las tablas de Kaggle. |
| `tools/luximb_hvn_analisis.py` | Análisis EXPLORATORIO de LUXIMB-HVN sobre las tablas de DESARROLLO (docs/research/luximb_hvn_20261111/PREREGISTRO.md §5). |
| `tools/luximb_hvn_confirmar.py` | Análisis CONGELADO de la confirmación de H-ZONAS (docs/research/luximb_hvn_20261111/CONFIRMACION_H_ZONAS.md). Una sola vez, |
| `tools/luximb_parity/bandas_concentracion.py` | Bandas de concentración OG+VI sobre un bundle LUX-IMB M1 del visor: lista de bandas y calibración del umbral. |
| `tools/luximb_parity/build_luximb_fx_bundle.py` | Bundle del visor para FX de Dukascopy (JForex: timestamp UTC, bid, ask, last=mid): velas M1 y 25t + zonas LUX-IMB. |
| `tools/luximb_parity/build_luximb_nq_m1_bundle.py` | Bundle del visor: NQ (un contrato, sin merge ni back-adjust) en velas M1 + zonas LUX-IMB (OG + VI). |
| `tools/luximb_parity/build_luximb_spot_m1_bundle.py` | Bundle del visor con velas M1 de Dukascopy (spot/CFD, p. ej. USATECH ~ NQ) + zonas LUX-IMB (OG+VI). Target-free. |
| `tools/luximb_parity/comparar_zonas_futuro_vs_cfd.py` | ¿Las zonas LUX-IMB (OG/VI) del futuro y del CFD nacen en el mismo lugar y momento? Target-free (sólo geometría y tiempo). |
| `tools/luximb_parity/comportamiento_coincidentes.py` | ¿El precio del futuro se comporta distinto en las zonas LUX-IMB que también nacen en el índice (CFD) que en las que no? |
| `tools/luximb_parity/convertir_tick_history.py` | Convierte EdgeLab Tick History (<yyyyMMdd>.Last.utc.txt: 'yyyyMMdd HHmmss fffffff;last;bid;ask;volume', UTC) al formato |
| `tools/luximb_parity/describir_impulsos.py` | Descripcion target-free de los impulsos marcados (nada posterior a la marca). Uso: describir_impulsos.py <bundle> <impulsos.json>... |
| `tools/luximb_parity/gc_150t_full_experiment.py` | Experimento Completo GC 150t Escalonadas: |
| `tools/luximb_parity/gc_150t_grid_visual.py` | Exploración visual (Fase 1): grilla de 300 combinaciones de SL/TP/BE para escalonadas 150t en GC. |
| `tools/luximb_parity/luximb_dash_periodos.py` | Tablero del visor (simulacion visual) recalculado por contrato de NQ, mas la version realista de M11. |
| `tools/luximb_parity/luximb_escalonadas.py` | Picos escalonados (detector existente `tools/escalonadas_det.py`, familia «IPC estilo NQ», confirmacion por precio) |
| `tools/luximb_parity/luximb_holdout_regla_visor.py` | REGLA CONGELADA para el holdout (>= 2026-10-01): fade "fin de caja -> inicio de zona" de LUX-IMB en NQ. |
| `tools/luximb_parity/luximb_impulsos.py` | Impulsos amplios, rapidos y que atraviesan muchas zonas LUX-IMB (OG + VI) vivas. Target-free: solo geometria. |
| `tools/luximb_parity/luximb_m10.py` | M10 — transporte de H1 (M9-H_m), H2 (M5) y H3 (M8-A1 vida 200) a MYM, GC, 6E, 6B, 6J, MBT (descubrimiento). |
| `tools/luximb_parity/luximb_m10b.py` | M10b: H3 controlando por cobertura previa de las franjas (precio ya visitado). Ver enmienda M10b en el manifiesto M10. |
| `tools/luximb_parity/luximb_m11.py` | M11: grilla SL/TP/BE del fade "fin de caja -> inicio de zona", IS/OOS/ES. |
| `tools/luximb_parity/luximb_m4_penetracion.py` | M4: penetracion de vuelta dentro del impulso. Reglas en |
| `tools/luximb_parity/luximb_m5.py` | M5: vuelta al inicio cargado. Reglas: docs/research/luximb_parity_20261020/PREREGISTRO_M5_INICIO_CARGADO_LUXIMB_NQ_20261020.md |
| `tools/luximb_parity/luximb_m6.py` | M6: ruptura de escalonadas 150t sobre area cargada. Reglas: |
| `tools/luximb_parity/luximb_m7_es.py` | M7: "un area cargada de OG/VI frena el precio" — escalonadas en ES, descubrimiento. |
| `tools/luximb_parity/luximb_m7b.py` | M7b: control por volatilidad previa de M7-H2. Reglas: docs/research/luximb_parity_20261020/MANIFIESTO_M7B_CONTROL_VOLATILIDAD_ES_20261020.md |
| `tools/luximb_parity/luximb_m8_analisis.py` | M8 — Parte A (desbalance por vida, ajustado por contexto) y Parte B (GBM franjas vs GBM contexto). |
| `tools/luximb_parity/luximb_m8_features.py` | M8 — variables de franjas (adelante / interior / atras) por vida de zona + contexto + desenlaces, por impulso. |
| `tools/luximb_parity/luximb_m9.py` | M9: distancia y tiempo de la vuelta + zonas tomadas / restantes -> ¿llega a A antes que a X? |
| `tools/luximb_parity/luximb_outcomes.py` | Desenlaces M1/M2/M3 de los impulsos LUX-IMB segun |
| `tools/luximb_parity/luximb_recalculo_canonico_release.py` | Recálculo del candidato LUX-IMB (regla del visor, congelada el 2026-10-21) sobre el release canónico de Kaggle con costos canónicos. |
| `tools/luximb_parity/parity_luximb.py` | Paridad NT8 -> Python del ImbalanceDetectorLuxAlgoMTF (OG/VI sobre velas M1), en tres capas. |
| `tools/luximb_parity/vi_coincidentes_reaccion_rep.py` | Prueba pre-registrada (`docs/research/luximb_parity_20261020/PREREGISTRO_VI_COINCIDENTES_REACCION_20261022.md`): ¿los VI del |
| `tools/luximb_reacciones_pb.py` | LXR-PB (pre-registro: docs/research/luximb_reacciones_pb_20261206/PREREGISTRO.md). |
| `tools/m1_intradia.py` | ORB y pre-rango 08:12 sobre M1 de Dukascopy en Kaggle (edgelab/research/m1_intradia.py). |
| `tools/m1_largo.py` | M1 real de futuros (NT8, 2006 → frontera) sobre las estrategias externas y prueba de régimen análogo |
| `tools/m1_relval_eventos_20261127.py` | M1-RELVAL-EVENTOS-20Y: Dispersión Cross-Índice, Overnight vs RTH, Pre-FOMC y Varianza Realizada M1 (2006-2026-09). |
| `tools/m1_speed_check.py` | Compara `edgelab_data.load_m1` (rápida) con `_load_m1_slow` (original): tiempo y igualdad exacta. Uso: EDGELAB_DATA_ROOTS=/data/fakeroot python tools/m1_speed_check.py GC 2026-04-01 2026-06-30 |
| `tools/macro_cta_vrp_20261127.py` | MACRO-CTA-VRP-20Y: Tendencia Multi-Horizonte No-Equity, Term Structure VIX/VIX3M, Tasas Reales y Vol-Managed (2006-2026-09). |
| `tools/macro_literatura.py` | Ideas de la literatura en Kaggle (edgelab/research/macro_literatura.py). |
| `tools/macro_risk_premia_20261127.py` | MACRO-RISK-PREMIA: 5 Primas de Riesgo y Momentum Multi-Clase sobre ETFs Ajustados (2006-2026-09). |
| `tools/make_agent_readme.py` | Escribe README_AGENTES.md de la release con tablas calculadas a partir de las partes por activo. |
| `tools/make_discovery_family_specs.py` | Genera las especificaciones por familia (config/discovery/families/*.json) y los grupos de activos. Cada familia = una hipótesis económica. |
| `tools/make_release_report.py` | Genera docs/infra/LIQUID_RELEASE_20261014.md y ISSUE_RESOLUTION_LOG_20261014.json desde los metadatos de la release. |
| `tools/manifiesto_datos.py` | Identidad de los parquets de `data/` — hashes versionados, contenido afuera. |
| `tools/manifiesto_oraculos.py` | Manifiesto de identidad de `oracles/` — hashes versionados, contenido afuera. |
| `tools/mapa_info_costo_analisis.py` | IVC: mapa de información contra costo (manifiesto docs/research/MANIFIESTO_MAPA_INFO_COSTO_20260926.md §5-6). |
| `tools/mapa_info_costo_kaggle.py` | IVC: grilla de 5 minutos con estados causales y retornos futuros del medio, por sesión (manifiesto |
| `tools/mapa_recursos.py` | Generador de `docs/RECURSOS_EDGELAB.md` — directorio único y visible de todos los recursos de EdgeLab. |
| `tools/marco_sin_forward.py` | Paso 3 (Post-Auditoria): Marco Estadistico Sin Forward Corregido + Kernel Kaggle CSCV/DSR/Bayes 20k. |
| `tools/mcp_cliente.py` | Cliente MCP (HTTP «streamable», JSON-RPC) para StrategyQuant X y MetaTrader 5 desde EdgeLab (2026-11-14). |
| `tools/mcpt_mgc_ema.py` | Full-pipeline intraday permutation test for the MGC EMA headline. |
| `tools/mecanismos_v5.py` | Catálogo v5 de mecanismos del Mini-Builder (2026-12-08): cada bloque ES la función fuente, importada, no una traducción. |
| `tools/medir_spread_main.py` | Kernel de Kaggle: spread MEDIDO de un futuro del release con el criterio del atlas v4 (para instrumentos sin spread en costos). |
| `tools/medir_spread_ticks_nt8.py` | Spread MEDIDO de futuros desde los ticks que exporta el AddOn EdgeLabSpreadNoEquity de NT8 (local, sin P&L). |
| `tools/mejora_ronda2.py` | Mejora ronda 2 (docs/research/mejora_estrategias_20261116/CRITERIOS_Y_PLAN.md §15): tamaño por regla (fijo / R constante / raíz) en SOM, |
| `tools/mejora_sf.py` | MEJORA-SF: filtros causales con mecanismo para SOM y Franklin, DESC → REP con K49 (pre-registro docs/research/mejora_sf_20261119/PREREGISTRO.md). |
| `tools/mejora_som.py` | Mejora de SOM (docs/research/mejora_estrategias_20261116/CRITERIOS_Y_PLAN.md §5): 14 variantes de una perilla, elección en años pares por |
| `tools/mejora_t.py` | Mejora de T de FundedSync (docs/research/mejora_estrategias_20261116/CRITERIOS_Y_PLAN.md §10): 6 variantes de una perilla, elección en |
| `tools/mejora_turtles_oro.py` | Turtles 55/20 en oro con cierre del viernes: réplica en 2004–2010 (no mirado) y mejora con el método de |
| `tools/mejoras_cartera.py` | Mejoras de la cartera (pre-registro docs/research/cartera_20261116/PREREGISTRO_MEJORAS.md). |
| `tools/metaanalisis_embudo.py` | Meta-análisis entre instrumentos de UNA regla congelada a partir de los estados del embudo (2026-10-26). |
| `tools/metasimu_futuros_20261205.py` | METASIMU_FUTUROS: el motor del MetaSimu (V2_ref y V3-T) sobre 14 futuros CME ajustados por roll, sin ETF (pre-registro |
| `tools/metasimu_futuros_d1_conectado.py` | METASIMU_FUTUROS_D1_CONECTADO: universo D1 puro (roll ajustado K68, 0 reglas H1) + SQX STOP D1 + AlgoCloud SCORES. |
| `tools/metasimu_m1_construir_universo.py` | Módulo 1 (`META_SIMULADOR_EDGELAB`): construye y cachea el universo 20y multi-activo/D1+H1 y sella HOLDOUT A5 en NaN. |
| `tools/metasimu_m2_n_y_protocolos.py` | Módulo 2 (`META_SIMULADOR_EDGELAB`): Máquina del Tiempo (7 orígenes 2012..2024), competencia de protocolos y 4 ejes de N. |
| `tools/metasimu_m3_predictores_y_decaimiento.py` | Módulo 3 (`META_SIMULADOR_EDGELAB`): Predictores causales, curvas de decaimiento (Half-Life), regeneración y régimen. |
| `tools/metasimu_m4_benchmark_actual.py` | Módulo 4 (`META_SIMULADOR_EDGELAB`): Benchmark de confianza del EdgeLab actual + síntesis ejecutiva M1-M4. |
| `tools/metasimu_m5_beta_timing.py` | METASIMU_BETA_TIMING (M5, auditoría Claude 2026-11-28): ¿lo que elige el meta-simulador acierta el momento o sólo está expuesto? |
| `tools/metasimu_v2_holdout.py` | Apertura única del HOLDOUT A5 de `META_SIMULADOR_EDGELAB_V2`: el motor configurado (generador fechado simétrico + P1 Top-10 por t, |
| `tools/metasimu_v2_m1_universo.py` | Módulo V2-M1 (`META_SIMULADOR_EDGELAB_V2`): construye o enriquece universo 56 series 20y + timing 100 despl. + estado macro + guarda A5. |
| `tools/metodo_hobbiecode.py` | METODO_HOBBIECODE (EF2, sólo DESC de A5): el método de un usuario de StrategyQuant con cuentas auditadas, medido como proceso. |
| `tools/mgc_direction_diagnostic.py` | MGC EMA headline: long/short split, random-direction nulls, concentration, D0/D1/D2. Pre-registered in |
| `tools/mgc_direction_maxnull.py` | Enmienda 1 del pre-registro: nulo de máximo sobre 21 celdas normales con dirección sorteada por sesión. |
| `tools/mgc_family_t1.py` | PREREGISTRO_FAMILIA_20261004 T1: media de las 21 celdas normales bajo dirección sorteada por sesión. |
| `tools/mgc_family_t2.py` | PREREGISTRO_FAMILIA_20261004 T2: información direccional por horizonte, sin SL/TP, nulo por sesión. |
| `tools/migrate_canonical_ticks.py` | (sin docstring) |
| `tools/migrate_edgelab_to_kaggle.py` | (sin docstring) |
| `tools/mini_builder_paridad_placebo_20261205.py` | MINI_BUILDER_BLOQUES_NATIVOS (EF2, sólo DESC): ¿los gatillos diarios nativos del catálogo v2 le ganan a su placebo? |
| `tools/mini_builder_tom_ventana_20261205.py` | MINI_BUILDER_TOM_VENTANA (EF2, sólo DESC): ¿el fin de mes corregido del catálogo v3 le gana a su placebo? |
| `tools/mini_builder_v2_holdout.py` | MINI_BUILDER_V2_CONGELADO: apertura única del HOLDOUT A5 del conjunto de firmas v2 del Mini-Builder, congelado tal como se publicó |
| `tools/mirror_l2_attempts.py` | Frozen causal A/B attempts, not a retrospective completed-mirror detector. |
| `tools/mirror_landmark.py` | Freeze a causal A/B candidate; expose progress landmarks without outcomes. |
| `tools/missing_exports_report.py` | Lista de exports NT8 que faltan para completar o mejorar la release (por activo, contrato y rango de fechas). |
| `tools/mm_qi.py` | MM-QI: provisión pasiva de liquidez filtrada por QI (manifiesto docs/research/MANIFIESTO_MM_QI_L2_20260924.md, |
| `tools/mnq_escalonadas_grid.py` | MNQ-ESCALONADAS-ESCALAS — docs/research/MANIFIESTO_MNQ_ESCALONADAS_ESCALAS_20260930.md (+ enmienda 1). |
| `tools/mnq_l2_prepare.py` | One-command LOCAL export. Target-free only; no return/fill/SL/TP engine. |
| `tools/mnq_l2_prepare_v2.py` | V2 DIAGNOSTIC CANDIDATE: observed publication boundary + peak-time snapshots. |
| `tools/motor_estados.py` | MOTOR_ESTADOS: regla por estado de los dos días anteriores en índices D1 (pedido de Nico, 2026-12-09). |
| `tools/motor_estados_extremo.py` | MOTOR_ESTADOS_EXTREMO: ¿la expansión del rango (o un segundo cierre extremo) agrega a la reversión tras un cierre en el mínimo? |
| `tools/motor_mini_builder_mejoras_20261205.py` | MOTOR_MINI_BUILDER_MEJORAS (EF2, sólo DESC): variantes del motor Mini-Builder en índices, desarrollo DESC-A → evaluación DESC-B. |
| `tools/motor_prop_fase0.py` | MOTOR_PROP, fase 0 (E0, sin retornos): ¿las entradas que ya existen sirven en una cuenta prop intradía con un stop operable? |
| `tools/motor_regimen_unificado_a5.py` | Motor 2 Etapas Unificado sobre Toda la Base (`SERIES_DIARIAS` + Tier 1A + Tier 1B + Tier 2/3) bajo HOLDOUT-A5. |
| `tools/motor_v3_20261130.py` | MOTOR_V3 (EF2, sólo DESC+REP): exceso de caja nativo, topes por activo y arquetipo y tres criterios de selección. |
| `tools/motor_v3c_20261208.py` | MOTOR_V3C (EF2, sólo DESC+REP): el motor V3-T con los errores ya reconocidos corregidos y leído en dos preguntas (LECTURA-A1). |
| `tools/motor_v3c_regenerar_20270101.py` | MOTOR V3-C, regeneración anual del 1 de enero de 2027 (item 6 del handoff, docs/research/HANDOFF_PLAN_NICO_20261211.md). |
| `tools/motor_v4_primas_20261205.py` | MOTOR_V4_PRIMAS (EF2, sólo DESC+REP): ¿darle al motor V3-T primas fechadas nuevas mejora el proceso contra su placebo? |
| `tools/muestra_banco.py` | Corre las cuatro fuentes de muestra para la confirmación contra su base en el banco de señales plantadas (2026-12-12). |
| `tools/muestra_nulos.py` | Falsos de F12, P12 y F24 con 1.000 mundos nulos nuevos por familia y nulo (MUESTRA_NULOS, 2026-12-12). |
| `tools/mvc1_holdout_a6.py` | MVC1_HOLDOUT_A6: lectura informativa (HOLDOUT-A6 §A6-2) del HOLDOUT A5 de MVC1 (`MACRO_CTA_VRP_20Y`), en exceso de caja (K66). |
| `tools/neto_pistas.py` | NETO-PISTAS: R (AtrPhase) y Z (ZetaTrend) en R con los controles de T, y esquemas de tamaño para Franklin y SOM |
| `tools/ng_eia_continuacion_20261217.py` | NG_EIA_CONTINUACION_20261217: futuro de gas, a favor del movimiento 10:30–10:45 NY tras el informe de inventarios del jueves. |
| `tools/nominacion_forzada.py` | Nominación forzada al holdout (relanzamiento_causal_20261102/PREREGISTRO_NOMINACION_FORZADA.md, decisión de Nico): por familia del |
| `tools/noticias_calendario.py` | Construye `config/noticias/calendario_usd_tier1.csv` desde las transcripciones de `config/noticias/crudo/`. |
| `tools/noticias_fed_historico.py` | Transcribe las fechas FOMC 2008-2022 de las páginas oficiales de la Fed a `config/noticias/crudo/fed_2008_2022.txt`. |
| `tools/noticias_impacto_operaciones.py` | Cuenta (target-free) cuántas operaciones/eventos ya publicados cruzan una ventana de noticia (`edgelab.noticias`). |
| `tools/nq_cruce25_clima.py` | NQ-CRUCE25-CLIMA — pre-registro docs/research/MANIFIESTO_NQ_CRUCE25_POR_CLIMA_L2_20260929.md (v2, tras Entrada 067). |
| `tools/nq_l2_explore.py` | Exploración L2 de NQ (manifiesto docs/research/MANIFIESTO_NQ_L2_EXPLORACION_20260924.md, OK de Nico 2026-09-24). |
| `tools/nq_l2_synergy.py` | Absorción como amplificador de contexto, NQ L2 (manifiesto docs/research/MANIFIESTO_NQ_L2_SINERGIA_ABSORCION_20260924.md, |
| `tools/nq_largos_apertura_a5.py` | NQ_LARGOS_APERTURA (EF5, 2026-12-05): lectura única de los meses HOLDOUT de A5 desde 2020-01 hasta 2026-09-30 de SOM_L + FRANKLIN_L |
| `tools/nt8_cartera_harness/barras_sinteticas.py` | Velas M1 sinteticas tipo NQ (paseo aleatorio con volatilidad intradia y rachas de tendencia) en horario CME Globex. |
| `tools/nt8_cartera_paridad.py` | Paridad de EdgeLabCartera fuera de NT8 (2026-11-25). |
| `tools/nt8_compilar.py` | Compila estrategias NT8 del repo FUERA de NinjaTrader (mono mcs + stub de la API en tools/nt8_stub/NT8Stub.cs). |
| `tools/nt8_limpiar_csproj.py` | Saca del proyecto de NinjaTrader los artefactos de build que compila como fuente. |
| `tools/nt8_reexport_merge.py` | Fusiona la re-exportación NT8 del 2026-10-04/05 (AddOn EdgeLab Tick History) con el parquet canónico previo de |
| `tools/nt8_sellado_diario.py` | Ticks diarios de NT8 -> dataset sellado de Kaggle (2026-11-01, Nico: «para los ticks tengo NT8»; «el SV1 tiene que usar Kaggle»). |
| `tools/nullius_banco.py` | Corre el protocolo de control de Nullius contra la cadena estándar en el banco de señales plantadas (2026-12-11). |
| `tools/nyo_ruptura_20261203.py` | NYO_RUPTURA (EF2, sólo meses DESC de A5): la ruptura comprada en la apertura de Nueva York, como UNA hipótesis, en ES y YM. |
| `tools/op1_niveles.py` | Análisis CONGELADO de OP-1 (docs/research/hft_clusters_u1_20261110/PREREGISTRO_OP1.md): R neto de la orden límite en el nivel limpio, |
| `tools/op2_clusters.py` | Análisis CONGELADO de OP-2 (docs/research/hft_clusters_u1_20261110/PREREGISTRO_OP2.md): R neto de la continuación a mercado en el |
| `tools/op2_holdout.py` | Análisis CONGELADO de la apertura exploratoria del holdout de HFT_RUPTURA |
| `tools/optimizar_cartera_v2.py` | Paso 6: Optimizacion de Carteras OOS (Walk-Forward Expandido 2021-07 -> 2026-09) + Generacion Kernel Kaggle MC 20K. |
| `tools/orb0100/gc_nocturno.py` | GC nocturno en abr-jun 2026 (preregistro PREREGISTRO_GC_NOCTURNO_20261021.md). Uso: gc_nocturno.py <out.json> <bundle>... |
| `tools/orb0100/orb0100.py` | ORB0100: rango 01:00-01:15 NY, ruptura por cierre de vela de 5 min. Grilla del manifiesto |
| `tools/orb0100/orb0100_replica.py` | Replicacion NQ abr-sep 2026 de la celda congelada (preregistro REPLICACION_NQ_ABR_SEP_PREREGISTRO_20261021.md). |
| `tools/orb0100/orb0100_v2.py` | ORB0100 V2: variantes alrededor de 1,5R/rango/mercado/VWAP en 8 activos (descubrimiento). |
| `tools/orb0100/orb_franjas.py` | ORB0100 NQ + franjas OG/VI. Reglas: docs/research/orb0100_20261021/MANIFIESTO_ORB0100_FRANJAS_OGVI_20261021.md |
| `tools/orb0100/orb_horarios.py` | ORB-HORARIOS: barrido de 44 ventanas x 2 reglas x 8 activos + embudo de confirmacion. |
| `tools/orb_confirmacion_o1.py` | Confirmación de ORB-A5 O1 (ORB de 5 min) en una sola lectura: holdout A5 de NQ/ES/YM + MidCap (EMD) y Russell (RTY) completos. |
| `tools/oro_a5.py` | ORO-A5, fase 0 (EF2, sin retornos con signo): por regla, mediana de fricción / riesgo (≤ 0,08 R, regla de EXTERNAS-28) y mediana del |
| `tools/ortogonalidad_mesetas.py` | Ortogonalidad de las mesetas amplias: ¿la misma regla con otros parámetros es una estrategia descorrelacionada? |
| `tools/ou1_study.py` | OU-1 — diagnóstico de reversión (Ornstein-Uhlenbeck) por activo × escala, y chequeo de mecanismo en las celdas de GC. |
| `tools/ou2_mid.py` | OU-2 — ¿la reversión de ZB a 5-15 min sobrevive con el precio medio bid/ask? (descarta el rebote bid-ask). SOLO información. |
| `tools/p1_spread_flujos_reales_20261225.py` | P1: Auditoría de spreads horarios medidos en ticks para MGC/SIL/MHG (reapertura) y 6J/MJY (fix Tokio). |
| `tools/p2_cripto_hyro_maker_20261225.py` | P2: Auditoría intrahora HyroTrader (10%/12%/15% vol) + frontera Maker (0-5 bps) vs Taker (20 bps) en cripto. |
| `tools/papel_m1.py` | Reglas de papel (config/cartera/altas.json) CONGELADAS, re-medidas sobre M1 de Dukascopy 2012–2026 (fuente M1DK, 2026-11-15). |
| `tools/paridad_atrphase_nt8.py` | Paridad del algoritmo de nt8/strategies/EdgeLabAtrPhaseStop.cs contra el simulador de EdgeLab (run_r): reimplementación línea a línea de la |
| `tools/paridad_avolzonepoi2.py` | Paridad aVolZonePOI2 NT8 <-> Python: bloques (score, nivel, franja), zonas y clasificación orderblock. |
| `tools/paridad_avolzonesimple.py` | Paridad NT8 ↔ Python de AVolZoneSimple, capa 1: el algoritmo. |
| `tools/paridad_hftimpulse.py` | Paridad NT8 ↔ Python de HFTImpulseZones_P. |
| `tools/paridad_hftzones_nq.py` | Paridad del motor de zonas HFT: NT8 (`.cs`) contra el espejo Python. |
| `tools/paridad_hftzones_nq_v2.py` | Comparador y arnés de paridad HFTZones NQ V2. |
| `tools/paridad_imagen_vendedor_20261130.py` | Paridad de las 14 curvas de FundedSync contra la imagen del vendedor (2026-11-30), con tramos limpios y sin ajustes por módulo. |
| `tools/paridad_jforex_u1.py` | Paridad JForex ↔ Python de la señal U1-CRUZADO causal (2026-11-02). |
| `tools/paridad_oraculo.py` | Driver de paridad kernel Python <-> oraculo NT8, para un indicador y un contrato. |
| `tools/paridad_proveedor_lucid_nt8.py` | Paridad de proveedor Lucid (research-v2) ↔ NinjaTrader (solape jul-2025 → jun-2026), sesión por sesión. Target-free. |
| `tools/paridad_volticksdef.py` | (sin docstring) |
| `tools/patch_emacorridortrendvol_anchors.py` | (sin docstring) |
| `tools/patch_hft_v2_oracle_termination.py` | Agrega y puebla la columna termination_reason en hft_zones_v2 de forma causal y determinista. |
| `tools/peaks_learn.py` | Detector de «picos consecutivos» (acumulaciones de liquidez) aprendido de las etiquetas de Nico. Versión 0. |
| `tools/peaks_learn_v1.py` | Detector de «picos consecutivos» v1: candidatos amplios + rasgos por zona + clasificador validado entre sesiones. |
| `tools/peaks_rule.py` | Detector de «picos consecutivos» v2 — regla de Nico: **cada pico no supera al anterior**. |
| `tools/perdidas_concentradas.py` | Dónde se concentran las pérdidas: stop corto relativo (pre-registro docs/research/cartera_20261116/PREREGISTRO_PERDIDAS_CONCENTRADAS.md). |
| `tools/picos_robustos_visor.py` | Capa del visor «Picos robustos» (diseño de Nico 2026-11-19): pares de picos y grupos con puntaje, por variante. M1. |
| `tools/pinning_qqq_nq_20261219.py` | PINNING_QQQ_NQ_20261219: en días de vencimiento de opciones de QQQ, NQ se acerca por la tarde al strike de mayor interés abierto |
| `tools/pivotes_barrido.py` | PIVOTES-BARRIDO-MES — OK de Nico 28/09. Manifiesto: docs/research/MANIFIESTO_PIVOTES_BARRIDO_MES_20260928.md |
| `tools/post_fomc_deriva_20261217.py` | POST_FOMC_DERIVA_20261217: sigue 10 sesiones la reacción 13:55 → 15:15 NY de ZN/ZB y 6E al comunicado del FOMC. |
| `tools/potencia_previa.py` | Potencia y frecuencia ANTES de invertir en una estrategia (mejora, holdout o forward): K27–K29 de |
| `tools/pre2006_ibs_y_temporada.py` | Réplica histórica limpia pre-2006 (`1990–2005`) de `IBS` y `TEMPORADA_RESULTADOS` (pre-registro 2026-12-12). |
| `tools/pre_fomc_holdout_a6.py` | PRE_FOMC_HOLDOUT_A6: lectura informativa (HOLDOUT-A6 §A6-2) del HOLDOUT A5 de PRE_FOMC_LIMPIO_20Y (núcleo ES/NQ/YM), roll ajustado. |
| `tools/pre_fomc_limpio_20261127.py` | PRE-FOMC-LIMPIO-20Y: Deriva Pre-FOMC con calendario 100% programado ex ante, salida 5 min antes del comunicado real, |
| `tools/pred004_analyze.py` | pred004_analyze.py — el instrumento que mide PRED-004 COMO FUE ESCRITA. |
| `tools/preregistro.py` | Pre-registro generado desde una especificación (acción 6 del plan del generador, 2026-12-11). |
| `tools/primas_holdout_a6.py` | PRIMAS_HOLDOUT_A6: apertura combinada (HOLDOUT-A6-3) del HOLDOUT A5 de las 5 familias de primas que pasaron el tamiz de la fábrica. |
| `tools/probe_new_ticks_deep.py` | Validacion profunda de muestras de ticks NUEVOS (fuera de los datasets Kaggle de Nico): |
| `tools/probe_tick_sources.py` | Sonda de solo lectura para verificar fuentes gratuitas de datos de tick (Dukascopy, Binance Futures, Exness). |
| `tools/proceso_generador.py` | Banco de pruebas de GENERADORES: mide un generador como proceso, no regla por regla (2026-12-05, pedido de Nico: «lo que más |
| `tools/profundizar_zgap_macro_a5.py` | Deep-dive de `ZONAS_GAPS` macro (`M15`/`M30`) en `NQ`, `ES`, `YM` + integración a cartera + pre-registro A5. |
| `tools/propfirm_ev_report.py` | Reporte de prop firms: para cada cuenta del catálogo, (1) el EV del participante sin ventaja (control de Hall), |
| `tools/propfirm_match.py` | La cuenta que mejor le calza a una estrategia (camino inverso del universo): dado instrumento, σ de la operación (ticks) y z bruto por operación (esperanza bruta / σ), |
| `tools/propfirm_refresh.py` | Refresca las reglas públicas de Lucid con el crawler existente (`edgelab.propfirm.crawl`) y avisa si cambió alguna página respecto de la línea base. |
| `tools/propfirm_reglas_cruce.py` | Cruce de las reglas detalladas por firma (incluidas las «escondidas»: topes por número de retiro, colchón, días |
| `tools/propfirm_thresholds.py` | Umbrales por cuenta, independientes del instrumento: σ de la operación (USD, ya con el tamaño) × costo/σ → z bruto mínimo y ρ requerido (ρ = z/0,8). |
| `tools/puerta_corrida.py` | Puerta unica pre-corrida (Capas 1-4): valida estado vivo, modulo, memoria activa, pre-registro y script antes de ejecutar. |
| `tools/puerta_despliegue.py` | Puerta de despliegue: ¿se puede habilitar el bot de una cuenta prop/real tal como está configurado? |
| `tools/quantlab_mt5_medir.py` | SessionOpenMomentum (traducción QuantLab MT5) en NQ/ES/YM con costos canónicos y en R (docs/research/quantlab_mt5_eas_20261116/PREREGISTRO_MEDICION.md). |
| `tools/query_remote_kaggle.py` | (sin docstring) |
| `tools/r2_recorrido_vs_friccion.py` | R2: recorrido bruto disponible vs friccion de viaje redondo. Manifiesto: docs/research/R2_RECORRIDO_VS_FRICCION_MANIFIESTO_20261014.md |
| `tools/r3_direccion.py` | R3: direccion a 15-60 min (familias A: persistencia de retorno, B: presion de flujo agresor). Manifiesto APROBADO y congelado: |
| `tools/rango_sesion_preholdout.py` | Rango de sesión (max − min) por trade_date, un contrato por día. |
| `tools/rank_hft_corridor_configs.py` | Evaluate target-free visual ranking of HFT corridor configurations. |
| `tools/razon_de_varianzas.py` | RAZÓN DE VARIANZAS (Lo–MacKinlay 1988) — ¿hay algo que ganarle a la tabla nula? |
| `tools/rb_usdjpy_ticks_check.py` | Chequeo de artefacto (sin selección, sin P&L nuevo de diseño): re-simula tick a tick las operaciones DESC 2016–2022 de RB-USDJPY |
| `tools/rebuild_hft_bundles_scaled.py` | Regenera los bundles 25t + HFT de los activos no-NQ con el perfil escalado (SCALED_FUNNEL_V1). |
| `tools/recomputo_canasta_estatica.py` | Recomputo contra ticks de la canasta estática del régimen corto (PREAPERTURA-ES, PREAPERTURA-NQ, DRC-YM-4) con los cortes congelados |
| `tools/reconstruct_avzvol_candidate_bar_map.py` | Timestamp-only structural QA of candidate AVZVOL bar identity, NOT research. |
| `tools/reconstruir_kernels.py` | Reconstruye TODOS los kernels commiteados con los módulos actuales (error O6 de |
| `tools/recortar_spot_holdout.py` | Recorta un dataset SPOT de Dukascopy en la frontera del holdout (HOLDOUT-A4) y deja la carpeta lista para subirla como |
| `tools/rectify_kaggle_manifest.py` | Rectify the Kaggle manifest from records plus captured remote inventory. |
| `tools/recut_holdout.py` | Re-corte fisico del holdout sobre los parquets que lo contienen (P-18). |
| `tools/reels_20261116.py` | Reels del 2026-11-16 (pre-registro docs/research/reels_20261116/PREREGISTRO.md): VIERNES_LUNES, DOS_VELAS, FRANKLIN y E0 de visitas. |
| `tools/refresh_decisions.py` | Recalcula las decisiones por sesión de una release YA escrita (p. ej. tras corregir el calendario derivado) SIN reescribir |
| `tools/regimen_escala_m1.py` | Etapa 0 en escala mayor (decisión de Nico, 2026-10-06): ¿persiste la tendencia (eficiencia) o la dirección en barras |
| `tools/regimen_estructural_diagnostico.py` | Diagnóstico estructural de regímenes cortos (1M–2M) sin lookahead frente a Nulo A (signo por sesión) y Nulo B (permutación temporal con fricción real). |
| `tools/regimen_etapa0.py` | Etapa 0 de VTD-DIR: validación target-free del detector de régimen (edgelab/regimes/state.py). |
| `tools/regimen_forward.py` | REGIMEN-FORWARD: vigilancia de la canasta T+R y de los regímenes de SOM y Franklin sobre los forwards que ya se producen |
| `tools/regimen_forward_tiempo.py` | REGIMEN-FORWARD, adenda de potencia (2026-11-19): tiempo hasta la decisión del e-proceso de la canasta T+R, por bootstrap en bloques de 5 |
| `tools/regimen_som_franklin.py` | REGIMEN-SOM-FRANKLIN: meseta, PBO y quiebre (procedimientos de T-REGIMEN) para SOM y Franklin |
| `tools/regimes_6e_stage1.py` | Familia 6E-REGIMES, etapa 1 target-free (protocolo: docs/research/FAMILIA_6E_REGIMENES_LIQUIDEZ_20260924.md). |
| `tools/registrar_campanias_20261020.py` | Registro retroactivo en el contador GLOBAL de las campanias con desenlaces corridas entre 2026-10-20 y 2026-10-22 |
| `tools/registrar_resultado_h2_65s.py` | Registra los resultados de la corrida de 65 sesiones de H2 + Escalon 5 en documentacion y git. |
| `tools/registro_global.py` | Contador GLOBAL de pruebas del proyecto (revisión 2026-10-04): consolida los registros por familia en un único |
| `tools/regla_cartera.py` | REGLA-CARTERA (2026-11-26): regla fija de construcción de cartera por suma de estrategias decorrelacionadas (elegible t ≥ 1,5 y ≥ 60 % |
| `tools/release_io.py` | Lector mínimo y seguro de la release `liquid_tick_v1` para scripts de research del repo de investigación. |
| `tools/remediciones.py` | Re-mediciones candidatas: cruza los cambios de medición (docs/research/CAMBIOS_DE_MEDICION.jsonl) con el índice de familias y con |
| `tools/remedir_canasta_causal.py` | Re-medición CAUSAL de las 7 reglas de la canasta del holdout (2026-11-02, Nico: «asegurate de que todas las estrategias sean |
| `tools/replay_p2_es_0626.py` | P2 Parity Replay for ES 06-26 aVolClusterPOI v0.5. |
| `tools/reportes.py` | Índice de los reportes del repo — generado del disco, nunca escrito a mano. |
| `tools/reproducir_gap_atr_marketplace.py` | Reproducción del frente 1 de la exploración del marketplace SQX (gap ATR en NQ) con código versionado. |
| `tools/rescate_macro_tf_a5.py` | Re-corrida con enfoque más macro (`M5` y `M15`) bajo `HOLDOUT-A5` (`2018-01 .. 2026-09`). |
| `tools/rescate_tier1a_a5.py` | Rescate sistemático del Tier 1A bajo partición HOLDOUT-A5 distribuida (2018-01 .. 2026-09). |
| `tools/rescate_tier1b_a5.py` | Rescate sistemático del Tier 1B bajo partición HOLDOUT-A5 distribuida (2018-01 .. 2026-09). |
| `tools/rescate_tier2_3_a5.py` | Rescate sistemático del Tier 2 (Cruzados) y Tier 3 (Indicadores Propios en R) bajo HOLDOUT-A5 (2018-01 .. 2026-09). |
| `tools/research_ema_reversion_nq.py` | tools/research_ema_reversion_nq.py |
| `tools/research_hft_absorption_probe.py` | tools/research_hft_absorption_probe.py |
| `tools/research_index.py` | Wrapper CLI para el índice FTS5/BM25 de investigación (`edgelab.research.research_index`). |
| `tools/research_ops/__init__.py` | Bounded operational prototype; not a research authority or ccbus replacement. |
| `tools/research_ops/admission.py` | Conservative metadata-only memory admission. Not a lease or job launcher. |
| `tools/research_ops/audits/audit_liquid_release.py` | Bounded independent liquid-release audit. Real inputs execute only in Kaggle. |
| `tools/research_ops/benchmark.py` | Fixed synthetic prior-bar range benchmark, not market replay or engine parity. |
| `tools/research_ops/checkpoints.py` | Durable, tamper-evident checkpoint ledger for frozen longevity work-plan units. |
| `tools/research_ops/cli.py` | CLI: explicit synthetic proposals, finite daemon, read-only observation. |
| `tools/research_ops/context_benchmark.py` | Bounded synthetic benchmark using the production NumPy/Pandas expressions. |
| `tools/research_ops/context_memo.py` | Bounded sequential memo for trusted, immutable causal context readers. |
| `tools/research_ops/design.py` | Structured proposal intake only; completeness never grants research authority. |
| `tools/research_ops/dispatch.py` | Durable read-only research budget ledger. Binds one reviewed plan + one frozen reviewer |
| `tools/research_ops/knowledge.py` | Bounded recall bridge: canonical EdgeBrain replay + canonical SSRN context packs. |
| `tools/research_ops/observer.py` | Read-only adapter for existing campaign state. No job control or raw data access. |
| `tools/research_ops/preflight.py` | Metadata-only canonical gate bridge. Never authorizes execution or coerces exploratory sources. |
| `tools/research_ops/research_cycle.py` | Knowledge-first finite research planning. No model, network, shell or market execution. |
| `tools/research_ops/snapshots.py` | Portable synthetic queue snapshots. No provider, remote storage or auto-resume. |
| `tools/research_ops/store.py` | Transactional finite queue with operational audit events. Never opens market data. |
| `tools/research_ops/work_plan.py` | Frozen longevity work-unit inventory. Metadata planning only, not execution. |
| `tools/research_ops/worker.py` | Fixed synthetic action only. Resource limits are NOT an untrusted-code sandbox. |
| `tools/resolve_nt8_bar_boundaries.py` | resolve_nt8_bar_boundaries.py — Resolutor de Frontera de Barras NT8 contra Stream de Ticks. |
| `tools/resolve_ssrn_semantic_debt.py` | (sin docstring) |
| `tools/resolver_desde_release.py` | Genera `docs/data_catalog/RESOLVER.json` desde el release líquido canónico (decisión de Nico, 2026-10-22). |
| `tools/review_avzvol_candidate_boundary_effect.py` | Opt-in sensitivity of ALREADY EXPOSED O5 to candidate post-boundary witnesses. |
| `tools/review_avzvol_control_comparability.py` | Outcome-blind covariate and support QA of exposed controls; not causal matching. |
| `tools/review_avzvol_entry_distance.py` | (sin docstring) |
| `tools/review_avzvol_entry_hypotheses.py` | Review ALREADY EXPOSED retest geometry to triage entry hypotheses, not trades. |
| `tools/review_avzvol_expiry_metadata.py` | Metadata-only comparison of pinned MNQ summaries to loaded official expiry table. |
| `tools/review_avzvol_exposed_direction.py` | Opt-in review of existing direction/continuation exports; no new market outcomes. |
| `tools/review_avzvol_exposed_o5.py` | AVZVOL exposed-export descriptive review, not a market/certification runner. |
| `tools/review_avzvol_indicator_screen.py` | Reproduce a descriptive screen of already-exposed export labels. |
| `tools/review_avzvol_o5_robustness.py` | Descriptive robustness of exposed O5, not new endpoints or certified research. |
| `tools/rezago_nocturno_chicos_20261219.py` | REZAGO_NOCTURNO_CHICOS_20261219: en la sesión nocturna de CME, cuando ES da un impulso de 5 minutos y el índice chico (RTY o EMD) no |
| `tools/robustez_rupturas.py` | Confianza sin forward para RB-DE40 y USDJPY-RUPTURA-3H (pre-registro docs/research/usdjpy_ruptura3h_20261211/PREREGISTRO_ROBUSTEZ.md): |
| `tools/roll_nt8.py` | Cambio de contrato del M1 continuo de NT8 (`MergeNonBackAdjusted`): fechas detectadas y cuánto aporta el salto a operaciones ya medidas. |
| `tools/rq5_regimen.py` | RQ5-REGIMEN: lectura pre-registrada (docs/research/rq5_regimen_20261119/PREREGISTRO.md) sobre OPS_DESC_REP.csv.gz de `a5_campana correr`. |
| `tools/run_algocloud_scores_cripto.py` | Runner EF2 de ALGOCLOUD_SCORES_CRIPTO (6 arquetipos SCORES AlgoCloud en Cripto PIT 1D). |
| `tools/run_batch_gc_jun26.py` | Batch converter para todas las sesiones de GC JUN26 excepto la sellada 20260618.csv. |
| `tools/run_campaign.py` | run_campaign.py — runner de campañas de fuerza bruta (F6.4). |
| `tools/run_cartera_multifrente_cripto_tradfi.py` | Cartera Multi-Frente (Cripto 1D+4H + Carril 2 + Macro MVC) y demo dry-run Re-Peg (Fase C). |
| `tools/run_cripto_4h_pre2021_y_squeeze.py` | Runner pre-registrado de CRIPTO_BUILDER_4H_PRE2021 (EF3, Fase A). |
| `tools/run_cripto_builder_4h_y_repeg.py` | Runner pre-registrado de CRIPTO_BUILDER_FLUJO_4H (EF2) + auditoria Re-Peg Dinamico 15m. |
| `tools/run_cripto_builder_flujo.py` | Runner pre-registrado de CRIPTO_BUILDER_FLUJO (EF2). |
| `tools/run_cripto_builder_v2.py` | Runner pre-registrado de CRIPTO_BUILDER_FLUJO_V2 sobre el Simulador Cripto Realista K28 (EF2). |
| `tools/run_cripto_builder_v3.py` | Runner EF2/EF3 de CRIPTO_BUILDER_V3 (1D+4H con AroonOsc + -NATR20 + Signal Netting y Spot 2018-2020). |
| `tools/run_cripto_combo_holdout_a5.py` | Confirmacion unica EF4 de CRIPTO_COMBO_HOLDOUT_A5 en HOLDOUT A5 (18m) + 32m pre-2021 (50m limpios). |
| `tools/run_cripto_hibrido_v31d_v24h.py` | Runner EF3 de CRIPTO_HIBRIDO_V31D_V24H (50% V3_1D [1.00x re-neutralizado] + 50% V2_4H_SQZ + Re-Peg 15m). |
| `tools/run_cripto_v2_pre2021_y_15m.py` | Runner pre-registrado de CRIPTO_BUILDER_V2_PRE2021 (EF3) + Calibracion intradia 15m. |
| `tools/run_edge_factory_census.py` | (sin docstring) |
| `tools/run_fabrica_frecuente_prop_v4.py` | Runner EF2/EF3 de FABRICA_FRECUENTE_PROP_V4 (Tanda 4 alta frecuencia ortogonal, HOLDOUT A5 sellado). |
| `tools/run_fabrica_primas_prop.py` | Runner EF2/EF3 de FABRICA_PRIMAS_PROP (2 pruebas BH en DESC+REP; HOLDOUT A5 y >= 2026-10-01 sellados). |
| `tools/run_fabrica_primas_prop_v2.py` | Runner EF2/EF3 de FABRICA_PRIMAS_PROP_V2 (Tanda 2, HOLDOUT A5 y >= 2026-10-01 sellados). |
| `tools/run_fabrica_primas_prop_v3.py` | Runner EF2/EF3 de FABRICA_PRIMAS_PROP_V3 (Tanda 3 sin sesgo equity, HOLDOUT A5 y >= 2026-10-01 sellados). |
| `tools/run_funnel_arrays.py` | CPU exploratory outcome runner with a supplied frozen split (+ optional EF0 custody and E4 multiplicity). |
| `tools/run_fx_stop_usdjpy_desc.py` | Evaluacion EF2/EF3 de estructuras STOP en USDJPY DESC virgen (2012-01 -> 2026-09). |
| `tools/run_mgc_ema_screen.py` | (sin docstring) |
| `tools/run_mgc_nonema_funnel.py` | Target-free D0/D1 funnel for three fixed non-EMA MGC families. D2 stays sealed. |
| `tools/run_mgc_tick_exact_finalists.py` | (sin docstring) |
| `tools/run_mgc_tick_exact_grid.py` | Tick-exact validation of the immutable 42-cell MGC EMA core registry. |
| `tools/run_mini_builder_stop_v4.py` | MINI_BUILDER_STOP_V4: fábrica de órdenes STOP intrabarra SQX/AlgoCloud bajo el validador de procesos (sólo DESC A5). |
| `tools/run_motor_prop_retiros.py` | Runner EF2/EF3 de MOTOR_PROP_RETIROS (motor unificado intradia sin_overnight + retiros Lucid). |
| `tools/run_motor_regimen_2etapas.py` | Ejecuta la validación integral y generación HOY del Motor de Régimen en 2 Etapas. |
| `tools/run_motor_swing_prop.py` | Ejecuta MOTOR_SWING_MULTIACTIVO_PROP (2 pruebas BH en DESC+REP, HOLDOUT A5 y TERMINAL sellados). |
| `tools/run_motor_timing_desmediado_v5.py` | Runner EF2/EF3 de MOTOR_TIMING_DESMEDIADO_V5 (senales desmediadas alta frecuencia, HOLDOUT A5 sellado). |
| `tools/run_nt8_bridge.py` | CLI del bridge NT8 -> EdgeLab: kernels + paridad + visor multi-run. |
| `tools/run_overnight_master.py` | Master Overnight Orchestrator for EdgeLab (2026-08-26). |
| `tools/run_simulador_unificado_prop.py` | Runner del Simulador Unificado de EdgeLab en el Pasado + Prop Firms (HOLDOUT A5 sellado). |
| `tools/run_suite_estabilidad_20261125.py` | Runner unificado de la Suite de Rentabilidad y Estabilidad (2026-11-25): EXP-1 a EXP-6C. |
| `tools/run_synthetic_smoke_census.py` | Reproducible runner for synthetic geometric bands software smoke census. |
| `tools/run_visual_configurations.py` | Causal configuration runner and density field evaluation script for HP007-CAMP-002. |
| `tools/ruptura3h_regimen_motor.py` | RUPTURA3H-REGIMEN (2026-12-12): la ruptura de 3 h de USDJPY leída como ventaja de régimen. |
| `tools/ruptura_previa_indagar.py` | Indagación profunda del mecanismo de RUPTURA_PREVIA (PR #240) y mejoras estructurales. |
| `tools/rupturas_historia_motor.py` | RUPTURAS-HISTORIA (pre-registro docs/research/rupturas_historia_20261212/PREREGISTRO.md): motor autocontenido que corre dentro de un |
| `tools/salidas_r.py` | Políticas de salida y filtros comunes en R (docs/research/programa_r_20261103/PREREGISTRO_SALIDAS_Y_FILTROS.md), evaluados OFFLINE |
| `tools/sandbox/kaggle_streaming_parity.py` | Paridad streaming vs batch del acumulador de integridad. |
| `tools/sandbox/l3_power.py` | Potencia de la carrera simetrica L3, con la aritmetica exacta del spec. |
| `tools/sandbox/l3_touch_rule_bias.py` | L3 audit: cuando la regla de toque rompe el nulo de la carrera simetrica. |
| `tools/sandbox_pqread.py` | Lector minimo de parquet para ambientes sin pyarrow/duckdb (sandbox de auditoria). |
| `tools/seguimiento_forward.py` | Seguimiento forward bajo demanda (cuando Nico sube datos sellados nuevos): cartera v2/v3, cartera B (T+Z+R), Franklin, PREAPERTURA-ES, SOM. (TURTLES-ORO salió el 2026-11-17: 0,4 operaciones por mes, no pasa K27; su segui |
| `tools/select_canonical_visual_sessions.py` | Target-free reproducible session selection script for HP007-CAMP-002. |
| `tools/selectividad.py` | SELECTIVIDAD (pre-registro docs/research/selectividad_20261119/PREREGISTRO.md): pureza del día de tendencia → continuación al día siguiente, |
| `tools/senal_nocturna_cruzada_20261217.py` | SENAL_NOCTURNA_CRUZADA_20261217: un movimiento grande de otro mercado antes de la entrada (yen, Nikkei frente a ES, bonos antes de la |
| `tools/senales_nt8.py` | Señales de una regla congelada para NT8 Market Replay (`nt8/strategies/EdgeLabSignalReplay.cs`) y comparación de llenados. |
| `tools/sim_concentracion_20261211.py` | ¿Conviene sumar la regla de concentración de Nullius («sin el 5 % mejor no gana → frágil») a la lectura de EdgeLab? |
| `tools/simulador_challenges_propfirm.py` | Simulador y Optimizador Monte Carlo de Challenges de Cuentas Fondeadas (`tools/simulador_challenges_propfirm.py`, 2026-10-29). |
| `tools/sincronizar_contexto_ia.py` | §2.1 — Sincroniza AGENTS.md, CLAUDE.md, GEMINI.md y espeja .agents/skills <-> .claude/skills. El texto está en `config/instrucciones_agentes.md`. |
| `tools/sizing_cartera_pilares_20261213.py` | Dimensionamiento Monte Carlo (block bootstrap), supervivencia prop-firm y plan e-proceso |
| `tools/som_seguimiento.py` | SessionOpenMomentum (celda sin_finde) en datos no vistos: holdout (ACTA_HOLDOUT_SOM.md) y forward bajo demanda. |
| `tools/som_transfer.py` | SOM en la apertura propia de otros mercados (docs/research/som_transfer_20261117/PREREGISTRO.md): RTY 09:30, GC 08:20, 6E 03:00 NY. |
| `tools/spread_cfd_indices_20261216.py` | Spread de CFD de índices de EE. UU. (Dukascopy, ask-bid) por hora de Nueva York, en una muestra de días DESC/REP de A5. |
| `tools/sqx_barras.py` | Exporta barras de StrategyQuant X (Dukascopy) a CSV para medir ideas de pocos parámetros en EdgeLab/Kaggle sin pasar por el Builder |
| `tools/sqx_builder_piloto.py` | BUILDER-PILOTO (pre-registro: docs/research/builder_piloto_20261201/PREREGISTRO.md): el Builder de SQX sobre EURUSD H1 contra su nulo. |
| `tools/sqx_builder_v2.py` | BUILDER-V2: unificación de piloto secuencial SQX + embudo <= 2011 + extracción XML. |
| `tools/sqx_catalogo_medir.py` | Mide las candidatas del catálogo de SQX (docs/research/sqx_catalogo_20261117/PREREGISTRO_MEDICION.md) con `edgelab.research.sqx_catalogo`. |
| `tools/sqx_cola.py` | Cola de corridas de SQX, un proyecto por vez (8 GB de RAM). Pre-registro: docs/research/sqx_lote2_20261116/PREREGISTRO.md. |
| `tools/sqx_correr_familia.py` | Corre una familia de la fábrica en StrategyQuant X por MCP (http://localhost:8080/mcp) y exporta las operaciones de TODAS las celdas. |
| `tools/sqx_corrida.py` | Corridas de StrategyQuant X gobernadas por EdgeLab (2026-11-14). Docs: docs/infra/SQX_MT5_EDGELAB_INFRA.md. |
| `tools/sqx_extraer_mecanismos.py` | Extractor objetivo de mecanismos recurrentes desde XML/.sqx de SQX Builder (2026-12-01). |
| `tools/sqx_futuros_nt8.py` | Importa a SQX el M1 REAL de futuros de NT8 (no ajustado, UTC) como símbolo `FUT_<INST>_EST7`, en el reloj de la fábrica (NY + 7 h). |
| `tools/sqx_lote.py` | Corrida EN LOTE de la fábrica SQX: carga todos los .sqx de un instrumento en el databank del proyecto y corre el Retester UNA vez |
| `tools/sqx_nulo.py` | Nulo de la búsqueda para corridas de SQX (2026-11-14): una serie SINTÉTICA con la misma volatilidad, estacionalidad intrasemanal |
| `tools/sqx_paridad_futuros.py` | (sin docstring) |
| `tools/sqx_placebo_local.py` | Placebo de la fábrica SQX armado desde el CSV M1 exportado por SQX (sin leer barras de a 1.000 por MCP) e importado como símbolo nuevo. |
| `tools/sqx_placebo_semillas.py` | Placebo multisemilla de la fábrica SQX (ADENDA_V3, V4): por cada semilla e instrumento sintetiza el placebo (modo `barras`), lo importa y |
| `tools/sqx_plantillas.py` | Plantillas de estrategias fijas para StrategyQuant X (fábrica SQX, pedido de Nico 2026-11-30). |
| `tools/sqx_plantillas_orb_v2.py` | Fábrica SQX, tanda ORB-V2 (2026-12-01): 48 estrategias de 5 familias estructurales (K01–K05). |
| `tools/sqx_plantillas_t4.py` | Fábrica SQX, tanda 4 (ADENDA_V4, 2026-12-01): 48 estrategias de 8 familias (H01–H05, F14, G15, F15). Reusa los bloques de |
| `tools/sqx_plantillas_t5.py` | Fábrica SQX, tanda 5 (ADENDA_V5, 2026-12-01): propuesta de Antigravity (PROPUESTA_TANDA_5_ANTIGRAVITY.md) en lo ejecutable con los datos |
| `tools/sqx_reiniciar.py` | Guarda de memoria de StrategyQuant X para corridas largas de la fábrica (2026-11-30). |
| `tools/sqx_reloj_est7.py` | Clona un símbolo de SQX con hora UTC a la hora de los demás (EST+07: Nueva York + 7 h, sigue el horario de verano de NY). |
| `tools/sqx_resumen_familias.py` | Resumen por celda de las familias de la fábrica SQX: real contra placebo, SÓLO meses DESC de A5 (nunca REP, HOLDOUT ni EMBARGO). |
| `tools/sqx_robustez.py` | Plantilla de robustez estándar de SQX (docs/research/SQX_ROBUSTEZ_ESTANDAR.md). |
| `tools/sqx_tanda.py` | Corre en lote las estrategias REALES de varias familias de la fábrica SQX, un lote por instrumento (proyecto FABRICA_SQX_<INST>). |
| `tools/sqx_tanda_orb_v2.py` | Tanda ORB-V2 de la fábrica SQX (2026-12-01): genera y corre en lote las 48 estrategias de PLAN_ORB_V2.csv (y sus NULO_). |
| `tools/sqx_tanda_t4.py` | Tanda 4 de la fábrica SQX (ADENDA_V4): corre en lote, por símbolo, las 48 estrategias de PLAN_T4.csv (o sus placebos NULO_). |
| `tools/sqx_tanda_t5.py` | Tanda 5 (ADENDA_V5): el lanzador de la tanda 4 con PLAN_T5.csv y carpetas T5_*. |
| `tools/sqx_verificar_f01.py` | Verificación independiente de F01 en SQX (fábrica SQX, piloto 2026-11-30): reproduce la regla en Python sobre el MISMO M1 de |
| `tools/sqx_verificar_horas.py` | Verifica las horas de entrada y salida de las operaciones exportadas por SQX contra lo que declara la regla (hora de Nueva York). |
| `tools/sqx_vivo.py` | Resultados EN VIVO de la fábrica SQX: se llama al terminar cada lote. Reingiere todas las operaciones y reescribe |
| `tools/ssrn_brain_cli.py` | (sin docstring) |
| `tools/ssrn_corpus_bootstrap.py` | Materialize the in-repo CerebroSSRN corpus (Edge Brain bibliographic hippocampus). |
| `tools/store_audit.py` | store_audit.py — gate P3 sobre el store del bridge (F6.3). |
| `tools/strategy_viability.py` | Viabilidad de reglas operables según el MANDATO (P&L neto, estabilidad, challenge, control sin ventaja). Lee el STUDY_RESULTS.json de un estudio `strategy_pnl`. |
| `tools/streaming_escalonadas.py` | Causal completed-bar emission of the existing price-confirmed geometry. |
| `tools/study_slot_effect.py` | Estudio paramétrico de efectos por franja horaria (CT) con nulo de signos y Holm. La configuración llega por STUDY_CFG (JSON) y debe figurar TEXTUALMENTE en el pre-registro |
| `tools/subir_desarrollo_kaggle.py` | SUBIDA ÚNICA del caché de desarrollo a un dataset privado de Kaggle, para correr el forward y el motor sin la PC (2026-12-11). |
| `tools/summarize_mgc_tick_stability.py` | (sin docstring) |
| `tools/supercartera_v2_20261127.py` | SUPERCARTERA v2: Integracion Multi-Frente Ortogonal + Kernel Kaggle CSCV/DSR/Bayes/Boot20k. |
| `tools/supercartera_v3_20261127.py` | SUPERCARTERA v3: Pozo Limpio 63m Cero-Iteracion + CRIPTO-OFI + HRP Corregido + Kaggle CSCV. |
| `tools/sweep_bigtrap2_tickframes.py` | Barrido de Tickframes para BigTrap2 (10t, 25t, 50t, 100t, 200t) sobre Oro (GC). |
| `tools/sync_ctrader_mt5_bots.py` | Syncs, installs, and compiles the EdgeLabFundedSync NT8, cTrader (C#), and MT5 (MQL5) bot suites. |
| `tools/sync_jforex_bin_sellado.py` | Merge JForex4 E:\dukascopy_HOLDOUT_SELLADO\<INST>\ticks\2026-11-16..*.bin into C:\EdgeLab\sellado. |
| `tools/t_mecanismo_etf_apalancados_20261127.py` | T-MECANISMO-ETF-APALANCADOS (`PLAN_ESPIRAL_20261127 #2`): prueba si la ventaja de T (apertura NT8) sigue el flujo de |
| `tools/t_regimen.py` | T-REGIMEN: meseta de parámetros y PBO del T de FundedSync en NQ (pre-registro docs/research/t_regimen_20261118/PREREGISTRO.md). |
| `tools/tabla_decision_pnk.py` | TABLA DE DECISIÓN P/N/K — para elegir la geometría ANTES de mirar zonas. |
| `tools/tablas.py` | Tablas de eventos de punta a punta con UNA herramienta (edgelab/research/tablas.py; AUTOMATIZACION_PROCESOS_20261111). |
| `tools/tamano_k52.py` | TAMANO-K52: tamaño ∝ 1/ATR20 (W1) o intermedio (W2) contra riesgo constante (S0) en RQ5, RQ6, SOM y Franklin |
| `tools/tasa_base_fuentes.py` | Tasa base de acierto por fuente de ideas (punto 1 del plan de Nico, 2026-12-11). Sin P&L nuevo: clasifica cada factor de |
| `tools/tasa_base_v2.py` | Tasa base v2: acierto por origen estructurado y por tipo de hipótesis (FACTORES.jsonl). |
| `tools/tbz_e2.py` | TBZ-E2: la expansión como área de patinaje. Diseño y enmiendas: docs/research/TBZ_E2_PARAMETRIZACION_HOLISTICA_20260924.md |
| `tools/tbz_stage1.py` | Familia TBZ, etapa E1 target-free (protocolo: docs/research/FAMILIA_TBZ_FRANJAS_BAJA_PERMANENCIA_20260924.md). |
| `tools/tbzx_espejo.py` | TBZX: impulsos de poco volumen por tick; qué hace el precio AFUERA de la franja y cómo REINGRESA. |
| `tools/tbzx_iter2.py` | TBZX iteración 2 (manifiesto §8): lo que puede engañar y lo que da robustez. |
| `tools/tbzx_r3_brain.py` | TBZX-R3 en el cerebro: partición, lecciones de método y una observación por corrida (con auditoría de controles). |
| `tools/tbzx_r3_macro.py` | TBZX-R3 iteración 4: escenarios macro contra la fricción (manifiesto §10, fijado antes de medir). |
| `tools/tbzx_reingreso_kaggle.py` | TBZX-R3: se crea la zona -> se aleja D -> vuelve -> se introduce p -> retrocede r -> entrada; TP y SL en {3, 6, 10, 20}. |
| `tools/tendencia_no_equity.py` | TENDENCIA-NO-EQUITY (2026-11-27): momentum de serie de tiempo mensual (Moskowitz, Ooi y Pedersen 2012) en 14 ETFs de tasas, metales, |
| `tools/tesoros_fin_de_mes_20261130.py` | TESOROS_FIN_DE_MES: la regla FXF3 (tools/fx_macro_fix_20261127.py) congelada, en la pre-muestra no usada 2002-07-30 → 2004-12-31. |
| `tools/test_corredores_vacio.py` | tools/test_corredores_vacio.py |
| `tools/test_cortes_sesion_gc0226.py` | Prueba: el kernel Python, corta las sesiones igual que el .cs? |
| `tools/test_js_match.py` | (sin docstring) |
| `tools/tickbar_diag.py` | TICKBAR-001 B2b — comparador que CLASIFICA la causa del mismatch en tick bars. |
| `tools/tickbar_diag_v2.py` | TICKBAR-001 classifier v2: separates bar cuts from event attribution. |
| `tools/toxic_es_estabilidad.py` | TOXIC-ES-1 (docs/research/PREREG_TOXIC_ES_ESTABILIDAD_20260929.md) y CLIMA-NQ-EST-1 |
| `tools/trace_avzvol_postexpiry_identities.py` | Trace bounded post-expiry source identities; never decode prices or outcomes. |
| `tools/transfer_rty_emd.py` | TRANSFER-RTY-EMD (pre-registro docs/research/transfer_rty_emd_20261119/PREREGISTRO.md): Z (FundedSync, stop 0,25 × ATR20) y VZ (compresión de |
| `tools/transferencia_generador_20261211.py` | Generador por transferencia, primera lectura (handoff 2026-12-11 §3). Pre-registro: docs/research/transferencia_generador_20261211/PREREGISTRO.md. |
| `tools/transferencia_multiactivo.py` | TRANSFERENCIA-MULTIACTIVO (pre-registro docs/research/transferencia_multiactivo_20261108/PREREGISTRO.md): reglas congeladas |
| `tools/trayectorias_v5.py` | Trayectorias en R por operación (etapa TRAYECTORIAS) de las 8 reglas de la canasta v5, en DESC y réplica (nunca el holdout). |
| `tools/trend_micro.py` | TREND-MICRO: rupturas con filtro de microestructura. Manifiesto con iteración 1: |
| `tools/triage_banco.py` | ¿La potencia previa calculada con lápiz (n, desvío, efecto, multiplicidad) predice si la cadena detecta una señal plantada? |
| `tools/triage_encogimiento.py` | Recalibra el triage con los resultados reales de la ronda 2 (pre-registro docs/research/triage_encogimiento_20261212/PREREGISTRO.md). |
| `tools/triage_ideas.py` | Mide las señales de triage de ideas contra el historial de FACTORES (pre-registro docs/research/triage_ideas_20261212/PREREGISTRO.md). |
| `tools/triaje_dos_preguntas.py` | Triaje con la lectura en dos preguntas (enmienda propuesta LECTURA-A1) sobre resultados que ya existen. |
| `tools/trz_extranjeros.py` | TRZ-EXTRANJEROS (pre-registro docs/research/trz_extranjeros_20261127/PREREGISTRO.md): T, R y Z de la cartera NT8, sin cambios, en |
| `tools/trzv2_prop_sim_20261225.py` | P0-B: Simulación de rotación Lucid Flex 50K para TRZ/TRZV V2 vs Original (y T_V2 solo). |
| `tools/turtles_oro_seguimiento.py` | TURTLES-ORO (base congelada) en datos no vistos: holdout (ACTA_HOLDOUT.md, una apertura) y forward bajo demanda. |
| `tools/u1/u1_regimen_mensual_causal.py` | Experimento 1 (regimen_causal/PREREGISTRO_REGIMEN_MENSUAL_CAUSAL.md): U1-CRUZADO causal, media neta mensual (E1A/T3/S3, tope mult:3) |
| `tools/u1/u1_regimen_rango.py` | U1-CRUZADO: régimen de rango como explicación del nulo 2023-25 (PREREGISTRO_REGIMEN_RANGO_U1.md). Sólo datos ya en el repo. |
| `tools/u1_densidad_analisis.py` | Análisis B de PREREGISTRO_OOS_FIX27_Y_DENSIDAD_U1.md: ¿las señales U1 por sesión siguen al mercado (rango) o al feed (ticks)? |
| `tools/u1_oos_fix27_eval.py` | Evaluación A de PREREGISTRO_OOS_FIX27_Y_DENSIDAD_U1.md: OOS de U1-CRUZADO en USATECH 2023-01 → 2025-07 con el fix 27. |
| `tools/u1b_seguimiento.py` | Seguimiento secuencial de U1-B (acta: docs/research/areas_expansion_20261022/u1/ACTA_SEGUIMIENTO_U1B.md). |
| `tools/ulp_exposure.py` | AUDIT-002 — exposición MEDIDA a la familia de bugs de 1 ULP. |
| `tools/ulp_exposure_expr.py` | Exposicion MEDIDA de las expresiones de precio de los .cs que `ulp_exposure.py` no cubre (triaje 2026-10-14, ulp_sweep). |
| `tools/ulp_sweep.py` | Barrido ESTÁTICO de la regla de diseño: ningún umbral de precio en `double`. |
| `tools/umbral_muestra.py` | Umbral de BH ajustado junto con la muestra (UMBRAL_MUESTRA, 2026-12-12): para F12, P12 y F24, el q de BH más alto que deja |
| `tools/unir_registros.py` | Unir ramas sin pelear por los registros que sólo se agregan (2026-12-11). |
| `tools/universe_design.py` | Cruza el mapa de volatilidad (UNIVERSE_SIGMA.json) con los umbrales de las cuentas (THRESHOLDS.json): para cada celda instrumento × franja × horizonte elige el tamaño |
| `tools/universe_sigma.py` | Mapa descriptivo de volatilidad por instrumento × franja horaria (CT) × horizonte, para diseñar el universo de corridas (no prueba ninguna hipótesis; no mira retornos futuros condicionados a nada). |
| `tools/uso_agente.py` | Uso del agente del Debian por día (arranque 2026-11-11, §4 y §5): LLM por rol y modelo, Kaggle por cuenta, tiempo muerto y producción. |
| `tools/validar_proceso_pasado.py` | CLI del Validador Histórico de Procesos (`edgelab/metasimu/validador_proceso.py`). |
| `tools/validate_hft_v2_certification.py` | Fail-closed preflight for an HFTZones V2 shared-input SQLite export. |
| `tools/validate_hft_v2_export_readiness.py` | Static guardrails for the audited HFT V2 exporter source. |
| `tools/validate_l2_session_boundaries.py` | Valida la continuidad entre sesiones L2 consecutivas de un mismo instrumento+contrato. |
| `tools/validate_mgc_ema.py` | (sin docstring) |
| `tools/validate_nq0626_parity_run.py` | validate_nq0626_parity_run.py — validación post-corrida de paridad aVolClusterPOI NQ 06-26 |
| `tools/valor_relativo_intradia_20261217.py` | VALOR_RELATIVO_INTRADIA_20261217: contra el desvío de la mañana entre oro y plata y entre euro y libra, sale 15:55 NY. |
| `tools/variante_tau_actas.py` | Variante τ de las reglas con acta (2026-10-31): mismas entradas congeladas, salida por tiempo de parada, sobre el DESC de cada regla. |
| `tools/vendor/__init__.py` | (sin docstring) |
| `tools/vendor/notion_phenomena.py` | Bounded target-free clock-window measurements, not a phenomenon classifier. |
| `tools/verificar_artefactos.py` | Revisión read-only de procedencia: cada artefacto citado en |
| `tools/verificar_calendario_precio.py` | ¿Coincide el calendario de noticias con el movimiento del precio? Verificación target-free sobre ES M1 de NT8. |
| `tools/verificar_citas_entrega.py` | Puerta fail-closed: toda ruta citada por un documento de entrega tiene que |
| `tools/verify_density_parity_real_bundle.py` | Paridad Python <-> JS del campo de densidad sobre bundles REALES del visor. |
| `tools/verify_discovery_cpu_gpu.py` | Paridad sintética del motor de descubrimiento: CPU sin bloqueo == CPU por bloques == GPU. No lee datos de mercado. |
| `tools/verify_funnel_cpu_gpu.py` | Synthetic CPU/CUDA parity. No market data, split or D2 files required. |
| `tools/verify_indices.py` | Verificador fail-closed de los indices sellados del bundle Kaggle. |
| `tools/verify_kaggle_download.py` | Verifica una release PUBLICADA en Kaggle: descarga cada archivo desde Kaggle (no desde la copia local) y compara tamaño y SHA-256 con el |
| `tools/verify_layer_parity.py` | Harness canónico de verificación de paridad por capa (Puerta 0) para BigTrap2Absorption. |
| `tools/verify_lux_imb_vs_6e_oracle.py` | Validacion PARCIAL de LUX-IMB (OG + VI) en Python contra las zonas que NT8 exporto para 6E Continuo. |
| `tools/verify_mgc_stateful_kernel.py` | (sin docstring) |
| `tools/verify_mt5_numerical_parity.py` | Runs real MQL5 bytecode in MetaTrader 5 Strategy Tester to verify 100% trade-by-trade parity vs C#. |
| `tools/verify_parity_by_session.py` | Paridad `.cs` <-> kernel Python con clave **relativa a la sesion**. |
| `tools/verify_parity_gc0226.py` | Harness forense de paridad BigTrap2Absorption <-> export NT8 sobre calendario irregular. |
| `tools/verify_release.py` | Verifica una release ya escrita, de forma independiente del escritor. |
| `tools/verify_tree.py` | tools/verify_tree.py@v1 |
| `tools/vias_rentabilidad.py` | Vías de rentabilidad con confianza: unifica la evidencia de todas las candidatas en una sola escala y arma carteras por lugar de |
| `tools/vida_ventaja_medir.py` | Paso 1 de docs/research/urgencia_vs_evidencia_20261117/PROPUESTA.md: vida de una ventaja (edgelab/research/vida_ventaja.py) sobre la |
| `tools/vio1_zones.py` | VIO-1 — zonas VIOLETA (lógica de aVolClusterPOI v0.5) aplicadas a las zonas de aVolZonePOI2 (paridad NT8 verificada, config 25T) en MGC 25 ticks. |
| `tools/vrev.py` | VREV: reversión al VWAP desde un alejamiento X·ATR, con confirmaciones. E1 con economía incluida. |
| `tools/vrev2.py` | VREV-A (reversión al VWAP tras agotamiento) y VCONT (continuación tras el primer alejamiento). E1. |
| `tools/vrnd_replicate.py` | Réplica pre-registrada de V-RND (absorción en número redondo → ruptura) en otros instrumentos. |
| `tools/vtd_bracket_stage1.py` | VTD-BRACKET etapa 1 (manifiesto docs/research/VTD_BRACKET_MANIFIESTO_20261006.md): simulacion tick a tick del bracket bilateral. |
| `tools/vtd_bracket_stage2.py` | VTD-BRACKET análisis (manifiesto docs/research/VTD_BRACKET_MANIFIESTO_20261006.md). |
| `tools/vtd_dir_stage1.py` | VTD-DIR etapa 1 (propuesta docs/research/VTD_DIR_PROPUESTA_20261006.md + enmienda 1): features de direccion en barras 150t. |
| `tools/vtd_dir_stage2.py` | VTD-DIR etapa 1, análisis (propuesta docs/research/VTD_DIR_PROPUESTA_20261006.md + enmienda 1). |
| `tools/vtd_stage1.py` | VTD-VOL-1 etapa 1 (manifiesto docs/research/VTD_VOL1_MANIFIESTO_20261006.md): VolTicksDef 150t/50t + AVCL base 50t. |
| `tools/vtd_vela_test.py` | VTD-VELA — prueba única pre-registrada (docs/research/VTD_VELA_PREREGISTRO_20261006.md, commit 074b8461). |
| `tools/vtd_vol1.py` | AVCL-VOL-2 A+B — etapa 2 (manifiesto docs/research/AVCL_VOL2_AB_MANIFIESTO_20261006.md). |
| `tools/z_pico.py` | Z-PICO: ¿el pico de fábrica de Z (ZetaTrend, FundedSync) es sobreajuste? ¿Russell tiene el mismo pico? |
