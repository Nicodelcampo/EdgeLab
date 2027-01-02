# Errores a no repetir y guardas — para el agente del Debian (registro del 2026-10-25/26)

Estado: VIGENTE (registro vivo: cada error nuevo se agrega acá en el mismo commit que su arreglo)
Fecha: 2026-10-26. Pedido de Nico: «hacé lo necesario para que ninguno de esos errores se vuelva a repetir en EdgeLab, y dejá registro
detallado de todos los errores de los que el agente del Debian se tendrá que cuidar, proteger y encargar».
Referente: `docs/NORTH_STAR.md`, cuerpo sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Complementa la tabla de `docs/research/GUIA_GRILLA_MASIVA.md` §2 (errores del 2026-10-22/24) y
`docs/research/areas_expansion_20261022/u1/REVISION_ERRORES_Y_PLAN_U1_CRUZADO.md`.

Cómo leer cada fila: **qué pasó → por qué importa → guarda (automática si dice «código»; si no, regla que el agente aplica) → qué hace
el agente del Debian**.

## A. Inferencia: matar de más o confirmar de más

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| E1 | La etapa de **pistas** exigía cada una de 20 pistas a nivel LORD++/20 (p ≤ 0,0005 en 6 meses): potencia 1–2 %. Con 0 confirmadas cerraba la familia como SIN_CANDIDATAS. EXPZ y ZGAP murieron así aunque ZGAP-NQ dio 18/20 pistas positivas y su canasta +5,2 pts/sesión (p 0,04). | Mataba familias por falta de potencia, no de edge; sólo sobrevivía lo evaluado antes del embudo (U1-CRUZADO). | **Código**: `escalera.canasta_pistas` + `veredicto_pistas`; `embudo._fin_pistas` prueba primero la canasta (una prueba, su propio paso de LORD++). Sólo REFUTADA (canasta en contra con potencia) cierra; el resto queda **PISTAS_VIVAS**. Tests en `tests/research/test_falsos_negativos_embudo.py`. | Un SIN_CANDIDATAS anterior al 2026-10-26 **no** es una refutación: revisar su potencia antes de usarlo como antecedente. |
| E2 | Una réplica **sin resolución** (umbral < p mínimo posible: «un rechazo era imposible») igual cerraba la familia (EXPZ-CFD). | Una prueba que no puede rechazar no informa. | **Código**: `embudo._cerrar` convierte en PISTAS_VIVAS todo SIN_CANDIDATAS de pistas sin veredicto REFUTADA (`tests/test_guardas_20261026.py::test_E1`). | Si ve «sin resolución» en un MEDIDO, la campaña sigue viva. |
| E3 | Sin ventana reciente para replicar las pistas, la familia se cerraba como SIN_CANDIDATAS sin haber probado nada. | Muerte sin prueba. | **Código**: ahora cierra como PISTAS_VIVAS («no se pudo probar»). | Declarar `pistas_replica.ventana` en la campaña cuando el OOS no sirve. |
| E4 | Se leyó «en contra sobre 2023» como refutación de candidatas del régimen actual. | El pasado no mata (ATJ-24, Nico). | **Código**: etapa **ATRAS** informativa (`embudo._fin_atras`): publica A_FAVOR / EN_CONTRA_PASADO / NO_CONCLUYENTE, nunca cambia `candidatas`. | Lo que mata es el OOS reciente con potencia o el holdout. |
| E5 | Se llamó «sin potencia» a un resultado que SÍ tenía potencia para la mitad del efecto del DESC. | Etiqueta engañosa: oculta que el efecto grande quedó descartado. | **Código**: veredicto `SIN_RECHAZO` (con potencia, no alcanza el efecto del DESC, no está en contra) separado de `SIN_POTENCIA`. | Informar las dos cosas: «el efecto del DESC no está» y «uno menor sigue posible». |
| E6 | Evidencia **post-hoc** (la canasta calculada sobre una réplica ya mirada) es tentadora como confirmación. | Ajustar con los datos. | Regla: lo calculado sobre una ventana ya mirada sólo **planifica** (N del holdout), nunca confirma. El acta lo registra. | Confirmar sólo en datos no mirados (holdout, forward). |
| E7 | Persistencia: la correlación entre períodos mezclaba calidad **estática** de la celda (p. ej. pierde siempre por costos) con persistencia de **régimen**. | Una canasta «de régimen» parecería funcionar por la parte estática. | **Código**: `persistencia.persistencia(..., desfase=12)`; régimen = ρ(0) − ρ(12). Controles en `tests/research/test_persistencia.py`. | Toda medición de persistencia publica los dos desfases. |
| E8 | Abrir un holdout **sin potencia** gasta la única apertura de la familia. Pasó el 2026-10-26 con U1-YM-GRILLA y U1-ZONAS-NQ (N 150, potencia ≈ 0) porque la guarda era sólo un aviso; además la potencia se calculaba con el recorte de Harvey-Liu, que da ≈ 0 para cualquier grilla masiva. | El holdout es el recurso más escaso. | **Código** (decisión de Nico): el ACTA del embudo planifica N con el efecto más reciente no mirado (OOS > réplica de pistas > fracción del DESC) y sube N hasta potencia 0,8; si ni con `holdout.n_max` (500) alcanza, cierra **SIN_POTENCIA_HOLDOUT** sin registrar la apertura (`embudo._plan_holdout`). Las dos actas se **anularon antes de mirar** (`holdout_ventanas.anular_apertura`, append-only) y se re-registraron con N ≈ 450. `tools/holdout_canasta.py` exige potencia ≥ 0,8. | Nunca anular una apertura con datos ya mirados (la función se niega). |
| E9 | El nivel de LORD++ de una familia baja con cada paso (ZONAS_GAPS y EXPANSION_ZONAS ya en 0,0019). | Cada paso extra encarece todos los siguientes. | Regla. | No gastar pasos en lotes sin potencia; la canasta y las pistas son dos pasos: planificarlos. |
| E10 | Un cambio de regla de decisión podía aplicarse a una campaña a mitad de camino **después** de ver su resultado. | Relajar un gate después de mirar. | Regla (sin código todavía): la campaña se frena ANTES de la etapa afectada hasta que la regla nueva esté commiteada (se hizo con U1-ZONAS-AVCL-NQ). | Si se cambia una regla, listar qué campañas están en o antes de esa etapa y frenarlas primero. |

