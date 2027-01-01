# Recursos Unificados de EdgeLab — Inventario Vivo

Estado: VIGENTE (GENERADO por `python tools/mapa_recursos.py --write`; no editar a mano).

Este directorio concentra en una sola lectura los datasets autorizados (y fronteras selladas), módulos `edgelab.sdk`, subcomandos `python -m edgelab`, condiciones causales y herramientas operativas.

## 1. CLI Unificado (`python -m edgelab`)
| Comando | Función |
|---|---|
| `python -m edgelab inicio [--dias DIAS]` | Primer comando de la sesión: qué requiere atención, campañas sin cerrar y pistas vivas. |
| `python -m edgelab contexto` | Lo que no se puede perder: en qué se está, lo último medido, decisiones de Nico y lecturas gastadas. |
| `python -m edgelab datos [--revisar] [--mercado MERCADO] [palabras ...]` | ¿Tenemos este dato? Busca en los datasets (PC y Kaggle) y en los pedidos de todas las ramas. |
| `python -m edgelab anotar [--en-curso EN_CURSO] [--sigue SIGUE] [--mejora MEJORA] [--decision DECISION] [--gastada GASTADA]` | Deja en el repo en qué se está, una decisión de Nico o una lectura gastada. |
| `python -m edgelab buscar [--familia FAMILIA] [--largo] idea` | Una página para plantear bien una idea: lo más parecido ya medido, fichas, piezas, código y ramas abiertas. |
| `python -m edgelab puerta [--modulo MODULO] camp_id` | Puerta previa a una corrida: estado, memoria, pre-registro y conteo. |
| `python -m edgelab cerrar [--commit] camp_id` | Cierra una campaña desde LECTURA.json: RESULTADO.md, factor, MEDIDO/NO MEDIDO, índices, tests y commit. |
| `python -m edgelab cuenta --col COL [--minimo MINIMO] [--plan PLAN] [--dias-anio DIAS_ANIO] [--costo-plano COSTO_PLANO] [--bruto BRUTO] [--estres-vivo] [--estres-propio] [--capital CAPITAL] [--json] serie` | Evalúa una serie diaria (DESC/REP) en cuentas prop por saldo: config/propfirms/cuentas_saldo_fijo.json. |
| `python -m edgelab encaje --cuenta CUENTA [--ops-desc OPS_DESC] [--filtro FILTRO] [--conteo-desc CONTEO_DESC] [--periodo-a5 DESDE HASTA] [--ops-mes OPS_MES] [--ops-rep OPS_REP] [--potencia-rep POTENCIA_REP] [--bruto-sd BRUTO_SD]` | Antes de diseñar: ¿la idea sirve para las cuentas de Nico? (config/necesidades.json) |
| `python -m edgelab contexto-ideas [--write]` | Necesidades, lo ya muerto, lo vivo y el costo de hoy: para proponer o pegar en un deep research. |
| `python -m edgelab m1-a-parquet [--origen ORIGEN] simbolos [simbolos ...]` | Descarga por contrato de NT8 (m1_history) -> data/m1nt8/<SYM>_M1_nonadj_utc.parquet (líder, sin sellado). |
| `python -m edgelab triage [--write] propuesta` | Propuesta de ideas externa (JSON): encaje + choques con NO_REPETIR por idea, antes de gastar pruebas. |
| `python -m edgelab confirmar-sintetico --prior PRIOR --fric FRIC [--potencia POTENCIA] [--sim [SIM ...]] [--real REAL] [--alfa ALFA] [--t-mitad T_MITAD] [--reps REPS] [--compatible] {requisito,veredicto}` | Confirmar con n real acotado usando potencia y falsos del motor en sintético. |
| `python -m edgelab movimiento --ventana VENTANA mercados [mercados ...]` | Cuánto se mueve un mercado o un par contra lo que cuesta; antes de pre-registrar una idea intradía. |
| `python -m edgelab forja [orden ...]` | Fábrica automática de estrategias intradía contra su doble falso: vuelta, correr, estado o local (docs/FORJA.md). |
| `python -m edgelab matriz [--mercado MERCADO] [--mecanismo MECANISMO] [--hora HORA] [--tope TOPE] [--examen] [--ideas IDEAS] [--sugerir SUGERIR]` | Matriz de conocimiento: bruto esperado contra costo por mercado, mecanismo y hora. Antes de proponer una idea de precio. |
| `python -m edgelab confirmar camp_id` | Única lectura de REP de una campaña de fichas pre-registrada y contada: reserva LORD++, mide y decide. |
| `python -m edgelab sinapsis [--forzar]` | Red que aprende sola de todas las operaciones intradía guardadas: se reexamina, muestra qué estados mueven a más estrategias y se apaga si reprueba. |
| `python -m edgelab explorar [--sin-competir] [--todo] lote` | Mide en DESC un lote de fichas (señal × ventana × salida) sin escribir código: docs/research/<lote>/FICHAS.json. Con tres ideas intradía o más, antes compiten. |
| `python -m edgelab piezas [texto ...]` | Señales, disparadores y sus parámetros de fábrica: lo que ya existe para armar una corrida. |
| `python -m edgelab armar --senal NOMBRE[:param=valor,…] [NOMBRE[:param=valor,…] ...] --ventana HH:MM-HH:MM [HH:MM-HH:MM ...] [--mercados MERCADOS [MERCADOS ...]] [--entrada mercado/DISPARADOR[:param=valor,…]/limite:0.25 [mercado/DISPARADOR[:param=valor,…]/limite:0.25 ...]] [--disparos DISPAROS] [--stop STOP [STOP ...]] [--objetivo OBJETIVO [OBJETIVO ...]] [--unidad UNIDAD] [--salida-dias tope=5,ibs=0.5,rango=dia] [--contrato {micro,mini}] [--costo {fijo,hora}] [--invertir] [--filtro [!]NOMBRE[:param=valor,…] [[!]NOMBRE[:param=valor,…] ...]] [--pregunta PREGUNTA] [--motivo MOTIVO] [--sin-competir] [--correr] lote` | Arma una corrida eligiendo piezas, sin escribir código: deja docs/research/<lote>/FICHAS.json y con --correr la mide en DESC. |
| `python -m edgelab competir [--quedan QUEDAN] lote` | ANTES de medir: separa las ideas que no se pueden medir o usar y agrega a las demás su versión más barata, sin mirar ganancias. Después se corre `explorar`. |
| `python -m edgelab revisar [--mercados MERCADOS [MERCADOS ...]] [--senal SENAL [SENAL ...]]` | Prueba todas las piezas y los datos: que nada mire el futuro, que dos corridas den lo mismo y que las velas estén sanas. |
| `python -m edgelab estrategias [--write] [--lista] [ids ...]` | Audita las estrategias con alguna ventaja (config/estrategias.json); con --write deja la hoja y las operaciones de referencia para NT8. |
| `python -m edgelab paridad [--ticks TICKS] [--minutos MINUTOS] id archivo` | Compara las operaciones que hizo NT8 con las de referencia de una estrategia. |
| `python -m edgelab filtros [--filas FILAS] ids [ids ...]` | Prueba los indicadores (zonas, perfil, volumen, delta) como filtro de una estrategia ya auditada, contra el azar y contra zonas falsas. Sólo DESC. |
| `python -m edgelab filtro-indice --destino DESTINO` | Pasa el filtro INDICE_DEBIL (no operar con el índice fuerte) por todas las estrategias de índices del repo: a cuáles les sirve, cuáles rescata y qué cambia en las ganadoras. Sólo DESC, 4 minutos. |
| `python -m edgelab aporte que [que ...]` | ¿Una idea suma una apuesta o es más de lo mismo? Junta todas las variantes de un lote (o una estrategia) y las compara con las familias que ya hay (config/familias_razon.json). Sólo DESC. |
| `python -m edgelab nota ids [ids ...]` | Una nota entera de la memoria (FACTORES.jsonl) por su id o un pedazo, sin abrir el archivo de 830 KB. |
| `python -m edgelab pistas [-k K] [palabras ...]` | Las pistas que siguen abiertas, un renglón cada una, y las que otra nota ya cerró sin marcarlo. |
| `python -m edgelab codigo [--lineas LINEAS] nombres [nombres ...]` | El código de una función (`senales.miedo_unico`) o las firmas de un módulo (`sdk.tanda`), sin leer el archivo entero. |
| `python -m edgelab leer [--col COL] [--ficha FICHA] [--rehacer-leidas] [que]` | Lee el resultado de una corrida, siempre igual: cuánto gana, de dónde sale, cuánto puede ser azar, qué esperar afuera. Sólo DESC. |
| `python -m edgelab vecinas [--ficha FICHA] que` | ¿Cuánto prueban las variantes vecinas de una regla? Las arma solas (un número por vez), dice a cuántas pruebas distintas equivalen y qué tan seguido el azar da lo mismo. Sólo DESC. |
| `python -m edgelab exige --dias-mes DIAS_MES [--mercado MERCADO [MERCADO ...]] [--ventana VENTANA] [--desvio DESVIO] [--familia FAMILIA]` | ANTES de correr: cuánto tendría que ganar la idea para servir en una cuenta prop, sola o al lado de ORB_NQ, con el costo de hoy. Si dice EN VANO, no se corre. |
| `python -m edgelab donde [--mercado MERCADO [MERCADO ...]] [--dias-mes DIAS_MES [DIAS_MES ...]] [--familia FAMILIA] [--csv CSV]` | ANTES de pensar una idea: en qué mercado, horario y frecuencia una regla puede servir al lado de ORB_NQ, y cuánto tendría que acertar. No mira ganancias. |
| `python -m edgelab trasladar [--mercados MERCADOS [MERCADOS ...]] [--origen ORIGEN] [--ids IDS [IDS ...]] lote` | Lleva las fichas de un lote a otros mercados adaptando reloj, umbrales, tamaño, lado, contrato y costo, y avisa si alguna quedó mal trasladada. Sólo DESC. |
| `python -m edgelab en-cuenta [--referencia] [--ops CARPETA] destino` | Repasa todas las fichas intradía ya medidas con el costo de hoy y la cuenta prop: qué sirve sola, qué acompaña a ORB_NQ. Sólo DESC. |
| `python -m edgelab potencia --t T --meses MESES --desde DESDE [--hasta HASTA] [--alfa ALFA]` | Antes de abrir REP u HOLDOUT: t esperado y probabilidad de pasar con los meses que quedan. |
| `python -m edgelab doctor-datos [--json]` | Audita datasets locales sin tocar sellados. |
| `python -m edgelab nueva-campana --familia FAMILIA --idea IDEA [--n-pruebas N_PRUEBAS] camp_id` | Genera PREREGISTRO.md validado con antecedentes. |
| `python -m edgelab bloquear --familia FAMILIA [--n-pruebas N_PRUEBAS] [--shard] camp_id` | Valida, commitea y registra pruebas (global o shard). |
| `python -m edgelab auditar ruta` | Diagnóstico forense de episodios y Sharpe sobre CSV/JSON. |
| `python -m edgelab colab-run [--session SESSION] [--out OUT] [--remote-out REMOTE_OUT] [--timeout TIMEOUT] [--high-mem] job` | Ejecuta un script Python en Colab con cloud_kit y cierre seguro. |
| `python -m edgelab sync-kaggle-catalog [--write] [--simbolo SIMBOLO]` | Sincroniza config/kaggle_catalog.json con datasets privados vivos de Kaggle. |
| `python -m edgelab cerrar-desc [--top TOP] [--write-md] [--json] carpeta` | Audita un RESULTADOS.json DESC: fugas A5, BH-FDR y meseta vecina. |
| `python -m edgelab radar [--cuenta CUENTA] [--top TOP] [--json]` | Resume pistas vivas, familias saturadas y símbolos Kaggle sin explorar. |
| `python -m edgelab techo-fx --simbolo SIMBOLO [--sesion SESION] [--dias-hold DIAS_HOLD] [--lado {1,-1}] [--tie {refund,loss}] [--empate-pct EMPATE_PCT] [--json]` | Guía previa de costo FX prop (swap asimétrico) y pBE de binarias. |
| `python -m edgelab sueltos [--absorber ARCHIVO [ARCHIVO ...]] [--fuente FUENTE] [--fecha FECHA] [--gancho]` | Trabajo medido que no está en esta rama (otros worktrees, informes de agentes fuera del repo) y cómo traerlo. |
| `python -m edgelab recursos [--json]` | Mapa vivo de SDK, datasets, condiciones y ejecutores. |
| `python -m edgelab indexar-investigacion [--build] [--audit] [--query QUERY] [--limit LIMIT] [--kind KIND] [--json]` | Construye, audita o consulta el índice FTS5 local docs/research/research_index.sqlite (sin sellados). |