## B. Operación: conductores, Kaggle, kernels

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| O1 | Conductor lanzado con la carpeta de estado (`--raiz`) equivocada: U1-ZONAS-NQ arrancaba de cero y habría relanzado su DESC. | Kernels duplicados, registro de pruebas doble. | **Código**: `tools/embudo_correr.py` se niega si la campaña tiene estado en otra carpeta (`problemas_conduccion`). | — |
| O2 | Dos conductores sobre la misma campaña. | Relanzan el mismo slug con estados distintos. | **Código**: lock `.conductor.pid` por campaña (ignorado por git); un segundo conductor se niega. | En el Debian conduce el timer (`conductor: debian`); nunca a mano además. |
| O3 | `pkill -f <patrón>` mató al propio shell que lo ejecutaba (el patrón está en su línea de comandos) y dejó el trabajo a medias. | Acciones cortadas sin aviso. | **Código**: `tools/embudo_correr.py --raiz R --detener CID` frena por pid. | Nunca `pkill -f`; usar `--detener` o `kill <pid>`. |
| O4 | Los conductores locales mueren con cada reinicio del contenedor; las campañas quedan en CORRIENDO sin nadie que las traiga. | Etapas que nunca terminan. | En el Debian lo cubre `edgelab-autopilot.timer` (cada 10 min). | Ver el estado con `--status`; una etapa CORRIENDO > 14 h ya la da por caída el embudo (`MAX_HORAS_KAGGLE`). |
| O5 | Un kernel que no arrancó (tope de sesiones de Kaggle, 404) se daba por «corriendo» para siempre. | Campañas trabadas. | **Código**: `KaggleRunner.estado` trata 404 / «no runs found» como error (relanza). | — |
| O6 | Kernels commiteados quedaron desactualizados al cambiar módulos que embeben (`grilla_generica`, `etapas`, `eventos`, `escalera`): CI rojo dos veces en el mismo día. | La guarda «script committeado» lanza código viejo. | **Código**: tests `*_al_dia` (CI) y `tools/reconstruir_kernels.py` (reconstruye todos). | Correr `python tools/reconstruir_kernels.py` antes de commitear cualquier cambio en `edgelab/`. |
| O7 | El kernel no embebía módulos con imports relativos (`sim.py` → `.holdout_guard`) ni lo que importan las etapas. | Falla recién en Kaggle. | **Código**: `embudo_runners.dependencias` resuelve imports relativos y suma las dependencias de los módulos base. | — |
| O8 | En Kaggle no hay `config/` (costos): un módulo que lee costos adentro del kernel falla. | Falla recién en Kaggle. | **Código**: la fricción viaja por entorno (`FRICCION`); el analizador la recibe por parámetro. | Nunca leer `config/` desde código que corre en el kernel. |
| O9 | Dos cuentas de Kaggle: sin la cuenta en el entorno, status/output van al host o la cabecera equivocados. | 401 o kernels «perdidos». | **Código**: `KaggleRunner._env(cuenta)` en lanzar/estado/traer; cabecera por cuenta (`kaggle_auth`). | Campañas nuevas con `"cuenta_kaggle": "auto"`. |
| O10 | Se tocó un archivo protegido (`tools/kaggle_launch.py`). | Rompe el manifiesto de protegidos. | **Código**: `tools/autopilot_protect.py check`. | Correrlo antes de cada commit; la cuenta viaja por entorno, no por el lanzador. |
| O11 | Un parche externo (Gemini v4) traía una base vieja y revertía blindajes. | Pérdida silenciosa de arreglos. | Regla. | De un parche externo aplicar sólo los archivos nuevos; nunca sobrescribir con su versión de archivos existentes. |
| O12 | Los conductores crean y modifican `MEDIDO.md`/`estado.json` en cada etapa: el índice de documentos queda desactualizado y el CI falla (`test_indice_de_docs_al_dia…`). | CI rojo con un commit de sólo estado. | Regla. | Antes de commitear estado de embudos: `python tools/docs_index.py --write`. |
| O13 | **SV1, 2026-10-26 22:00–23:00:** el CONTEO del holdout de U1-YM-GRILLA (también U1-ES/U1-ORO) cayó 3 veces con `IndexError` en `grilla_generica.correr` porque la señal dio **0 disparos** en la ventana sellada (`D.k` vacía no es entera) y el conteo leía `cx["perillas"]` de un DataFrame. Tres fallas = BLOQUEADA sin evidencia. | Una campaña muerta por un crash, no por datos. | **Código**: `correr` castea `k` a entera; `etapas.HOLDOUT_CONTEO` devuelve `conteo=[0,…]` cuando no hay disparos (`tests/research/test_guardas_20261027.py`). | Una BLOQUEADA por «la etapa X falló 3 veces (error)» se investiga en el log del kernel (`tools/kaggle_kernel.py output`), nunca se toma como veredicto; se reabre cuando la causa es infraestructura. |
| O14 | U1-ZONAS-NQ se lanzó a las 21:57 con slug `nicobuttaro/…` **antes** de que existiera la cabecera de esa cuenta (22:15): el push salió con la cabecera de `nicolasbuttaro` y `kernels/status` devuelve **403** `kernels.get denied`. `KaggleRunner.estado` no conocía el 403 y devolvía `running`: la campaña habría esperado 14 h (`MAX_HORAS_KAGGLE`). | Campaña trabada en silencio (O5 con otro código). | **Código**: 403 → `error` → relanza (test en `test_embudo_runners.py`). | Antes de habilitar una campaña fijada a una cuenta, verificar que su cabecera exista y dé 200 (`curl … datasets/view`). |
| O15 | CONTEO de U1-ZONAS-ES: el dataset sellado **no tiene ticks de ES** (`glob(...)[0]` → `IndexError`); CONTEO de U1-ZONAS-AVCL-NQ: NQ sellado **sin sesiones ≥ 20261023** (`m1_y_perfil` → «No objects to concatenate»). Las dos cerraron BLOQUEADA. | Falta de datos ≠ falta de edge. | **Código**: `embudo_main` dice «sin ticks sellados de ES» (O15) y, si no hay sesiones selladas en la ventana, escribe `conteo 0` (el embudo sigue mirando). | Sellar el instrumento antes de abrir su holdout (acción humana); mientras tanto la campaña espera en CONTEO. |
| O17 | **2026-11-08:** el kernel de ORB+EMA20 terminó en `error` y Kaggle no devolvió log: se relanzó a ciegas con una guarda supuesta. | Diagnóstico por conjetura; una corrida más. | **Código**: todo kernel de `construir_kernel.py` escribe `ERROR_KERNEL.txt` (traza completa) como archivo de salida. | Ante un kernel en `error`, bajar `ERROR_KERNEL.txt` antes de tocar nada. |
| O18 | **2026-11-10:** el kernel del paso INFO de HFT-CLUSTERS falló con `argmax of an empty sequence`: un evento caía en el último tick de la sesión y no había nada por delante. Los tests sintéticos no tenían ese borde. | Una corrida perdida (≈ 1 h). `ERROR_KERNEL.txt` (O17) dio la causa en un paso. | **Test**: `test_evento_en_el_ultimo_tick_no_rompe`. | Todo detector por eventos se prueba con el evento en el primer y en el último tick del bloque antes de lanzarlo. |
| O19 | **2026-11-10:** el lanzamiento del kernel `e0b_otros` no salió: el slug llevaba «_» (Kaggle no lo admite) y `tools/hft_clusters_info.py` imprimía la salida vacía del push sin fallar. Un `status` posterior dio 403. | Se habría esperado un kernel que nunca existió. | **Código**: el slug convierte «_» en «-» y el lanzador falla si la respuesta del push no trae `versionNumber`. | Después de todo lanzamiento, `status` del slug: `queued`/`running` o no se lanzó. |

## C. Construcción: reutilizar, motor correcto, datos

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| C1 | Se construyó un calendario de eventos propio cuando ya existía `edgelab/noticias.py` (con fuentes y la regla de las firmas). | Dos fuentes que pueden divergir. | **Código**: el filtro lee de `noticias.py` (`tools/eventos_desde_noticias.py` + test de frescura). Regla general: `python tools/existente.py buscar "..."` ANTES de escribir (ya en el prompt del programador). | Buscar también por concepto («noticias», «calendario»), no sólo por el nombre que uno pensó. |
| C2 | Se iba a usar `edgelab/engine.py` como motor: es **legacy**; el simulador formal es `edgelab/research/sim.py` (spec sellada). | Evidencia con fills distintos a los formales. | **Código**: el analizador usa un núcleo compilado idéntico a `sim.py` (test de equivalencia operación por operación). | Leer el docstring del módulo antes de reutilizarlo: si dice legacy, no. |
| C3 | Backtest en barras M1 habiendo ticks: objetivo y stop en el mismo minuto se resolvían como adverso. | Sesgo contra reglas de recorrido corto. | **Código**: `analizador` ejecuta tick a tick por defecto. | — |
| C4 | El backtest tick a tick en Python puro tardaba minutos por variante. | Pocas ideas probadas. | **Código**: núcleo numba (10 ms por variante sobre 20 M de ticks), una lectura de ticks por barrido. | Perfilar antes de lanzar (regla de la guía). |
| C5 | Candidatas de celdas raras (30–37 operaciones en 26 meses) que en el OOS daban 6, 1 y 0 operaciones. | OOS imposible de concluir. | **Código**: `seleccion.min_ops_oos` = 30. | — |
| C6 | Tests que fijaban la secuencia de etapas (OOS → TOPES) rompieron al agregar ATRAS. | CI rojo por cambio de flujo legítimo. | Regla. | Al cambiar el flujo del embudo, buscar `"TOPES"`, `"OOS"` en `tests/` y actualizar en el mismo commit. |

## E2. Errores de criterio (2026-11-09)

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| K1 | `APRENDIZAJES_ESPIRAL.md` siguió diciendo «Qué funcionó (confirmado)» para el stop ancho, el horario 09:30–12 y el imán cinco días después de que el atlas en bruto mostrara que son fricción en R. | El documento que lee el agente contradecía un resultado propio; se iba a reproponer como filtro. | **Código**: `docs/research/FACTORES.jsonl` es el registro único de lo vigente (corregir = entrada nueva con `reemplaza`); va completo en el núcleo. Corrección asentada en el documento. | Cuando un resultado contradice una lección escrita, corregir la lección en el mismo commit y asentar la entrada en el registro. |
| K2 | Efectos confirmados en R neto (S3, T3, ATR/volumen relativos, horario, imán) eran la fricción fija pesando distinto según el tamaño del stop. | Un filtro «de contexto» que en realidad selecciona stops grandes. | **Código**: `grilla_generica.correr` guarda `marginales_globales_bruto`. | Todo filtro o variante se juzga también en bruto; si sólo mejora en neto es fricción. |
| K3 | Ante una regla con poca ventaja se agregaban variantes (más celdas, más selección) en vez de entender qué factor la daba. | Infla la multiplicidad y la réplica cae a ≈ 0. | **Código**: lente `indagar_factor` uno de cada dos ciclos mientras haya pistas vivas; consigna del proponente y directiva 14. | Primero la indagación más barata del factor (bruto vs neto, activo, horario, lado); después, si sobrevive, una réplica congelada. |
| K4 | **2026-11-10:** se propuso una grilla de 20.736 celdas (216 definiciones de cluster × 96 de ejecución) sobre ~9 meses de un activo. | Es `F-SELECCION-EN-GRILLAS-GRANDES`: lo elegido así vale ≈ 0 en la réplica. | **Consigna del revisor**: KILL a toda grilla con retornos de más de 500 celdas sin un E0 sin retornos previo que la reduzca por regla mecánica. | Orden obligatorio: E0 sin retornos → una hipótesis de información contra placebo → P&L con ejecución fija. |
| K5 | 1R = ancho del cluster (2 a 12 puntos de NQ con 1,55 de fricción): 0,13 a 0,77 R de costo por operación. | Ninguna señal realista paga eso. | **Código**: `hft_clusters_info.barrera` (stop mínimo = fricción / 0,08). **Consigna**: el pre-registro declara la fricción en R; más de 0,08 se rediseña. | Stop = max(estructura, fricción / 0,08); reportar bruto y neto. |
| K6 | La vigencia de zonas y clusters se medía en barras de 5 ticks («300 barras ≈ 15–45 min» sin medirlo). | La definición cambia con la actividad y con el gráfico; el evento podía vencer antes del re-testeo. | **Código**: reloj en segundos (`hft_clusters_info.clusters_del_dia`). | Toda vigencia en segundos de reloj; verificar la duración real en el E0. |
| K7 | El documento habilitaba la señal «desde la barra de 1 minuto cuyo cierre es ≥ t_ns»: esa barra contiene precios anteriores a la detección. | Fuga de futuro por alineación. | **Test**: causalidad por prefijo (`test_clusters_del_dia_es_causal_por_prefijo`, `test_carrera_…`). | Sólo ticks, o barras cuya apertura sea, posteriores a `t_ns`. Todo detector nuevo trae su test de prefijo. |
| K8 | Sesión por día UTC por defecto, escala de volatilidad con la barra de detección completa, e historia de percentiles que se reinicia por trimestre. | Tres fugas o dependencias chicas que cambian qué se detecta. | **Código**: sesión CME (`trade_date`), escala de la barra anterior, familia de umbrales fijos. | Nunca día UTC como sesión; nada que dependa de dónde empieza el archivo. |
| K9 | Los umbrales visuales del indicador se ajustaron mirando gráficos del período de holdout (sin P&L); y se pidió auditar un adaptador que no estaba escrito. | Contamina el diseño; una auditoría sobre un documento no audita el código. | Regla. | Declarar en el pre-registro todo ajuste visual y su fecha; no usar esos umbrales en la prueba; auditar código con tests, no prosa. |

## E3. Errores de medición en indagaciones por rasgos (2026-11-10, HFT-RUPTURA, encontrados antes de ver resultados)

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| K10 | Terciles con `np.searchsorted(cuantiles, v, side="right")`: en un rasgo discreto con mayoría de ceros (picos, tendencia ±1, flujo, nº de visita) los cortes salían `[0, 0]` y TODOS los eventos caían en el tercil de arriba. Afectaba a dos versiones del kernel. | Celdas vacías o con todo el universo: la «indagación» de ese rasgo no medía nada. | **Código**: `hft_ruptura.estrato` (estrato = (v > c1) + (v > c2)), `CORTES_FIJOS` para discretos y `diagnostico_estratos` en la salida del kernel (marca estratos con < 10 %). **Test**: `test_estratos_discretos_no_colapsan_y_cortes_por_activo`. | Todo corte por cuantiles se prueba con un rasgo discreto lleno de empates; lo discreto lleva cortes fijos declarados. |
| K11 | La réplica congelaba el PROMEDIO de los cortes de NQ y ES y otra regla de borde (`[inf, sup)`) que la indagación (cortes por activo). | La réplica habría probado otra celda que la elegida: una confirmación de algo que nadie seleccionó. | **Código**: la réplica guarda `cortes_por_activo` y usa la MISMA función `estrato`. **Test**: `test_ruido_puro_…_replica_reproduce_la_celda` (mismos eventos). | El paso de confirmación reutiliza la función de la indagación; nunca reescribe la celda. |
| K12 | El pre-registro decía «ES cuenta sólo con ≥ 100 eventos» y el código exigía signo en ES siempre. | Una regla escrita sin su línea de código es una regla que no corre (error 23 del preflight, otra vez). | **Código**: `hft_ruptura._activos_ok`. **Test** en `test_seleccion_mecanica`. | Releer el pre-registro frase por frase contra el código antes de lanzar; cada condición con su test. |
| K13 | «Minuto del día» como hora del reloj ET: la sesión CME cruza medianoche y queda partida en dos extremos de la escala. | Terciles de horario sin sentido. | **Código**: minutos desde la apertura (18:00 ET). **Test**: `test_minuto_desde_la_apertura_de_la_sesion`. | Todo horario de futuros CME se mide desde la apertura de la sesión. |
| K14 | El control (sin zonas) recibía `flujo = 0` («neutro») en vez de «sin dato» y caía en el estrato del medio. | Comparación real contra control con otra cosa adentro. | **Código**: `net_dir = NaN` en el control. **Test**: aserción en el test de ruido puro. | «No aplica» es NaN, nunca 0. |
| K15 | `salida_s` («expansión limpia») arrancaba cuando el precio ya estaba a X/4 del rango, no cuando lo dejaba: medía otra cosa que su nombre. | Un rasgo mal medido se lee como descubrimiento o como nulo falso. | **Test** con el valor exacto calculado a mano (`test_salida_desde_el_ultimo_tick_dentro_y_eficiencia`). | Todo rasgo nuevo trae un test con un caso a mano cuyo valor se escribe antes de correrlo. |
| K16 | La regla de selección (≥ 0,08, meses, activos) no tenía barra estadística: sobre una caminata al azar eligió 3 de 69 celdas. | Habría gastado la ÚNICA réplica de la familia en ruido. | **Código**: nominación BH q 0,10 entre todas las celdas (H0: ruptura ≤ 0, bootstrap por sesión) antes de la regla. **Test**: `test_ruido_puro_no_selecciona_nada…`. | Toda regla de selección se corre sobre ruido puro antes de lanzar (preflight error 7): 0 seleccionadas. |
| K17 | `traer` de un kernel relanzado puede bajar la salida de la versión anterior (o de una que corrió con código ya corregido). | Interpretar una corrida descartada. | **Código**: `tools/hft_clusters_info.py::no_vigente` (usa `preflight.codigo_vigente` restringido a los módulos del modo); renombra a `*.NO_VIGENTE.*` y no escribe nada. **Test**: `test_traer_rechaza_resultados_de_codigo_no_vigente`. | Todo `traer` compara los SHA embebidos (`modulos`) con el árbol antes de leer. |
| K18 | La fricción del kernel está escrita como literal (`FRICCION = {...}`). | Si cambia `costos_canonicos.json`, el kernel mide con costos viejos sin avisar. | **Test**: `test_friccion_del_kernel_es_la_canonica` (compara con `edgelab/costos.py`). | Todo literal de costos en un kernel lleva su test contra `costos.py`. |
| K19 | El banco de eventos se diseñó con una especificación de ejemplo sobre la tabla de HFT-RUPTURA, que la indagación pre-registrada terminó mirando entera (las dos mitades). Nada en el código lo impedía. | La «mitad B» de una tabla ya analizada no es honesta: el banco habría confirmado lo que ya se vio. | **Código**: `banco_eventos.validar` exige `tabla_no_mirada: true`; la especificación de ruptura quedó en `false`. **Test** en `test_contrato_…`. | El banco sólo corre sobre tablas cuyos desenlaces nadie miró (otro activo, otra ventana, generador nuevo). |
| K20 | La guarda de código vigente (K17) marcó NO VIGENTE el resultado de contexto por un cambio en un módulo que el modo importa pero cuya parte cambiada no usa (una columna nueva). | Una guarda demasiado gruesa invita a saltearla a mano. | **Código**: `traer <modo> modulo=justificación` acepta un cambio REVISADO y deja la justificación escrita en el JSON (`cambios_aceptados`). | Ante NO VIGENTE: `git diff` del módulo entre el SHA embebido y HEAD; si no toca el modo, aceptar con la justificación concreta; si la toca, relanzar. |
| K21 | El banco corrió HFT-RUPTURA-OTROS (524 eventos) con `min_n` 100: ningún estrato de A podía llegar a 100, así que la mitad B se gastó en una sola prueba (el modelo) y las previas tenían MDE ≈ 0,19 contra un efecto de 0,08. El preflight no lo miraba. | La mitad B es de un solo uso: gastarla sin potencia es perder la tabla. | **Código**: `banco_eventos.preflight` bloquea si n_A / 3 < `min_n` y avisa el MDE de cada previa. **Test**: `test_preflight_frena_sin_potencia_para_celdas`. | Antes de correr el banco, mirar el aviso de potencia; ajustar `min_n` sólo ANTES de correr y declarado. |
| K22 | Una corrección del registro de factores usó `reemplaza` con el MISMO id: `cargar` filtra los ids reemplazados y la entrada nueva habría desaparecido. | Lo aprendido se pierde en silencio. | **Test**: `test_ninguna_entrada_se_reemplaza_a_si_misma`. | La corrección lleva un id nuevo (sufijo -B, -C…). |