## 2. Módulos del SDK (`edgelab.sdk`)
| Módulo | Uso principal |
|---|---|
| `edgelab.sdk.aporte` | ¿Una idea nueva suma una apuesta o es más de lo mismo? Se juzga la familia entera (el promedio de todas sus variantes, sin elegir la mejo… |
| `edgelab.sdk.barrido` | Barrido de miles de factores contra una sola pregunta (¿para dónde va?) sin engañarse: el azar se mide corriendo el resultado en el tiemp… |
| `edgelab.sdk.calendario_japon` | Feriados bancarios de Japón entre 2006 y 2026, por reglas (ley de feriados), más el cierre de fin de año (31 dic a 3 ene). |
| `edgelab.sdk.campanas` | Campanas del perfil de volumen: aprende su forma y encuentra las que son muy buenas salvo por una mordida. |
| `edgelab.sdk.cartera` | Utilidades de cartera: combinación ex-ante por 1/SD, colas y episodios. |
| `edgelab.sdk.causa` | La vara de una tanda de ideas con motivo, una versión de cada una: ¿paga?, ¿lo que la hace ganar es la causa?, ¿le gana a la mejor de N p… |
| `edgelab.sdk.china` | Datos chinos y tasas reales, públicos y diarios, para estudiar metales: futuros de Shanghái (oro, plata, cobre), precio de referencia de… |
| `edgelab.sdk.cierre_campana` | Cierre de una campaña: el agente escribe sólo su LECTURA; EdgeLab arma y asienta todo lo demás. |
| `edgelab.sdk.cloud_kit` | Kit autocontenido para corridas en la nube (Colab / Kaggle) y local. |
| `edgelab.sdk.competencia` | Entre lo que se propone y lo que se mide: de cada idea se arma la versión que más barata sale y se separa lo que NO se puede medir o usar… |
| `edgelab.sdk.contexto_minuto` | Qué estaba pasando en todos los mercados en el minuto exacto en que una estrategia entra. Sirve para cualquier regla con operaciones guar… |
| `edgelab.sdk.costos_swap` | Reexportación de costos canónicos y calculadora de swap/carry desde edgelab.costos. |
| `edgelab.sdk.cot` | Posiciones semanales de la CFTC por clase de operador (futuros solos): financieros (TFF) y materias primas (desagregado). |
| `edgelab.sdk.datos` | Lectores seguros de datos locales (< 2026-10-01) y registro de datasets. |
| `edgelab.sdk.disparadores` | Entradas intradía que se incrustan en una señal diaria: la señal fija el lado y el día; el disparador, el momento. |
| `edgelab.sdk.en_cuenta` | ¿Sirve en una cuenta prop, hoy? Lo que le faltaba a la exploración: cada regla se medía en R y contra su placebo, con el costo que tenía… |
| `edgelab.sdk.estrategias` | Las estrategias con alguna ventaja, escritas como piezas y auditadas: una sola definición por estrategia (config/estrategias.json). |
| `edgelab.sdk.fed` | Compras de deuda del Tesoro que hace la Reserva Federal de Nueva York (desde 2009): día, minuto NY en que cierra cada operación y monto. |
| `edgelab.sdk.fichas` | Motor de fichas: una campaña intradía es una ficha (señal, mercados, ventana, entrada, stop), no un script. |
| `edgelab.sdk.filtro_estado` | Pasa el filtro INDICE_DEBIL por todas las estrategias de índices del repo y dice a cuáles les sirve. `python -m edgelab filtro-indice`. S… |
| `edgelab.sdk.filtros` | Los indicadores de Nico como filtro: qué había alrededor del precio, y de qué lado, en el instante de entrar. |
| `edgelab.sdk.flujos_publicos` | Flujos obligados que se publican gratis: caja que saca o devuelve el Tesoro en cada liquidación, cupones que paga, subastas, recompras, s… |
| `edgelab.sdk.forex_props` | Utilidades para props de Forex/CFDs: costos con swap asimétrico y órdenes límite fill-through. |
| `edgelab.sdk.gobernanza` | Helpers de gobernanza: generación y validación de pre-registros, registro y aperturas A6. |
| `edgelab.sdk.indicadores` | Reexportación unificada de indicadores estructurales causales y rasgos de volumen/perfil. |
| `edgelab.sdk.lectura_ops` | Cómo leer el resultado de una corrida, siempre igual y en una página: cuánto gana, de dónde sale, cuánto puede ser azar y qué esperar afu… |
| `edgelab.sdk.noticias_en_regla` | ¿Cuándo pisa una noticia esta regla, y cuánto más caro sale ese minuto? |
| `edgelab.sdk.opciones_qqq` | Volatilidad implícita propia del Nasdaq a partir de opciones de QQQ (foto diaria de las 16:00, 2011-03 → 2025-12). |
| `edgelab.sdk.piezas` | Las piezas con que se arma una estrategia, a la vista, y su revisión automática: nada mira el futuro, los datos están sanos y las cuentas… |
| `edgelab.sdk.regla_fija` | Campaña de reglas fijas de punta a punta: el agente escribe la regla (una fila por operación) y acá se mide, decide y guarda. |
| `edgelab.sdk.salud_datos` | ¿Están sanos los datos? Velas, reloj y cambios de contrato de los futuros; fechas y huecos de las series diarias. `python -m edgelab dato… |
| `edgelab.sdk.senales` | Señales diarias definidas una sola vez: cada una dice, por sesión, si está activa, de qué lado y desde qué minuto se conoce. |
| `edgelab.sdk.stats` | Estadísticas canónicas de research: FDR BH, bootstrap mensual, Sharpe IC90, MDD, N_eff. |
| `edgelab.sdk.tanda` | Una tanda de ideas de calendario o flujo: cada idea es un lado por sesión (+1 compra, −1 vende, 0 nada) y un horario. El resto (contar an… |
| `edgelab.sdk.ticks` | Ticks crudos ya saneados: única puerta para leer `data/ticks_crudos/<SYM>_ticks.parquet` (release `edgelab-liquid-ticks-20261014`, privado). |
| `edgelab.sdk.traslado` | Traslado estándar de una regla de un mercado a otro: la misma idea, con todo lo que depende del mercado llevado a lo del destino. |
| `edgelab.sdk.variantes` | Probar cambios (salidas, entradas, parámetros) sobre operaciones ya hechas sin repetir los errores del 2026-12-28. |
| `edgelab.sdk.vecinas` | Las vecinas de una regla: la misma idea con un solo número cambiado. ¿Cuánto prueban? Casi siempre menos de lo que parece: comparten los… |
| `edgelab.sdk.ya_leidas` | ¿Esta regla es, con otro nombre, una que ya gastó su lectura? Se compara lo que ganó cada día en DESC, no cómo se llama. |
| `edgelab.propfirm.cuenta` | Cuentas prop por saldo (HyroTrader, FTMO, The5ers, FundedNext) con `guia_prop` consultiva no-descartante. Config: `config/propfirms/cuentas_saldo_fijo.json` |

## 3. Datasets Locales y Fronteras Selladas (`config/datasets_locales.json`)
_(Para chequear existencia real en esta PC usar `python -m edgelab doctor-datos`.)_

| Dataset ID | Ruta | Corte temporal | Acceso agente | Lector recomendado |
|---|---|---|---|---|
| `m1nt8_futuros_cme` | `data/m1nt8` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `edgelab.sdk.datos.cargar_sesiones_nt8` |
| `cboe_vix_dtb3` | `data/m1nt8/cboe_volatility_daily.parquet` | `HISTORICO_CONTIENE_NOV2026_RECORTAR_<2026-10-01` | `PERMITIDO_RECORTADO_<2026-10-01` | `edgelab.sdk.datos.cargar_vix_dtb3_causal` |
| `calendario_eventos_us` | `data/m1nt8/us_market_events_calendar_2006_2026.parquet` | `RECORTAR_<2026-10-01` | `PERMITIDO_RECORTADO_<2026-10-01` | `edgelab.sdk.datos.cargar_calendario_eventos` |
| `dukascopy_m1_indices_dev` | `E:/dukascopy_parquet_dev` | `< 2026-10-01 (2016–2026-09)` | `PERMITIDO_DEV_A5` | `edgelab.sdk.datos.cargar_sesiones_dukascopy_m1` |
| `pre2006_diario_yahoo` | `E:/DatosNT8/pre2006_diario` | `1990–2005` | `PERMITIDO_PREMUESTRA` | `pandas.read_parquet` |
| `intl_moderno_diario` | `E:/DatosNT8/intl_moderno_diario` | `2006–2026-09 (< 2026-10-01)` | `PERMITIDO_DEV_A5` | `pandas.read_parquet` |
| `fabrica_primas_prop_28` | `data/fabrica_primas_prop` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `edgelab.fabrica_frecuente_prop_v4._cargar_yahoo_v4` |
| `cripto_combo_series_a5` | `docs/research/cripto_combo_holdout_a5_20261205/SERIES_HOLDOUT_A5.csv.gz` | `2018–2026-09 (DESC, REP, EMBARGO, HOLDOUT)` | `SOLO_LECTURA_SERIES_PUBLICADAS` | `` |
| `crypto_binance_15m_calib` | `data/crypto_binance_15m_calib` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `` |
| `crypto_binance_pit_4h` | `data/crypto_binance_pit_4h` | `< 2026-10-01 (recortar por índice datetime; 221 pares USDT)` | `PERMITIDO_DEV_A5` | `` |
| `carril2_serie_canonica` | `docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz` | `2006–2026-09 (< 2026-10-01)` | `SOLO_LECTURA_SERIES_PUBLICADAS` | `` |
| `dukascopy_holdout_sellado` | `E:/dukascopy_HOLDOUT_SELLADO` | `>= 2026-10-01` | `PROHIBIDO_SELLADO_TERMINAL` | `` |
| `datos_holdout_sellado` | `E:/datos_HOLDOUT_SELLADO` | `>= 2026-10-01` | `PROHIBIDO_SELLADO_TERMINAL` | `` |
| `cot_cftc_publico` | `E:/CFTC_COT_publico` | `2010 -> informe del 2026-09-22` | `PERMITIDO` | `edgelab.sdk.cot.cambio_z` |
| `fed_compras_publico` | `data/fed_compras` | `2009 -> 2026-09-30` | `PERMITIDO` | `edgelab.sdk.fed.por_dia` |
| `flujos_publicos` | `data/flujos_publicos` | `1990 -> 2026-09-30` | `PERMITIDO` | `edgelab.sdk.flujos_publicos` |
| `china_publico` | `data/china_publico` | `2000 -> 2026-09-30` | `PERMITIDO` | `edgelab.sdk.china` |
| `opciones_qqq_publico` | `E:/QQQ_espejo_publico/qqq` | `2011-03 -> 2025-12-15, foto diaria 16:00` | `PERMITIDO` | `edgelab.sdk.opciones_qqq.serie` |
| `opciones_etf_publico` | `/dev/shm/opc` | `2008-01 (QQQ 2011-03) -> 2025-12, foto diaria 16:00` | `PERMITIDO` | `docs/research/riesgo_ajeno_20261230/opciones.py` |
| `dukascopy_m1_jforex` | `E:/dukascopy_parquet_dev` | `< 2026-09-30 22:00 UTC` | `PERMITIDO_DEV_A5` | `` |
| `nt8_m1_v2_20261222` | `E:/EdgeLab-turnos/subida_kaggle_20261223/nt8_m1_v2` | `< 2026-09-30 22:00 UTC` | `PERMITIDO_DEV_A5` | `` |
| `externos_20261223` | `E:/EdgeLab-turnos/subida_kaggle_20261223/externos` | `< 2026-09-30 22:00 UTC` | `PERMITIDO_DEV_A5` | `` |
| `ticks_spot_dukascopy` | `E:/dukascopy_desarrollo` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `` |
| `ticks_crudos` | `data/ticks_crudos` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `edgelab.sdk.ticks.leer` |
| `flujos_etf_diarios` | `docs/research/cadenas_causales_20261227/SERIES.csv.gz` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `pandas.read_csv + senales._de_la_vispera` |
| `cboe_vol_11_diario` | `data/cboe_vol_11` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `docs/research/miedos_relativos_20261229/miedos.py (cierres, medidas, vispera)` |
| `vix_minuto_dukascopy` | `sólo en Kaggle` | `2022-10-06 a 2026-09-30` | `PERMITIDO_DEV_A5` | `docs/research/vix_minuto_20261228/vix_minuto.py (cargar_vix)` |
| `vixy_5min_twelvedata` | `fuera del repo; se vuelve a bajar con Twelve Data` | `2020-02-10 a 2022-10-31` | `PERMITIDO_DEV_A5` | `docs/research/vix_2020_2022_20261229/medir.py (vixy)` |
| `flujo_60s` | `data/flujo_60s` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `` |
| `nt8_m1_6j_nkd` | `data/m1nt8` | `< 2026-10-01` | `PERMITIDO_DEV_A5` | `` |
| `sqx_m1` | `sólo en Kaggle` | `ver fechas en el archivo; recortar < 2026-10-01` | `PERMITIDO_DEV_A5` | `` |

## 4. Condiciones Causales Registradas
- **Catálogo base (`catalogo_condiciones.CONDICIONES`):** `28` condiciones (`COMUNES`: 15, `POR_MERCADO`: 13).
- **Extensión perfil y RVOL (`CONDICIONES_PERFIL_RVOL`):** `vm_dir_neg, vm_dir_pos, shape_b, shape_P, shape_I, tod_rvol_pico_prev`.

## 5. Operación, Visualización y Cierre
- **Edges operativos listados en `edges_probables.json`:** `20` entradas (ver tabla completa en `docs/cartera/EDGES_PROBABLES.md`).
- **Boleta diaria Núcleo 3P:** `python tools/boleta_diaria_nucleo3p.py --capital <USD> --modo <etf|futuros> --fecha <AAAAMMDD>` (`edgelab/live_swing/`).
- **Monitoreo secuencial e-proceso:** `python tools/forward_nucleo3p_eproceso.py` (`docs/forward/MONITOREO_NUCLEO3P_TERMINAL.md`).
- **Gráficos aislados (`viz/`):** `python viz/curvas_edgelab.py` (fuera de `edgelab/` y `tools/` para cumplir `test_dependencias_lock.py`).
- **Sincronización contexto IA y cierre:** `python tools/sincronizar_contexto_ia.py --check` / `python tools/cierre.py`.