| K23 | **2026-11-11:** el simulador propio de LUXIMB-HVN acreditaba −1 R al tocar el stop aunque el precio saltara más allá: +0,3 R en una caminata sin efecto. | Un motor optimista convierte ruido en «edge». | **Código**: motor único `edgelab/research/ejecucion.py` (stop al tick que lo cruza) y `calibrar` en el preflight de toda tabla. **Test**: `test_calibracion_detecta_el_stop_acreditado_en_su_nivel`. | No escribir simuladores propios: cadena estándar (`CADENA_DE_CORRIDA.md`). |
| K24 | **2026-11-11:** parametrizar `luximb_grilla.marcas_segmento(..., amp=AMP)` rompió el oráculo: el valor por defecto se ata al importar y los tests cambian `AMP` con monkeypatch. | Un parámetro «compatible» cambia el resultado sin aviso. | **Test**: `tests/test_parametros_por_defecto.py` (línea base `config/defaults_baseline.json`). | `param=None` y resolver la constante en la llamada. |
| K25 | **2026-11-11:** la calibración del motor con t por EVENTO daba falsas alarmas (±3–4,6): las entradas al azar del mismo día se pisan. | Una guarda que grita en falso se saltea. | **Código**: t por sesión en `ejecucion.calibrar`. | Todo t sobre eventos solapados se agrupa por sesión. |
| K26 | **2026-11-11:** el pre-registro de LUXIMB-HVN llamó «nunca mirado» a USATECH 2023–2025, que U1 (ancestro del linaje) ya usó. | Confirmar en datos ya mirados por el linaje sin declararlo. | **Código**: `tools/antecedentes.py --familia F` (presupuesto de datos del linaje). | Correrlo antes de escribir la sección de datos del pre-registro. |
| O25 | **2026-11-11:** el análisis congelado del holdout de HFT_RUPTURA importaba `scipy`, que no está en el entorno; falló al correr. | Un análisis de una sola vez que no corre. | **Test**: `tests/test_dependencias_lock.py` (sólo `requirements/core-bridge-dev.lock`). | Estadística común en `analizar_tabla` (Fisher sin scipy). |

## E4. Operación de SV1: actualización y reconciliación (2026-11-01 → 2026-11-10)

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| O20 | Al unir `HOLDOUT_VENTANAS`, agregar al final las 3 aperturas viejas de SV1 (`desde 20261023`) las habría vuelto vigentes: `aperturas_vigentes` se queda con la ÚLTIMA fila de cada `cid`. | Una unión «append-only» literal cambia en silencio la apertura del holdout de 3 familias, contra la directiva 6. | Simular `aperturas_vigentes` antes y después de toda unión; deben ser iguales. | Una apertura superada entra como `apertura_superada_sv1` (tipo que nadie lee como apertura), nunca como `apertura` (PR #184). |
| O21 | `update.sh` copia el `LIBRO_LORD` sucio del clon al estado y, después del checkout, restaura el del estado si difiere del release: con el libro viejo de SV1 (22 familias) habría pisado el de foundation (108). | Se re-gastan pasos de α ya consumidos y se pierden reservas. | Antes de `update.sh`: árbol limpio y `state/autopilot_runs/libro_lord.json` = LORD de la punta (mismo sha256). | Verificar familias y sha256 de clon y estado después del update. |
| O22 | `TRIAL_REGISTRY_GLOBAL` es una cadena de hash: copiar filas de otro registro rompe `prev`. | El contador global queda inválido. | `TrialRegistry.ensure` + `verify()`. | Nunca unir ese registro por líneas. |
| O23 | `sync_state.sh` copia los manifiestos con `cp -u`: después de un checkout, la versión del repo (más nueva) pisa en el estado la de SV1 de los 6 CONTEO del 26/27-oct. | Se pierde la custodia local de lo que lanzó el Debian. | Copia aparte en `state/autopilot_runs/launches_sv1_conteo_20261101/` antes del update. | Conservar y reportar los manifiestos de conteo locales (handoff 30-oct). |
| O24 | `git merge` como `edgelab` falla sin `user.name`, y un script encadenado siguió sobre la rama sin mergear (el TRIAL quedó encadenado sobre un head viejo; se descartó antes de commitear). | Commits sobre una base equivocada. | `git -c user.name='Agente Debian SV1' -c user.email=...` y `set -e` con comprobación de MERGE_HEAD y de ancestro. | Cortar ante el primer fallo de git. |

## E5. Errores «de principiante» en rutas ad hoc (2026-11-17, pedido de Nico: «opera demasiado poco; revisá los errores de principiante y estandarizá que no se cometan»)

Causa común: entre el 2026-11-15 y el 17 se midieron estrategias de afuera (FundedSync, reels/Franklin, QuantLab/SOM, catálogo SQX,
Turtles) con herramientas propias (`tools/*_seguimiento.py`, `tools/sqx_catalogo_medir.py`, `tools/mejora_*.py`) en vez de la cadena
estándar. Las guardas existían (E8, C5, K23) pero vivían en el embudo y en `tablas.py`: **la ruta ad hoc no pasaba por ellas**. La regla
ahora es que la guarda esté en el punto por el que pasan TODAS las rutas.

| # | Qué pasó | Por qué importa | Guarda | Qué hace el agente |
|---|---|---|---|---|
| K27 | Se abrió el holdout de cuatro familias sin potencia: SOM (N 29, potencia ≈ 0,08), Franklin (28, ≈ 0,07), FundedSync T (26) y TURTLES-ORO (≈ 0,6 operaciones esperadas; salió 0). Es E8 otra vez: `registrar_apertura` no pedía nada. Y se invirtió en mejorar y llevar al forward una regla de **5,3 operaciones por año** (Turtles: 196 meses para decidir). | Se gastó la única apertura de 4 familias; el forward de una regla lenta no decide nunca y no ayuda a pasar una evaluación de prop. | **Código**: `holdout_ventanas.registrar_apertura` exige `plan` de `plan_potencia` sin problemas: lectura de N fijo con potencia ≥ 0,8; seguimiento secuencial que decida en ≤ `MESES_MAX_DECISION` (60) meses con el efecto de desarrollo. Un solo criterio de «opera poco»: los meses para decidir = z² / (operaciones por mes × (R/desvío)²), la **información por mes** (Nico: un piso fijo de operaciones es arbitrario; una regla rara pero muy fuerte puede pasar, una frecuente con efecto mínimo no). `tablas.py holdout` exige `--plan`. Embudo y `holdout_canasta` registran su propio plan (ya lo decidían). En la cartera viva la unidad es la canasta: el plan de cada ficha queda como aviso. **Test**: `tests/test_guardas_principiante_20261117.py::test_K27_*`. | Antes de mejorar, abrir o mandar al forward: `python tools/potencia_previa.py <ops>` (y `--fijo N` para un holdout). Si dice NO: subir frecuencia (canasta, más instrumentos, otra temporalidad) o dejarla como pista; nunca abrir. |
| K28 | Simulador de barras propio (`sqx_catalogo.simular`) sin calibrar: en las órdenes stop el extremo de la barra de entrada contaba como posterior al llenado. Pesimista: −0,5 R en una caminata al azar; mató la corrida v1 del catálogo (INSIDE_BAR −0,42 → −0,05 con el M1). | Un motor sesgado (para cualquier lado) cambia veredictos; K23 ya lo había prohibido. | **Test**: `test_K28_ningun_simulador_nuevo_sin_calibracion` (línea base `config/simuladores_baseline.json`: todo `def simular*/_sim*` nuevo falla salvo que se registre con su test de calibración) y `test_calibracion_motor_barras` (con M1: R ≈ 0; sin M1: −0,5). | Usar `edgelab/research/ejecucion.py`. Si hace falta un motor de barras (D1 de 20 años), resolver el orden intrabarra con M1 y registrar la calibración antes de medir. Límite conocido: con el M1 sólo, stops de 2–3 rangos de minuto siguen sesgados en contra (≈ −0,1 R). |
| K29 | El catálogo midió 136 pruebas y ≈ 60 tenían menos de 30 operaciones (COT, MR, price dip: ≈ 1 por año). No podían rechazar y duplicaron el denominador de BH de las que sí. | Multiplicidad gastada en pruebas imposibles: hace más difícil nominar las buenas (exigía p ≤ 0,0007). | **Código**: `escalera.separar_por_n` (n ≥ 30, conteo SIN P&L) y `potencia_previa.py --conteo`. **Test**: `test_K29_*`. | Contar operaciones de cada prueba sin mirar resultados ANTES del pre-registro; las de n < 30 se declaran SIN_POTENCIA_PREVIA y no entran a la familia. |
| K30 | Se pre-registró y midió sin mirar la frecuencia ni la potencia; recién al final se vio que «Turtles viernes» era otra estrategia (78 de 83 salidas por el viernes, mediana 3 velas) y que operaba 5 veces por año. | Lo que define la estrategia y su potencia se descubre tarde, después de gastar pruebas. | **Test**: `test_K30_preregistros_nuevos_declaran_potencia_previa` (todo `PREREGISTRO*.md` nuevo lleva la línea «Potencia previa:» de `potencia_previa.py`; línea base `config/preregistros_baseline.json`). | En el pre-registro: frecuencia, meses para decidir y distribución de salidas (motivo, mediana de barras) de la regla tal cual, antes de cualquier variante. |
| K32 | Las guardas K27–K30 y las de CLAUDE.md (hash del North Star, justificación económica, cómo podría refutarse, etapa EF, antecedentes) eran texto: la ruta ad hoc contó pruebas en el registro global con `TrialRegistry.ensure` a mano y nadie verificó el pre-registro. Nico: «salteártela demuestra que hay que cambiarlo: tiene que usarse todo EdgeLab, y bien». | Una regla escrita sin su línea de código no corre (K12); el atajo es siempre el camino de menor resistencia. | **Código**: `preflight.validar_preregistro` (cada requisito con su fuente); `tools/registro_global.py preregistrado` es la única forma de contar una campaña fuera de la maquinaria estándar; **test de CI** `test_K32_toda_prueba_nueva_del_contador_pasa_por_edgelab` (toda fila nueva del contador global o viene del embudo/banco/analizador/autopilot o cita un pre-registro válido) y `test_K30_K32_preregistros_nuevos_cumplen_lo_que_pide_edgelab`. | Orden de una corrida ad hoc: `antecedentes.py` → `potencia_previa.py` → pre-registro con sus dos líneas → commit → `registro_global.py preregistrado` → correr. Si algo no está en EdgeLab, se agrega a EdgeLab; no se mide por fuera. |
| K33 | Para medir el catálogo se cargaron spreads **estimados por Internet** (6J, ZB, CL, ZN, HG, NKD, SI) en la tabla canónica: `costos.py` dejó de lanzar `CostoNoMedido` y la guarda «sin componente medido no se lanza» quedó apagada para TODO EdgeLab (embudo, autopilot, promoción). Lo detectaron 3 tests que el cierre no corría. | Una estimación pedida para una medición se volvió costo canónico para todos. | **Código**: `costos.spread_ticks` rechaza `spread_estimado` salvo dentro de `costos.estimados_permitidos(<pre-registro>)`; las dos mediciones que lo declararon lo usan explícito. **Test**: `test_K33_spread_estimado_no_es_medido`. | Un dato estimado se marca y se habilita sólo en la medición que lo declara; nunca se vuelve el default. |
| K34 | `tools/cierre.py` pasaba en verde con 4 tests rotos por cambios del día (kernels embebidos desactualizados por `escalera.py`, costos, embudo, promoción) y 5 documentos sin `Estado:`: corría 8 tests y la suite completa tarda 30 min. | «Cierre verde» se lee como «no rompí nada». | **Código**: el cierre reconstruye los kernels (`reconstruir_kernels.py`, O6) y corre también los tests de kernels al día, costos, embudo, promoción, ventanas e índice de documentos (≈ 50 s). | Si un cambio toca un módulo con consumidores fuera de esa lista, correr la suite completa antes de pushear (`pytest tests -m "not vectorbt"`, en segundo plano). |
| K31 | Se commiteó con `tools/cierre.py` en rojo: el comando iba en un tubo a `grep` y el `&&` siguiente miró el código de `grep`. | CI rojo y un commit que dice más de lo que hay. | Regla. | `python tools/cierre.py && git commit …` sin tubos en el medio (o `set -o pipefail`). |
| — | Reconocido como ya cubierto y salteado: `tools/antecedentes.py` y `tools/existente.py buscar` no se corrieron antes de construir el motor del catálogo (C1/K26); habrían mostrado el motor único (K23). | — | Regla existente. | Correrlos SIEMPRE antes de escribir un módulo de medición, también en las rutas ad hoc. |

## E6. Errores de unidad y escala (2026-11-18, auditoría pedida por Nico: «revisá otros errores de ese estilo»)

Fuente: `docs/research/m1_largo_20261117/AUDITORIA_Y_VIEJAS.md`. Índice de lectura por corrida: `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md`
(su línea «Lectura previa:» la exige `preflight.validar_preregistro`).

- **K35, unidad de riesgo.** Cada regla se mide en su propio R (neto / stop INICIAL). Medir en ATR diario diluye 3–10 veces a las reglas que
  arriesgan mucho menos que un ATR: así T, A20, E, F y V parecieron «sin ventaja» o «frágiles». Hay que verificar en el código que la columna
  de riesgo sea el stop inicial (T guardaba el activo al salir).
- **K36, parámetros en puntos fijos.** Topes de stop, objetivos y filtros en puntos convierten la regla en otra cuando el precio y el rango
  cambian. Antes de comparar épocas, listarlos y decidir en qué épocas la regla es la misma (T tope 100 pts, E 30/45, F 125).
- **K37, puntos por operación entre años.** No se comparan entre años con precios distintos: el «crecimiento» de EdgeReplica era en parte
  escala. Usar R o ATR.
- **K38, ajuste de quien diseñó la regla.** Una regla de un tercero se prueba fuera de lo que su autor pudo usar: otro instrumento u otros
  años. Los módulos de FundedSync sólo funcionan en NQ 2020+; T es la excepción porque también pasa ES y YM.
- **K40, stop de M1 al extremo de la vela (2026-11-18).** Con pseudo-ticks de M1, «salir al tick que cruza el stop» cobra el extremo de
  la vela. Con stops chicos es pesimista: en LUXIMB-A5 la calibración falló 12/12.
  - **Corrección:** con `m1_sintetico` (lo marcan los lectores M1), el stop sale en su nivel, salvo un hueco en la apertura. Está en
    `ejecucion.py`, `luximb_hvn._e0_nb` y el motor de grilla (`areas_expansion.simular_cierre_m1`, `grilla_generica.simular_ops`).
  - **Riesgo:** M1 no ve saltos dentro de la vela. Por eso toda familia en M1 se calibra contra ticks (K30); en NQ dio igual o más
    pesimista.
  - **Corridas descartadas:** el «atrás» del 17-nov y papel M1 del 15-nov (motor de grilla con la convención vieja), relanzados.
- **K41, tabla de código viejo (2026-11-18).** `tablas.py traer` salteaba las tablas ya bajadas sin revisar con qué código corrieron, y
  la calibración de ESCALONADAS-M1 comparó tablas viejas contra M1 nuevo. **Guarda:** `traer` revisa también lo ya bajado y lo aparta
  como `*.NO_VIGENTE.*`; `_tablas` (explorar, congelar, confirmar) y `a5_campana._ticks` se niegan a leer una tabla de código viejo.
- **K42, potencia a un α más laxo que el reservado (2026-11-18).** Se declaró potencia 0,9 a α 0,05 para ORB O1 cuando el nivel
  LORD++ reservado de la familia era 0,0036 (potencia real ≈ 0,5). **Guarda:** `holdout_ventanas.registrar_apertura` rechaza un plan
  «fijo» con `alfa` mayor que el nivel de una reserva abierta de la familia (`_exigir_alfa_reservado`).
- **K43, veredicto de calibración escrito a mano (2026-11-18).** La validación de papel M1 aprobó ASIA con «≈ 1 ee» usando el EE de
  M1, cuando el pre-registro decía «< 1 error estándar» sin precisar cuál. **Guarda:** el veredicto de una calibración o validación
  de fuente sale de `a5.calibrar_por_sesion` (criterio único) y queda en JSON (`tools/papel_m1.py validacion`, `a5_campana.py
  calibracion`).
- **K44, script que no compila (2026-11-18).** `tools/orb_confirmacion_o1.py` se commiteó con un paréntesis de más: no tenía test.
  **Guarda:** `tests/test_gobernanza_20261118.py::test_todo_el_codigo_compila` compila todo `tools/` y `edgelab/`.
- **Acceso a datos (2026-11-18).** El M1 de NT8 vivía en una carpeta temporal bajada a mano y pasada como argumento: no reproducible ni
  verificado. **Guarda:** `python tools/datos.py traer|importar M1NT8` deja `data/m1nt8/` con `PROCEDENCIA.json` (sha256 y tamaño
  contra el origen); las herramientas leen `datos.ruta("M1NT8")` por defecto.
- **K45, columnas de identidad perdidas (2026-11-18).** `a5_campana.correr` escribía OPS sin `trig`, `base` ni `conf`, y el análisis
  pareado del filtro de picos no podía emparejar gatillos. **Guarda:** `a5_campana.columnas_ops` conserva siempre las columnas de texto
  y las que declare `conservar` en CAMPANA.json (`test_ops_conserva_columnas_de_identidad`).
- **K46, factor vivo apoyado en evidencia descartada (2026-11-18).** F-ASIA-NQ-NOCHE-MOVIDA siguió como PISTA_VIVA citando un largo
  DESCARTADO hasta que se revisó a mano. **Guarda:** `test_ningun_factor_vivo_se_apoya_en_evidencia_descartada`: una pista o palanca
  no puede citar un documento con `Estado: DESCARTADA`.
- **K47, comparar agregaciones distintas (2026-11-18).** La validación de papel M1 promediaba sólo las celdas que operan; la ficha suma
  y divide por el número de celdas. ASIA parecía duplicar a los ticks, se dio por no medible y se culpó al motor M1. El motor coincidía
  con los ticks operación por operación (1.804 en común, mediana de la diferencia 0). **Guarda:** `papel_m1.validacion` usa
  `canasta_por_sesion`, la misma función que la ficha (`test_validacion_de_papel_usa_la_agregacion_de_la_ficha`). **Práctica:** antes
  de culpar a un motor, comparar operación por operación contra la fuente de verdad. Una diferencia en un agregado puede ser la
  agregación.
- **K48, variable de régimen que se conoce después de la entrada (2026-11-18).** `papel_regimen` define la `noche` de la sesión d como
  el rango 18:00→09:00 de esa misma sesión, y ASIA entra entre las 18:00 y las 09:00. La «noche movida» (dosis-respuesta, encendido
  p 0,007) usaba el futuro: en desarrollo, la misma noche da +0,19 R alto − bajo y la noche anterior, +0,08. **Guarda:**
  `papel_regimen.CONOCIDA_H` declara a qué hora de la sesión se conoce cada variable; `mapa` y `encendido` exigen las horas de entrada
  y marcan NO_CAUSAL lo que se conoce después (`test_variable_de_regimen_que_se_conoce_despues_de_la_entrada_no_se_usa`).
- **Operaciones sin riesgo inicial en una canasta en R (2026-11-18).** Con `neto / riesgo`, una operación con stop en la entrada da
  NaN y arrastra a toda su sesión. **Práctica:** filtrar por operación (`riesgo > 0`, como `k > 0` en el motor) antes de agregar, y
  publicar cuántas quedaron afuera.
- **K48 en el atlas de FundedSync (auditoría del 2026-11-18).** `fundedsync_mecanismos` usaba noche/gap/orb15 con módulos que entran
  antes de que se conozcan. Las 7 «elegidas» en A de esos ejes eran la fuga (ninguna replicó). **Guarda:** `CONOCIDA_EJE` en el
  atlas, con `papel_regimen.horas_de_sesion`. **Regla general:** toda variable de contexto declara su hora de conocimiento, y se
  compara con la hora de entrada de CADA módulo, no de la familia.
- **K49, gastar REP en una prueba sin potencia (2026-11-18, GEX).** GEX existe desde 2011 (≈ 3.500 días). Se usó REP para una
  etiqueta binaria con potencia real ≈ 0,3 (filas no independientes); la variable y la forma útiles salieron después, en DESC, y para
  confirmarlas hubo que juntar REP + HOLDOUT ya contaminados. **Regla:** con datos cortos se pre-registra TODA la cadena antes de tocar
  REP (variable, desenlace continuo si se puede, forma operable). La potencia se calcula en DÍAS al nivel LORD, y no se abre REP ni
  HOLDOUT con potencia < 0,8: se sigue explorando en DESC. El forward no reemplaza a un diseño que gastó los datos. **Guarda:**
  `a5.plan_lectura` / `a5.exigir_potencia` (potencia en días al nivel LORD); `a5_campana rep` no lee REP para las celdas sin
  potencia (SOLO las con ≥ 0,8 entran a LORD) y se niega si ninguna llega; las herramientas ad hoc llaman a `exigir_potencia` antes
  de abrir una lectura (`test_k49_potencia_de_la_lectura_en_dias`).
- **K50, registro .jsonl malformado (2026-11-19, LINAJES).** Un commit de otro agente agregó a `LINAJES.jsonl` una línea vacía y un objeto sin salto de línea final; el alta siguiente (ROBOQUANT) quedó pegada en la misma línea y `tools/antecedentes.py` dejó de funcionar para todos. Ningún test leía los registros. Guarda: `test_jsonl_de_registros_parsean_linea_por_linea` (todo `docs/research/*.jsonl` versionado parsea línea por línea). Práctica: escribir los registros con su herramienta (`registro_global.py`, `factores.py agregar`) o con `json.dumps(obj) + "\n"`, nunca a mano.
- **K51, correr sin estar contada (2026-11-19, FRICCION-RQ).** `registro_global.py preregistrado` se negó a contar (faltaba la sección de justificación económica) pero el lanzamiento estaba encadenado con `;` y arrancó igual; se mató antes de escribir resultados y quedó registrado como descartado. **Guarda:** `registro_global.exigir_contada(prereg)` al inicio de cada herramienta ad hoc que mide desenlaces (`test_k51_corrida_ad_hoc_exige_estar_contada`); el lanzamiento va en un comando aparte, nunca después de un `;`.
- **K53, definición que nunca dispara en datos reales (2026-11-19, FLUJOS-MACRO FM6).** La sesión CME arranca 18:00 del día previo; un umbral de minuto sin tope superior (`mo >= 495`) tomó la vela de las 18:00 y la caja de la mañana quedó vacía: FM6/FM6N con 0 disparos en 8 meses. El test sintético pasaba porque sus sesiones no cruzan la medianoche. **Guarda:** `a5_campana.calibracion` frena (SystemExit K53) si una definición o control no tiene disparos en la calibración; `test_fm6_dispara_con_sesiones_reales_que_cruzan_medianoche` con M1 real. Las tablas calculadas con el código viejo se descartan (K41).
- **K54, insumo externo ausente en un entorno (2026-11-19, FLUJOS-MACRO FM7).** El módulo busca `cboe_volatility_daily.parquet` y, si no lo encuentra, usa un respaldo (RV5, ATR/cierre). El kernel de ticks de Kaggle no tenía el dataset M1NT8: la tabla de ticks salió con `vix_prev` vacío y la de M1 con VIX real, y la calibración comparó dos reglas distintas (FM7: 42/209 sesiones comunes; FM1 con otro stop). Ningún veredicto cambia (FM1/FM2 tenían neto negativo, FM7 no calibraba), pero la calibración de FLUJOS-MACRO y OPTION-ALPHA no vale para las reglas que usan VIX. **Guardas:** `a5_campana.insumos_distintos` (columna de contexto presente en M1 y ausente en ticks → SystemExit) y `tablas.insumos_externos` (adjunta el dataset M1NT8 a los kernels de módulos que lean CBOE o el calendario). Test: `tests/test_gobernanza_20261118.py::test_k54_ticks_sin_insumo_externo_no_calibran`. Regla: un respaldo silencioso es un cambio de regla; el respaldo sólo vale en tests sintéticos.
- **K55/K56, grillas leídas sin mecanismo y épocas leídas sin episodios (2026-11-19).** La «variante rápida» de Z (cubeta 10/EMA 10) que recomendé tenía 4 operaciones en 18 años (las perillas cortas hacen el filtro casi imposible); A20 tiene 1,2 variantes efectivas entre 81 (sus «81/81 positivas» no valen como meseta); el «apagado» de la reversión corta lo explicaban 3 meses de crisis. Regla: antes de leer una grilla, operaciones por celda y número efectivo de variantes; antes de declarar una regla apagada, descomposición por meses. Lo encontró la pregunta de Nico, no un gate: `docs/research/MIRADA_HUMANA_20261119.md`.
- **K57, límite diario de prop aplicado al cierre (2026-11-27).**
  - Qué pasó: `cartera_lucid._sim_cuenta` y `lucid_canastas._sim` cortaban el día en −DLL sólo si el **cierre** era peor. Lucid liquida
    cuando el P&L del día toca el DLL **durante** el día.
  - Efecto: la ventaja por mes de los planes grandes de la 150K estaba inflada 35–40 % (4 micros: +$330 → +$213), y la 25K y la 50K
    parecían tener planes sensatos.
  - Regla: todo simulador de cuenta prop con DLL usa el mínimo intradía del día (`tools/intradia_min_cartera.py`, parámetro `xmin` de
    `_sim_cuenta`).
  - Guarda en código: `tests/research/test_cartera_lucid_calibracion.py::test_sim_cuenta_dll_sobre_minimo_intradia`.
  - Lo encontró la revisión pedida por Nico («quizás fuiste demasiado estricto»), al contrastar los dos simuladores.

- **K58, hora de una fuente externa distinta de la documentada (2026-11-27, TRZ-EXTRANJEROS).**
  - Qué pasó: HistData documenta «EST fijo», pero su sello es la hora de Nueva York con horario de verano y marca la apertura de la
    vela. La compuerta de calibración falló en T, R y Z hasta que una correlación minuto a minuto contra NQ futuros mostró 1 h de
    desfase en verano.
  - Regla: toda fuente intradía nueva se alinea contra una referencia del mismo subyacente, en invierno y en verano, antes de medir.
  - Guarda en código: `edgelab/research/alineacion_horaria.py::exigir_alineada` (`tests/research/test_alineacion_horaria.py`).
- **K59, costo en la escala de otro instrumento o de otra época (2026-11-27, TRZ-EXTRANJEROS; lo encontró Antigravity).**
  - Qué pasó: la fricción de NQ en puntos (1,5455) se restó a índices europeos llevados a la escala de NQ de cada día. En 2010–2019
    (NQ 2.200–4.500) eso son 5–7 pb por viaje, contra ≈ 1 pb de un futuro europeo, y la t de −4,57 exageraba la caída (−1,37 con
    costo proporcional). El veredicto no cambió: el bruto en 2020–2026 es ≈ 0.
  - Regla: un costo trasladado a otro instrumento o a una escala transformada se expresa en pb del instrumento de destino y se publica
    con su sensibilidad (fijo y proporcional). Es un costo estimado y declarado (K34).
  - Guarda: guía (`LEER_ANTES_DE_CADA_CORRIDA.md` §8).
- **K60, cambiar la muestra después de ver el resultado (2026-11-27, CRIPTO-V3-2019; addendum de Antigravity).**
  - Qué pasó: la primaria pre-registrada (9 meses, t 1,64) se recalculó sin los 3 meses en cero (sin universo) y pasó a t 1,73,
    rotulada CONFIRMA, sobre 6 meses.
  - Regla: el veredicto sale de la muestra pre-registrada. Una exclusión decidida después es una sensibilidad: se publica y no cambia
    el veredicto. Un mes sin posición es un retorno 0, no un dato faltante.
  - Guarda: revisión cruzada entre agentes (la revirtió la revisión de Claude) y guía §8.
- **K61, variable exógena de otro mercado en una prueba de transferencia (2026-11-27, CONFIANZA-SIN-FORWARD H1).**
  - Qué pasó: VBB usaba el VIX de EE. UU. para decidir en DAX, Nikkei o ASX; dio negativo afuera y bajó la canasta.
  - Regla: al transferir una regla a otro mercado, cada insumo exógeno se reemplaza por su equivalente local (VSTOXX, VHSI…) o la regla
    se excluye. Se decide antes de mirar y se declara en el pre-registro.
  - Guarda: guía §8.
- **K62, recomendar una fuente de datos sin verificar que cubre el símbolo y la temporalidad (2026-11-27, bonos AR).**
  - Qué pasó: recomendé pagar TradingView Premium para exportar intradía de bonos de BYMA. Antigravity lo verificó en el gráfico: para
    bonos de BCBA todas las temporalidades intradía están deshabilitadas.
  - Regla: antes de recomendar una compra, se verifica el símbolo exacto y la temporalidad (prueba gratis, captura o muestra). Si no
    se pudo verificar, se dice explícitamente.
  - Guarda: guía §8.
- **K63, `registro_global.py` sin argumentos consolidaba el registro (2026-11-27).**
  - Qué pasó: corrí la herramienta sin argumentos pensando en `preregistrado` y reescribió `TRIAL_REGISTRY_GLOBAL.jsonl`; se restauró con
    `git checkout`.
  - Guarda en código: sin argumentos sólo muestra la ayuda; consolidar exige `consolidar` (`tests/test_guardas_20261127.py`).
- **K64, ventana móvil que cruza meses sellados (2026-11-27, BONOS-RATIOS).**
  - Qué pasó: la media y el desvío móviles del ratio, y la ventana futura del desenlace, tomaban días de meses HOLDOUT o EMBARGO
    vecinos a un mes DESC/REP.
  - Regla: toda ventana (pasada o futura) de una observación DESC/REP tiene que caer entera en meses DESC/REP; si no, la observación
    se marca SELLADO.
  - Guarda en código: la máscara `limpio` de `tools/bonos_ratios.py::_serie` y de `tools/bonos_rotacion.py::_exceso`. Patrón a copiar en
    cualquier serie diaria con ventanas largas sobre A5.
- **K65, veredicto fuerte con un nulo sin potencia o con un costo no representativo (2026-11-28, revisión propia).**
  - Qué pasó:
    - en M5 escribí «el edge del motor es exposición» con un timing de IC [−0,41; 0,80] (efecto mínimo detectable 0,51);
    - en BONOS-ROTACION declaré EN_CONTRA a GD30/AL30 con un costo 2,5 veces el de la rueda y una réplica de 11 meses.
  - Regla: todo NO_CONCLUYENTE o EN_CONTRA publica su IC y su efecto mínimo detectable, y el costo usado tiene que ser representativo del
    momento en que se opera (si no, va su sensibilidad antes del veredicto). Sin eso, el texto dice NO_CONCLUYENTE.
  - Guarda: guía §8 y `auditoria_claude_20261128/REVISION_PROPIA_20261128.md`.
- **K66, apalancamiento sin costo de financiación: la tasa de la caja medida como ventaja (2026-11-29, apertura del motor V2).**
  - Qué pasó: el motor V2 lleva cada activo al 10 % de vol (apalancamiento hasta 3) y suma el retorno total de ETF ajustados por
    dividendos sin restar la tasa corta. SHY (lev ≈ 2,5) entraba en todos los orígenes y un tercio del Sharpe del holdout (1,38 → 0,84) era
    carry de la caja apalancado. Macro RP, MVC1 y FXF3 miden retorno total de ETF sin restar la tasa.
  - Regla: todo retorno de ETF, acción o canasta al contado se mide **en exceso de caja** (`r − exposición × tasa a 13 semanas`); los
    futuros y el FX al contado ya lo están. Antes de leer un Sharpe de algo comprado en un activo de poca volatilidad, verificar que no sea
    la tasa.
  - Guarda: `tools/metasimu_v2_holdout.py::rf_diaria` y `cobra_rf`; guía §8; `metasimu_v2_holdout_20261129/ADENDA_K66_FINANCIACION.md`.
- **K68, continuo de futuros sin ajustar el roll en tenencias de más de una sesión (2026-12-05, auditoría de descartes).**
  - Qué pasó: el M1 de NT8 (`edgelab-nt8-m1-futuros`) es `MergeNonBackAdjusted`: el día del cambio de contrato el precio salta por la
    diferencia entre contratos. El motor V2/V3 (ES, NQ, YM, RTY, EMD, GC en D1 y H1), Carril 2 y toda regla de varios días lo midieron
    sobre ese continuo. Un comprado sin ajustar gana una deriva que no se cobra: GC +2,5 %/año, SI +3,1, NQ +1,25, RTY +1,2, CL +5,6, NG +27,
    ZN −1,4, ZB −1,3 (2006–2026). En Carril 2 el efecto es chico (REP t 6,24 → 6,01; Double Seven en GC 0,09 → 0,05 R).
  - Regla: toda tenencia que cruce una sesión de cambio de contrato se mide sobre el continuo ajustado (`roll_nt8.ajustar`) o restando el
    salto (`tools/roll_nt8.py cruces`). Las reglas intradía (salida antes del cierre de la sesión) no se tocan.
  - Guarda: `edgelab/metasimu/roll_nt8.py` (detector por la hora de reapertura del empalme: 4 rolls/año en índices, bonos y divisas, 5–6 en
    metales, 12 en energía) y `tests/research/test_roll_nt8.py`; `auditoria_descartes_20261205/AUDITORIA.md`.
- **K69, cifras publicadas con un caché anterior a una corrección de código (2026-12-05, MOTOR_V4_PRIMAS).**
  - Qué pasó: el 1-dic (`ea6de4ae6`) se corrigió la fricción de USDJPY en el MetaSimu V2. USDJPY cotiza al revés que 6J, y la fricción
    era ≈ 10.000 veces menor. El universo `universo_v2.npz` del 28–30-nov no se regeneró, y las cifras del motor (V2 0,558, V3-T 0,663,
    HOLDOUT A5 0,84) siguieron citándose. Regenerado, V3-T da 0,452 (t 1,57) y V2 0,334. Reproducción exacta del 0,663 con la fricción
    vieja en `motor_v4_primas_20261205/RESULTADO.md`.
  - Regla: una corrección de costos, datos o motor invalida toda cifra calculada con un caché anterior. En el mismo commit del arreglo se
    listan los resultados afectados y se regeneran o se marcan «con código viejo».
  - Regla: antes de comparar contra una cifra publicada, la línea base regenerada la reproduce (paridad). Si no la reproduce, se busca la
    causa antes de leer nada nuevo.
  - Guarda: paridad antes de leer (guía); `tests/research/test_metasimu_v2.py` cubre la fricción corregida.
  - Pendiente (Nico): relanzar el HOLDOUT A5 del motor con la fricción corregida y revisar MOTOR_V2 en `EDGES_PROBABLES`. **Resuelto el 9-dic
    por K70:** evidencia invalidada, motor en PISTA a medio tamaño, forward sobre V3-C.
- **K70, una corrección documentada sin propagar a lo que dependía de ella (2026-12-08/09, MOTOR_V3C).**
  - Qué pasó: K68 (5-dic) ya decía que el motor V2/V3 se había medido sobre futuros sin ajuste de roll, y K69 dejaba «Pendiente (Nico):
    relanzar el HOLDOUT A5 del motor». Nadie lo hizo: el libro de evidencia siguió contando el 0,84 del holdout, `EDGES_PROBABLES` daba el
    motor como PROBABLE y el forward seguía la cartera V3-T. Sacando del pozo las series CME sin ajuste y las H1, el motor baja de 0,45 a 0,22
    (`motor_v3c_20261208/RESULTADO.md`). Además, ≈ 50 lectores de `*_M1_nonadj_utc.parquet` no declaraban si sus tenencias cruzan el roll.
  - Regla: un error con resultados afectados entra el mismo día a `config/errores_afectados.json` (qué directorios afecta). Mientras esté
    ahí, esos resultados no sostienen evidencia (`invalidada` en el libro), ni ejecución en `edges_probables.json`, ni el forward.
  - Regla: todo lector nuevo de `*_M1_nonadj_utc.parquet` declara en el archivo «K68: …» (intrasesión o ajusta el roll).
  - Guarda: `tests/test_errores_afectados.py` y `tests/test_k68_lectores_nonadj.py` (lista cerrada de lectores viejos sin revisar).
- **K71, lectura indirecta del M1 sin ajuste de roll (2026-12-09, PRIMAS_HOLDOUT_A6).**
  - Qué pasó: `fabrica_primas_prop.cargar_cme_d1_limpio` leía el M1 de NT8 por `m1_largo.cargar` (sin nombrar el archivo) y armaba D1 sin
    ajustar el roll para familias de varios días (Tesoros a fin de mes, donde cae el roll de ZN; metales y energía, CL rolea todos los
    meses). La guarda de K70 buscaba el nombre del archivo y no lo veía. Sensibilidad en DESC+REP: canasta 1,136 → 1,123.
  - Regla: el cargador ajusta por razón por defecto (`ajuste="ninguno"` sólo para sensibilidad).
  - Guarda: `tests/test_k68_lectores_nonadj.py` también detecta `m1_largo.cargar` (lista cerrada de 69 lectores viejos sin revisar).
- **Prácticas del 27-nov (sin K):**
  - Al tocar `FACTORES.jsonl`, regenerar `ESTADO_VIVO.md` en el mismo commit (`tools/contexto_vivo.py --write`); si no, la compuerta
    de corridas y el CI quedan en rojo.
  - Un insumo intermedio construido con código corregido después (CSV del arnés con la hora mal) se borra antes de relanzar (familia
    de K41).
  - pandas con `datetime64[us]`: para pasar a segundos usar `.dt.as_unit("s")`; `// 10**9` da valores errados.
- **K72, la guarda de K68 se podía cumplir sin ajustar nada (2026-12-09, pedido de Nico: «asegurate que no vuelva a suceder el artefacto del roll»).**
  - Qué pasó: la guarda de K70/K71 sólo pedía que la palabra «K68» apareciera en el archivo, y no veía la lectura por
    `datos_v2.load_or_build_bars_v2` ni por `m1_intradia.leer_m1nt8`: nueve lectores (FundedSync multiprop, MetaSimu V2 holdout y
    universo M1, motor V4 primas, validador de procesos) leían el continuo sin ajustar sin figurar en ningún lado. Además, nada impedía
    registrar una corrida nueva cuyo corredor fuera uno de los lectores viejos sin revisar.
  - Regla: todo lector declara `K68: ajusta|intrasesión|excluye|delega — motivo`. «ajusta» exige la llamada a `roll_nt8` / `ajuste_roll` /
    `barras_futuro` en el mismo archivo. «delega» sólo vale para las bibliotecas (`datos_v2`, `m1_intradia`), cuyos consumidores se buscan
    y declaran lo suyo.
  - Guarda: `tests/test_k68_lectores_nonadj.py` (declaración estricta, lectura indirecta, lista cerrada de 74 que no crece y se vacía
    cuando un lector se revisa) y `preflight.errores_k68_preregistro`, que hace fallar `validar_preregistro` (y por lo tanto
    `registro_global.py preregistrado`) si el pre-registro nombra un lector sin revisar. Los 55 pre-registros anteriores quedan en la lista
    cerrada `config/preregistros_sin_k68.json`.
- **K74, cambios medidos sobre operaciones con el minuto corrido o la salida mal fechada (2026-12-28, pedido de Nico: «asegurate que la corrección de los errores que cometés se estandarice para que no se puedan volver a cometer»).**
  Una confirmación de entrada en RUPTURA_PREVIA parecía ganar con t 4,4 en años independientes; era un minuto corrido que salteaba las pérdidas del primer minuto. Con el minuto bien, en el año que no eligió resta 5 rangos.
  Guarda (código): `edgelab.sdk.variantes.preparar` rechaza la tabla si la vela de entrada no abre en el precio de entrada, si el precio de salida no existe en su vela o si hay años sellados; `ubicar_salida` encuentra el minuto real;
  `prueba_neutra` corre el cambio en doce mercados al azar, donde nadie puede ganar: si gana, mira el futuro. `tests/test_variantes.py` reproduce los errores y no deja entrar estudios nuevos que recorran velas por su cuenta.
  Regla: un resultado que sorprende para bien pasa por la prueba neutra antes de contarse.

- **Ranking móvil con huecos (2026-11-18).** `rolling(250).apply` devolvía NaN las 250 sesiones siguientes a cada sesión sin barras
  nocturnas: la mitad de algunos años quedaba sin estado. **Arreglo:** el ranking se calcula sobre las sesiones con dato.
- **Contraste pareado con 0 al no entrar (2026-11-18).** En una capa de entrada que a veces no entra, el valor de «no entrar» es 0 y
  no paga fricción: el contraste neto favorece siempre a la configuración que menos entra, incluso con gatillos al azar (AZAR dio
  +0,2 a +1,5 R «neto»). **Práctica:** decidir con el R absoluto de cada configuración por gatillo (bruto y neto) y con el placebo de
  la misma espera, no con la diferencia neta contra la entrada inmediata.
- **Commits con rutas explícitas (2026-11-18).** Un `git add -A docs` metió en el commit del «atrás» resultados de otras campañas.
  **Práctica:** agregar las rutas de la campaña, y revisar `git show --stat` antes de pushear.
- **Guía (no se puede impedir en código):** confirmar en réplica → holdout A5 → instrumentos no usados antes que pedir forward; neto
  con mini y micro; ninguna canasta de prop firm con un subgrupo sin confirmar. Tabla completa: `LEER_ANTES_DE_CADA_CORRIDA.md` §6.
- **K39, unidad monetaria.** Multiplicador del contrato que se opera de verdad (MNQ ×2, no ×20): un error ×10 cambia cualquier lectura de
  drawdown y de tamaño.

## D. Lo que el agente del Debian tiene que vigilar siempre (checklist por ciclo)
1. `tools/autopilot_protect.py check` → OK.
2. Ninguna campaña en CORRIENDO hace más de 14 h sin kernel vivo.
3. Ninguna familia se cierra como refutada sin veredicto REFUTADA (E1–E3); revisar los MEDIDO nuevos.
4. Antes de un acta: potencia planeada ≥ 0,8 (E8) y nivel de LORD++ de la familia (E9).
5. Al tocar `edgelab/`: `python tools/reconstruir_kernels.py` (O6) y tests verdes antes de commitear.
6. Antes de construir algo: `tools/existente.py buscar` (C1) y docstring del módulo (C2).
7. Ningún resultado post-hoc presentado como confirmación (E6).
8. Cambios de regla: frenar antes las campañas afectadas (E10) y consultar a Nico si es semántica de validación.
9. Antes de proponer: leer `factores_con_ventaja` del núcleo (K1–K3); toda campaña cerrada deja su entrada en el registro.
10. Kernel en `error`: bajar `ERROR_KERNEL.txt` (O17).
11. Antes de una corrida con retornos: lista K4–K9 (E0 previo, fricción en R ≤ 0,08, reloj en segundos, test de prefijo, sesión CME, ajustes visuales declarados).
12. Antes de una indagación por rasgos o estratos: lista K10–K18 (cortes con empates, réplica con la misma función, pre-registro frase
    por frase contra el código, horario desde la apertura, NaN para «no aplica», un caso a mano por rasgo, regla de selección sobre
    ruido puro = 0, `traer` con código vigente, costos contra `costos.py`).
13. Antes de mejorar, abrir un holdout o mandar al forward cualquier regla (también de afuera o ad hoc): `tools/potencia_previa.py`
    (K27–K32): `antecedentes.py` → `potencia_previa.py` → pre-registro → commit → `registro_global.py preregistrado` → correr. Una regla
    que tarda más de 60 meses en decidir (poca información por mes) no se abre: se le sube la frecuencia o queda como pista.
