# CURRENT — estado vivo

**Fecha:** 2027-01-01
**Estado:** VIGENTE (L0, se actualiza en cada cambio de estado)  
**Corte:** 2027-01-01

[Tanda 45](research/petroleo_45/EXPLORACION.md) · [Sanidad](SANIDAD_DATOS.md) · [Relevo](RELEVO.md). CL temprano y USDJPY Tokio en seguimiento. No volver a abrir M2.

[Tanda 44](research/recuperacion_20261231/EXPLORACION.md) · ORB mejora a 252 ruedas pero queda frágil en estrés. De 42 rupturas sólo dos sostienen neto en ATR en ambos períodos con M1. El yen falla en las fechas comunes tras excluir posibles empalmes. Investigar el calendario del crudo.

[Tanda 43](research/memoria_20261231/EXPLORACION.md) · [Inventario de efectos parciales](research/PARCIALES.csv). Oro suma en días negativos del resto. ORB concentra riesgo. El pago variable y los faltantes pueden borrar la ventaja del yen. Sólo seguimiento en papel.

**Tanda 42.** Se registraron las pruebas y controles de ambas tandas en `docs/research/patas_y_binarias_20261231/REGISTRO42.csv`. La base 37 con oro original excede cuatro contratos. La salida a las 15:54 NY conserva el aporte del oro junto a ORB en ambas bases. Sólo seguimiento en papel. El yen a cinco minutos sigue condicionado al pago y la demora efectivos. Ver `docs/research/patas_y_binarias_20261231/EXPLORACION42.md`.

**Tanda 41.** El oro tras el cierre de Shanghái suma al swing en DESC con correlación diaria cercana a cero. El tamaño original sigue sin retiros positivos simulados a 90 ruedas. Estudio aparte de USD/JPY a plazo fijo y protocolo de comparación en demo en `docs/research/patas_y_binarias_20261231/EXPLORACION.md`.

**Rama de evidencia unificada (2026-12-31).** En DESC, agregar ORB a Espera38 y ruptura previa subió el neto y también la caída máxima. A 90 sesiones, todas las escalas ensayadas dieron caja media negativa bajo estrés. Se mantiene en investigación, sin comprar evaluación ni abrir REP o HOLDOUT para esta combinación. Ver `docs/research/regimen_nocturno_20261230/SWING40.md`.

El control de índices restaura sólo las salidas declaradas y los archivos de instrucciones espejados. Evitar editar esas mismas salidas mientras corre. Con la carpeta local `runs/`, el catálogo y el control de copias reutilizan análisis por contenido. Sin ella vuelven a calcularlos. El sellado automático sólo construye el grafo si hay resultados nuevos.

**Último cambio de estado (2026-12-26):** siguen 0 edges promovidos. La sorpresa de los datos económicos se absorbe en 5 minutos (`docs/research/sorpresa_fundamental_20261226/EXPLORACION.md`). La zona LuxImb con dos campanas de volumen no paga el costo en 16 mercados (`docs/research/lux_campanas_20261226/EXPLORACION.md`). El yen quedó congelado con feriados de Japón y stop (+0,092, `docs/research/yen_mejorar_20261226/EXPLORACION.md`) y en REP sumó sin concluir (+0,131 R, p 0,12; `docs/research/yen_pago_rep_20261226/RESULTADO.md`); el hueco rechazado estaba inflado y las formas nuevas del VIX no dejan regla (`docs/research/vix_formas_20261226/EXPLORACION.md`). La regla del yen se midió en el 6J real: +0,084 neto (t 3,3), pista (`docs/research/yen_6j_real_20261226/EXPLORACION.md`); de paso se corrigió el cambio de contrato de 6J y NKD, que no se detectaba. Se corrigió el motor de fichas: usa todo el historial como pasado y no elige operaciones por cuándo salieron; IBS_US2 baja en DESC de +0,172 a +0,061 y su confirmación queda en duda (`docs/incidents/HISTORIAL_CORTADO_SOLO_DESC_2026-12-26.md`). Se leyeron HOLDOUT y REP una vez, para la ruptura previa del Nasdaq: a favor en HOLDOUT, sin concluir en REP, floja desde 2025; no está confirmada. También HOLDOUT para el ORB del Nasdaq con contexto: a favor y LORD++ rechaza, casi nada desde 2025 fuera de DESC. Y PÁNICO, REP y HOLDOUT juntos: no concluye. La canasta de 15 pistas que operan poco, REP y HOLDOUT juntos: suma 4,75 % por año a 10 % de desvío, p 0,07, no concluye; correlación media 0,05 (`docs/research/canasta_total_rep_holdout_20261226/RESULTADO.md`). La ruptura del Nasdaq con contexto es una meseta desde 2020 en DESC (+0,046 R neto, 56 variantes, `docs/research/miedo_y_meseta_20261225/EXPLORACION.md`); el VIX alto pasa a ser un filtro del SDK y las reversiones pagan más con él. Canasta propia auditada (`docs/research/auditoria_canasta_propia_20261225/EXPLORACION.md`) e ideas web medidas sin ventaja nueva (`docs/research/ideas_web_medidas_20261225/EXPLORACION.md`). Ronda de 14 búsquedas: contra ayer con volumen extremo en índices no se confirmó en DAX, FTSE y Nikkei; petróleo y gas al revés de ayer queda como pista débil (`docs/research/ronda_volatilidad_20261226/EXPLORACION.md`). Todo es pista de DESC, sin dinero.
**Anterior (2026-12-24):** siguen 0 edges promovidos. El Núcleo 3P emite su boleta con precios de hoy, en papel (`tools/boleta_diaria_nucleo3p.py`, registro en `docs/forward/PAPEL_NUCLEO3P.jsonl`), con el permiso acotado de `docs/incidents/AMENDMENT_BOLETA-VIVA_2026-12-24.md`. El resto del tramo sellado sigue cerrado.
**Anterior (2026-12-20):** siguen 0 edges promovidos. Higiene y gobernanza Fase 1: hook `PreToolUse` (`tools/hook_guard_agente.py`), índice FTS5 local (`edgelab/research/research_index.py`), SDK/CLI sincronizados (`edgelab/sdk/__init__.py`, `edgelab/cli_workflow.py`), paridad de esquemas `schemas/edge_brain/`, CI deduplicado (`.github/workflows/cpu-runtime.yml`) y declaraciones `K68: excluye` en referencias sin PnL.
**Anterior (2026-12-17):** siguen 0 edges promovidos. Taker cripto auditado y en peso 0; FTMO swing no apta; tres intentos de fuente
intradía independiente del IBS sin nada operable (yen en días de pago, gas tras inventarios, valor relativo). Spread medido de ZN, ZB, CL, NG, HG y
SI. EdgeLab suma `movimiento` (costo contra movimiento antes de gastar pruebas) y `edgelab.sdk.regla_fija` (mide, decide y guarda).
**Anterior (2026-12-15):** CI reparado; XS_TAKER_FLOW_7D_DB pasa a pista con peso 0; todo IBS comparte un tope de riesgo
del 1 %; el IBS en ETF le gana al control de exposición pero exige operar al cierre (`docs/research/ibs_ejecucion_real_20261215/RESULTADO.md`);
mapa de canastas por prop en `docs/research/PROPS_ALTERNATIVAS_20261215.md`. Siguen 0 edges promovidos.
**Anterior (2026-12-11):** plan de Nico en `docs/research/HANDOFF_PLAN_NICO_20261211.md`: búsqueda a ciegas congelada
(punto 1, `docs/research/tasa_base_fuentes_20261211/RESULTADO.md`); grafo de integridad, pre-registro e índices por script; carteras
v2, v3 y B fuera de lo vigente por refutadas.
**Rama viva:** `foundation/f0b-compatibility-probe` (y `main`, avanzadas juntas el 2026-12-11 sin reescribir historia). Las ramas que
este archivo nombraba antes (PR #48, `claude/focused-fermat-qjt805`) son historia: ver más abajo.
**Referente:** `docs/NORTH_STAR.md` · sha256 del cuerpo `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
· enmiendas firmadas en `docs/incidents/` (HOLDOUT-A4, HOLDOUT-A5, LECTURA-A1, HOLDOUT-A6) · resumen generado en `docs/ESTADO_VIVO.md`.

## Últimos cierres (los escribe `python -m edgelab cerrar`)

<!-- cierres:inicio -->
- 2026-12-29 · NO_REPETIR · Las treinta mejores nunca abiertas no sobreviven: afuera ganan cero neto: NO_SOBREVIVEN: juntas dejan −0,0028 desvíos netos por operación en REP y HOLDOUT contra 0,1154 en DESC (p 0,5671). Con 11.746 operaciones la prueba tenía fuerza: si conservaban la mitad se veía en 96 de cada 100 casos. La vara que las había descartado acertó. (`docs/research/treinta_mejores_rep_holdout_20261229/RESULTADO.md`)
- 2026-12-29 · EN_SEGUIMIENTO · Las diez mejores que no pasaron el azar: afuera queda un tercio, no concluye: NO_CONCLUYE: juntas dejan 0,0533 desvíos netos por operación en REP y HOLDOUT, 34 % de lo que daban en DESC (0,1581). Le ganan al placebo (p 0,0299) pero no alcanzan a probar que ganan neto (p 0,0747; se pedía 0,05). (`docs/research/diez_mejores_rep_holdout_20261229/RESULTADO.md`)
- 2026-12-28 · NO_REPETIR · T y ORB_NQ acompañadas: rinden más que solas, pero mucho menos que en DESC, y las solas también ganan (no concluye): NO_CONCLUYE: en REP y HOLDOUT juntos las acompañadas dejan 0,0398 rangos netos y las solas 0,0204. La diferencia, 0,02, es 35 % de la de DESC (0,0569) y no llega al corte escrito antes (p 0,059; se pedía 0,05). No se usa para saltear operaciones. (`docs/research/acompanadas_rep_holdout_20261228/RESULTADO.md`)
- 2026-12-28 · NO_REPETIR · Con miedo, los bonos no mandan: la regla pierde en REP y HOLDOUT: EN_CONTRA: en REP y HOLDOUT juntos deja −0,0363 ATR netos por operación (t −1,006), contra 0,0882 en DESC. Ni el bruto es positivo (−0,0112). Pierde en los dos bloques y en los cuatro índices. LORD++ no rechaza. (`docs/research/bonos_miedo_rep_holdout_20261228/RESULTADO.md`)
- 2026-12-28 · PALANCA_DE_DISENO · T, R y Z juntas aguantan fuera de DESC; en una cuenta de 50K conviene T original (resultado a favor): A_FAVOR: con un micro de NQ por regla, T+R+Z deja 1.214 USD por mes en REP y HOLDOUT desde 2020 (en DESC, 1.840). Cumple el criterio escrito antes de leer. Dentro de la canasta, en una Lucid Flex 50K, T original; T con causas cuando va sola o con más colchón. (`docs/research/canasta_intradia_t_20261228/RESULTADO.md`)
- 2026-12-28 · PALANCA_DE_DISENO · T con siete causas o más: esos días rinden más del doble que el resto también fuera de DESC (resultado a favor): A_FAVOR: en REP y HOLDOUT juntos desde 2018, las operaciones de T con siete causas o más dejan 0,0679 rangos netos (en DESC, 0,0755) contra 0,0287 de las demás. Cumple el criterio escrito antes de leer; la diferencia sola es moderada (p 0,062). (`docs/research/t_siete_causas_20261228/RESULTADO.md`)
- 2026-12-27 · NO_REPETIR · Miedo caro con gigantes en corto desde 2019: gana algo, pero no concluye y el tercer factor casi no agrega: NO_CONCLUYE: en REP y HOLDOUT juntos, desde febrero de 2019, deja 125,82 USD netos por día con un micro en cada índice (en DESC eran 319,52), sin seguridad (t 0,81), y le gana a los demás días de miedo por sólo 46,94. (`docs/research/miedo_gigantes_rep_holdout_20261227/RESULTADO.md`)
- 2026-12-27 · NO_REPETIR · Avisos nocturnos juntos: fuera de DESC un solo aviso gana igual que dos o más: EN_CONTRA: en REP y HOLDOUT juntos el contrato rinde 0,0371 ATR con dos avisos o más y 0,0428 con uno; la diferencia es −0,0057 (en DESC era 0,139). Saltear las noches de un aviso no se sostiene. (`docs/research/avisos_nocturnos_rep_holdout_20261227/RESULTADO.md`)
<!-- cierres:fin -->

## Estado al 2026-12-11 (leer primero)

- **0 edges promovidos.** Lo que está en papel o forward, con nivel y tamaño: `docs/cartera/EDGES_PROBABLES.md`.
- **Enmiendas vigentes:** HOLDOUT-A4 (frontera única 2026-10-01), HOLDOUT-A5 (intercalado 7 DESC / 2 REP / 3 HOLDOUT), LECTURA-A1
  (firmada el 8-dic: «¿gana?» y «¿de dónde?», líneas `Pregunta 1:` y `Pregunta 2:` obligatorias en el pre-registro) y HOLDOUT-A6
  (firmada el 9-dic: relectura por integridad, lectura informativa sin potencia, apertura combinada).
- **Errores con resultados afectados:** K66 (financiación de ETF, remedido en `docs/research/k66_remedicion_20261130`), K68 (roll de
  NT8), K69 (caché de USDJPY), K70 (corrección sin propagar), K71 (lectura indirecta sin roll) y K72 (guarda estricta del roll). El
  registro legible por código es `config/errores_afectados.json`; los RESULTADO afectados llevan su aviso
  (`python tools/grafo_integridad.py avisos`).
- **Grafo de integridad** (`tools/grafo_integridad.py`): qué código y qué datos usó cada resultado, sellos por hash en
  `config/integridad/sellos.json` y qué alcanza una corrección. Candidatas que el registro todavía no decide: ver
  `docs/research/integridad_grafo_20261211/PROPAGACION.md`.
- **Índices y pre-registro por script:** una sola lista de generadores (`config/indices.json`, `python tools/indices.py --write`,
  también la usa `tools/cierre.py`); `python tools/preregistro.py nuevo <spec.json>` arma el pre-registro y lo valida.
- **Retiradas:** carteras v2 (forward −18,3 R), v3 (forward −25,1 R) y B (decisión del 11-dic, punto 7).
  La revisión de T corrigió la afirmación de ausencia de señal bruta previa a 2020, sin demostrar ventaja neta.
  Ver `docs/cartera/IDENTIDAD_TRZ.md`. No equiparar B, la canasta con Z-banda e INTRA8.
- **Borrador de doctrina única:** `docs/DOCTRINA_UNICA_BORRADOR_20261211.md` (North Star + enmiendas en un texto); no reemplaza nada
  hasta que Nico decida.

## Historia de ramas (hasta el 2026-09-26)

**Rama del PR #48 (head real, la que ve GitHub):** `feat/unified-nt8-viewer-20260920`.
**Rama de trabajo local (se empuja como fast-forward sobre la de arriba):** `feat/unified-viewer-canonical-20260921`.
Hallazgo de auditoría 2026-09-21: esta sección llamaba "rama viva" solo a la de trabajo local, sin nombrar cuál es
el head real que ve el PR — confuso para cualquiera que solo tenga acceso al repo remoto. Corregido acá.  
**Traspaso de la sesión en la nube del 26/09 (TBZX-R3, IVC, IVC-L; rama `claude/focused-fermat-qjt805`, PR #59):** `docs/research/HANDOFF_2026-09-26_SESION_NUBE.md`.
El hash `ed4293b5…a5f8` que este encabezado citaba era el del North Star antes de las enmiendas de noviembre y diciembre.

Anterior (2026-12-08): U1-CRUZADO en su holdout extendido 1-oct a 3-dic: 79 ops, +16,4 pts/op, p 0,016, e-proceso SIN_DECIDIR (forward
con tamaño mínimo). Combo cripto 1D+4H CONFIRMA en HOLDOUT A5 (Sharpe 1,47; 50 meses limpios p 2,5e-5).

Anterior (2026-12-06): NQ_LARGOS_APERTURA (HOLDOUT A5 NO_CONCLUYENTE; SOM_L es exposición, FRANKLIN_L conserva exceso +0,11), EOD_MOM_M1 (REFUTADA neto por fricción) y exports EURUSD 21/21 de MOTOR_BUILDER (lectura REP pendiente de USDJPY/XAUUSD y de la decisión sobre los nulos `b1..b5`).

## Estado al 2026-12-04 (leer primero)

- **0 edges promovidos.**
- **Fábrica SQX:** la sesión local completó la tanda T4 (12/12), sumó T5 (USDJPY/ES), el Builder V2 con sus nulos y un selector V3
  «antidelución» (`fabrica_sqx_20261130/SELECCION_V3.json`, `VIVO.md`). Es exploratorio: la lectura REP única sigue sin hacerse.
- **Mini-Builder v2 (Antigravity):** 0/6.930 contra un placebo que conserva la tendencia de NQ. Desde ahora, más de 30 hipótesis sólo da
  diagnóstico (`MAX_HIPOTESIS` en `run_kaggle_mini_builder.py`).
- **NYO_RUPTURA** (`nyo_ruptura_20261203/RESULTADO.md`): la ruptura comprada en la apertura de Nueva York informa en ES y YM (+0,10 y
  +0,13 R contra comprar sin ruptura, pasa BH) pero el neto por operación es ≈ 0. Pista para usar como filtro, no regla sola.
- **Builder V2** (`builder_v2_validacion_20261203/RESULTADO.md`): 0/14 mecanismos pasan en 2012–2026 DESC (mejor p 0,15); 13/14 con
  Sharpe neto chico y positivo (mediana +0,16) y mejores que el nulo. NO_CONCLUYENTE: el Sharpe 0,8 de 2009–2011 era sobre todo selección.
- **MetaSimu V3:** a forward en la foto mensual, sin tamaño.

## Estado al 2026-12-01

- **0 edges promovidos.**
- **Fábrica SQX v2** (`docs/research/fabrica_sqx_20261130/`, PR #203): catálogo de 71 familias y 440 estrategias. La prueba principal usa
  sólo las 302 nuevas, con selección en DESC y la canasta leída una vez en REP; 423 pruebas contadas. La sesión local corre en SQX las
  familias de motor SQX (piloto F01 hecho; F02/F19 con paridad entre futuros y CFD).
- **C2_VZ:** la ventaja es nocturna. La versión intradía no sirve; la de sesión CME (18:00 → 09:30) apunta bien en REP sin potencia
  (`c2vz_intradia_20261130/RESULTADO.md`).
- **Paridad FundedSync:** R, E, C y S coinciden operación por operación con el producto. Z, O y F del producto siguen la hora de la PC:
  NT8 tiene que estar en hora de Chicago (`paridad_imagen_vendedor_20261130/RESULTADO.md` §6).

## Estado al 2026-11-30

- **0 edges promovidos.**
- **EdgeLabCartera en NT8: NO usar en cuenta real todavía.** En el Strategy Analyzer RQ5, T y Z casi no operan (salidas trabadas
  esperando la cancelación de su stop/objetivo). Corregidos el bucle de órdenes (13 GB) y las referencias viejas; agregado un vigilante
  (`DESTRABE`/`DESCUADRE`) para ubicar la causa en la próxima corrida. Estado: `docs/research/cartera_nt8_20261125/RESULTADO.md` §7.
  2026-12-11: refuerzo de salidas (fills sin aviso, órdenes muertas sin aviso, avisos `ESPERA`) y pasos de demo en el §10; falta la corrida
  en NT8 en la PC de Nico.
  Las estrategias NT8 (EdgeLabCartera, FundedSync, candidatas y las 15 instaladas en el NT8 de Nico) ya están en `foundation`.
- **StrategyQuant X conectado por MCP** (`localhost:8080/mcp`, 72 herramientas); datos Dukascopy actualizados y nuevos (RTY, CL, ZB, NG,
  SI, HG); costos de Lucid y NG/QG estimados. Fábrica SQX: rama `claude/vibrant-clarke-s9z6e2` (PR #203), informe `SQX_LOCAL_20261130.md` en `docs/infra` de esa rama
  (auditoría: zonas horarias mezcladas EST+07/UTC, RTY y ZB desde 2019, CFD vs futuro, ZN sin datos).

## Estado al 2026-11-27

- **Handoff auditable de la sesión:** `docs/research/HANDOFF_2026-11-27_CANASTA_EDGE_AUDITORIA.md`; canasta amplia en `docs/research/canasta_amplia_20261127/`.

- **Auditoría de cartera de Antigravity** (`docs/research/auditoria_cartera_20261126/`, EF2 sin pre-registro, 169 pruebas contadas
  después) y su revisión (`REVISION_CLAUDE.md`): a igual riesgo la regla de cartera del 26-nov empata en Sharpe y baja la caída ≈ 35 % (corregido en la segunda revisión); F/C/O no tienen
  motor NT8; las variantes FundedSync con stop ATR leyeron el HOLDOUT A5 (sólo se confirman en terminal y forward); cripto Binance es
  la pista más decorrelacionada (+0,02) y todavía sin evidencia. Orden propuesto: preset NT8 sin F/C/O con tamaño por cuenta → cripto
  pre-registrado → tendencia no-equity como hipótesis única.
- **Frentes ejecutados el 2026-11-27** (`preset_diversificada_20261127`, `cripto_pit_20261127`, `tendencia_no_equity_20261127`):
  - el arnés NT8 tenía el reloj en UTC en Linux (`ResolveTz`, corregido); la cartera de 10 empareja ≥ 98,8 % con NT8;
  - en LucidFlex sumar N y SOMEOD baja la P(cobrar) (1 micro mínimo suma riesgo): sigue Intradía 8;
  - cripto con universo punto en el tiempo y deslizamiento: REP negativa, no se abre el holdout;
  - TSMOM no-equity: DESC t 0,96, sin evidencia.
- **Revisión «demasiado estricto»** (pedida por Nico, 2026-11-27):
  - los stops ATR de FundedSync vienen de una campaña pre-registrada, no del holdout;
  - el barrido de Kaggle tiene persistencia (p 0,014), pero sin potencia;
  - en cuentas prop, por ventaja/mes, la cartera de 10 iguala o supera a la de 8 en la 150K, y más tamaño rinde más por mes (decide Nico;
    composiciones NT8 en `preset_diversificada_20261127/RESULTADO.md` §5);
  - cripto: confirmado que era selección de monedas.
- **DLL intradía (2026-11-27):**
  - el simulador de cuentas aplicaba el límite diario al cierre; Lucid liquida al tocarlo, y ahora se usa el mínimo intradía real;
  - el tamaño grande estaba inflado 35–40 %;
  - en la 150K, 2 micros por estrategia es el punto robusto (+$222 a +$229 por mes, P 0,11 a 0,15);
  - 25K y 50K no tienen plan sensato (`preset_diversificada_20261127/RESULTADO.md` §6).
- **Segunda revisión «demasiado estricto» (2026-11-27):**
  - el DLL intradía usaba sólo la cota pesimista: 2 micros sigue estable en las dos cotas, y 4 micros con 8 estrategias rinde entre +$213
    y +$309 por mes;
  - a igual riesgo, la regla de cartera baja la caída ≈ 35 % con el mismo Sharpe.

## Estado al 2026-11-25

- **0 edges promovidos.** Estado de producción: `docs/ESTADO_PRODUCCION.md` (cuentas en `config/cuentas_activas.json`).
- **Una estrategia NT8 para varias** (`nt8/strategies/EdgeLabCartera.cs`, presets Intradía / Interdía / Rescate25K): órdenes reales por
  estrategia (entrada, stop/objetivo OCO); el adaptador viejo entraba una vela tarde y tenía stops virtuales. Paridad 98–100 % con las
  corridas NT8 individuales (`tools/nt8_cartera_paridad.py`). Informe: `docs/research/cartera_nt8_20261125/RESULTADO.md`.
- **Cuentas fondeadas**: la cartera intradía de 8 (1 micro c/u) sólo tiene sentido en una LucidFlex 150K (P cobro 0,25 contraída / 0,50
  desarrollo); gestión simple (1/N, sin escalado ni freno); el multiactivo de índices y oro no diversifica; C2_VZ es el único
  estabilizador (mantiene de noche). Rescate de la 25K: T en 1 MNQ (≈ 14 %).
- **Caída de 2026**: es del precio, no del sizing (`docs/research/caida_2026_20261125/`); ni estabilizadoras (EXP-7) ni filtro de estado
  de la apertura (EXP-8) la arreglan; inverso-volatilidad baja el drawdown.
- Noticias: veto ±2 min (FOMC ±5) en Python y NT8, calendario 2008–2026 verificado contra el precio.

## Estado al 2026-11-21

- **0 edges promovidos.** Handoff: `docs/research/HANDOFF_2026-11-20_FILTROS_HOLDOUTS_CANASTA_NT8.md`. Índice de candidatas:
  `docs/cartera/ESTRATEGIAS_CANDIDATAS.md`.
- **Traducción de FundedSync corregida** (Antigravity, commit `7965e7fb`; `docs/research/fundedsyncstack_20261115/AUDITORIA_PARIDAD_IL_20261120.md`).
  La re-medición (`docs/research/remedicion_fs_il_20261121/RESULTADO.md`) deja T, R y Z idénticas, A20 casi igual (t 2,77) y V como nueva
  candidata (t 2,87 desde 2022).
- **Mejor canasta medida:** T + R + Z-banda + RQ5 NQ (t 5,17, caída −23 R). A20 no cubre.
- **NT8:** `EdgeLabRQ5.cs` y `EdgeLabCanasta.cs`, con la paridad pendiente en la máquina de Nico.
- **Curvas del vendedor:** en W, Q y A1 son brutas; con la fricción de una cuenta prop no tienen ventaja (`docs/research/verif_vendedor_20261120/`).

## Estado al 2026-11-19

- **0 edges promovidos.** Única candidata con vigilancia forward pre-registrada: **canasta T + R en NQ** (T de FundedSync; R AtrPhase con
  stop 0,25 × ATR20), ambas REGIMEN_ROBUSTO (`docs/research/regimen_forward_20261119/`). En LucidFlex: +$440/cuenta y +$143/mes con la media
  contraída a la mitad (`docs/research/propfirm_lucidflex_20261117/SENALES_ESTABLES_LUCID_20261118.md` §4).
- Informe de la noche: `docs/research/REPORTE_NOCTURNO_20261119.md`; re-indagación por época de Z y de las pistas sin evidencia:
  `docs/research/RE_INDAGACION_PISTAS_20261119.md`; tablero: `docs/research/FRENTES_ABIERTOS_20261119.md`.
- Cerrados: Carril 2 (no operable en Lucid: sin overnight), EXTERNAS-28, FLUJOS-MACRO, RoboQuant, Option Alpha, ESTRUCTURALES. Guardas
  nuevas K50–K54 (K54: insumo externo ausente en el kernel de ticks).
- **PICOS-DEFENDIDOS lanzada el 19-nov (NQ y ES, conductor local)** — auditoría posterior: `docs/research/agente/AUDITORIA_PICOS_DEFENDIDOS_20261119.md` recomienda detenerla y medir la versión A5 (`docs/research/picos_defendidos_a5_20261119/`); decide Nico. (PR #200): un nivel de picos al que el precio se acerca sin tomarlo y
  del que se vuelve a alejar, ¿se toma después?
  - Pre-registro: `docs/research/agente/PICOS_DEFENDIDOS_20261119.md`.
  - Módulo: `edgelab/research/agente/picos_defendidos.py`.
  - Campañas NQ/ES activas, 207.360 celdas por canal, en R.
  - Linaje: padre DOBLE_RETROCESO.
  - IPC-NIVEL (nivel visitado resiste más que un pivote suelto) queda citado como evidencia en contra.
- **Picos robustos M1** (target-free): puntaje de pares y grupos de picos con 6 variantes y capa ⛰ del visor, para elegir mirando
  en ene–mar 2026.
  - Diseño: `docs/research/picos_robustos_20261119/DISENO.md`.
  - Módulo: `edgelab/research/picos_robustos.py`.
- **2026-11-18:** 28 estrategias externas traducidas al analizador y catálogo maestro de lógicas de bots.
- **2026-11-11:** LUXIMB-AMARILLA. El holdout dio +0,086 R con objetivo al 50 % (n 11) y en contra con objetivo al 75 %; R3 lanzada.

## Estado al 2026-11-10

- **HFT-CLUSTERS-INFO reemplaza a `U1-HFT-CLUSTERS-GRILLA`:** el dictamen (`docs/research/hft_clusters_u1_20261110/DICTAMEN_ABOGADO_20261110.md`) frenó la grilla de 20.736 celdas (selección en grilla grande, 0,13–0,77 R de fricción por operación, fugas chicas de alineación). En su lugar: E0 sin retornos en NQ, ES, YM y GC y UNA hipótesis de información contra placebo (`PREREGISTRO_E0_E_INFORMACION.md`, `edgelab/research/hft_clusters_info.py`, `tools/hft_clusters_info.py`). Errores asentados como K4–K9 en `ERRORES_Y_GUARDAS` (núcleo de todos los roles) y en la consigna del revisor.
- **Debian sin pasos manuales al actualizar:** el bloque `modelos` del servidor se ignora (fuente `config/autopilot/AGENTES.json`), respaldo automático de modelo y autoprueba tras cada sincronización (`deploy/debian/LEEME.md`).
- **Índice único de familias:** `docs/research/FAMILIAS.md` (generado).

## Estado al 2026-11-09

- **Agente del Debian (una sola definición y contexto completo):** toda la asignación de modelos y roles vive en `config/autopilot/AGENTES.json` (con `docs/autopilot/AGENTES.md` generado automáticamente); presupuesto de contexto ampliado a 160 KB con núcleo íntegro pasado por entrada estándar (`edgelab/autopilot/agentes.py`).
- **Indicador HFT NQ/MNQ en NT8 (`nt8/user_indicators/HFTZonesNQRangosPctV2.cs` y `nt8/user_indicators/HFTZonesNQRangosPct.cs`):** versión V2 100 % causal (sin look-ahead: zonas, clusters y expansiones se dibujan desde su barra de detección), renderizado nativo SharpDX sin corte de scrollback histórico y detección normalizada por volatilidad de eventos infrecuentes (clusters HFT y expansiones sin HFT).
- **Consolidación de ramas remotas (`docs/RAMAS_20261109.md`):** borradas las 26 ramas integradas, archivadas con etiqueta y borradas las 2 ramas viejas, e integrados los artefactos únicos de las 6 ramas recientes. **Edges promovidos: 0.**

## Estado al 2026-11-07

- **Régimen:** la racha reciente no le gana a la calidad estática (H-REG-1). Canasta estática PREAPERTURA-ES/NQ recalculada contra
  ticks (idéntica); su holdout da +0,12 / +0,07 R/op, EN CURSO (`regimen_corto_20261106_recomputo/`). Motor de régimen offline con
  cubos (`edgelab/research/regimen_offline.py`, `tools/cubos_regimen.py`), con 4 definiciones corregidas juntas; cubos en curso.
- **Embudo en velas de N ticks** (`ticks_por_barra`). **ESPEJO-MACRO-10T** en descubrimiento (4 activos): el detector original de
  foundation miraba el futuro y se corrigió. **ESPEJO-PICOS** construido, sin lanzar.
- **Agente del Debian:** directiva 9 y `docs/research/GUIA_REGIMEN_PARA_AGENTE_20261107.md` (régimen y lectura de corridas).
  **Edges promovidos: 0.**

## Estado al 2026-11-05

- **Paridad NT8 de CVGAP-ES-C** (port nativo `nt8/strategies/EdgeLabCvgapESC.cs` v1.1): 27 de 29 señales de Python en el mismo minuto con
  niveles exactos; 26 operaciones emparejadas con la misma entrada y el P&L igual (±1 pt) en 24. Faltan los disparos extra de NT8 y la
  fricción real (Market Replay). Ver `docs/research/nt8_replay/CVGAP-ES-C/PARIDAD_SENAL_V1.md`.
- **Atlas de contexto en bruto y en neto** (212 corridas): los efectos «confirmados» por la rama de Gemini (ATR y volumen relativos, NY
  9:30–12, stop S3, imán) son **fricción en R**. Sólo `veto_huida` en continuación sobrevive en bruto. Ver
  `docs/research/programa_r_20261103/contexto_bruto_neto/RESULTADO_BRUTO_NETO.md`.
- **CVGAP-2** (8 activos): sin edge. **Piso de riesgo frente a la fricción**: refutado según el pre-registro (u = 0,10 queda para validar
  desde noviembre). **DOBLE-RETROCESO**: sin candidatas; holdout forzado −0,30R.
- Todas las operaciones se ejecutan en futuros: el CFD es sólo fuente de señal. **Edges promovidos: 0.**

## Estado de revisión al 2026-11-03

- Nico aprobó cola t con n−1 para el tamiz FDR; implementación local todavía no integrada por una prueba estadística que falla. No se relajó el umbral. Preflight de U1-6E-CONFIRMA agotó 240 s sin conclusión; no se relanzó. Ver `docs/DECISIONES_20261103_COLA_T_FDR.md` y `docs/research/AVANCES_Y_RELANZAMIENTOS_20261103.md`.
- Las 12 familias de Gemini se revisaron pero siguen sin integrar ni activar: noticias, relojes, costos y solapamientos pendientes. Ver `docs/research/REVISION_GEMINI_12_FAMILIAS_20261103.md`.
- Mapa de objetivos en zonas y diseño de intento fallido A/B, incluida U1-CRUZADO: `docs/research/MAPA_OBJETIVOS_ZONAS_INTENTO_FALLIDO_20261103.md`. Sin nuevos outcomes ni apertura del holdout.
- Debian figuraba pausado en el último control de la sesión previa; verificar antes de asumir que el seguimiento en papel está corriendo.

## Estado al 2026-11-02 (leer primero)

- **Cartera viva en Kaggle** (SV1 sin datos locales): 4 canastas NQ en papel desde 2026-11-02, más U1-CRUZADO en papel (etapa
  `OPERAR`, paridad verificada). Seguimiento y promoción a REAL **por canasta** (`edgelab/cartera/canasta.py`, decisión de Nico).
  Logger de NT8 y subida al sellado: `docs/infra/LOGGER_NT8_DIARIO.md` (exportación por lotes; sellado con sesiones hasta 2026-10-30).
- **U1-CRUZADO, holdout completo (1→30 oct)**: 18 operaciones, +25,8 pts netos por operación, e-proceso 1,15 contra un umbral de 91,4,
  **NO_CONCLUYENTE**. Acta: `docs/research/areas_expansion_20261022/u1/ACTA_HOLDOUT_COMPLETO_U1_CRUZADO_20261102.md`.
- **MODELO-ASIA**: medido en tres lecturas de "puntos". Sin candidatas en el CFD; en NQ queda `PISTAS_VIVAS` (`SIN_POTENCIA`).
- Las 12 campañas en CONTEO quedaron apagadas (`DECISION_CONTEO_20261101.md`). **Edges promovidos: 0.**

## Estado al 2026-10-31

- **Plan del paquete del 31-oct implementado y lanzado** (`docs/research/paquete_20261031/PLAN_PAQUETE_20261031.md`, PR #172):
  salida por tiempo de parada (τ) en el simulador; familias chicas pre-registradas TAU-TENDENCIA (NQ/ES/GC), EOD-MOM (ES/NQ/YM),
  RANGO-ASIA0100 (NQ/ES/GC), RANGO-PREAPERTURA (NQ/ES/YM) y KALMAN-FADE (NQ/ES/GC): 15 campañas en DESC, conductor `local` (sesión
  en la nube), estado en `docs/research/paquete_20261031/embudo/`. Variante τ de las 10 reglas con acta en su propio instrumento:
  10 kernels ANALIZAR_REGLA sobre DESC (`tools/variante_tau_actas.py`).
- **ASIA-NQ**: prueba forward de las 20 pistas pre-registrada (PR #171), desde la sesión del 2026-11-02.
- Canasta de 7: sin cambios (holdout sin abrir). **Edges promovidos: 0.**

## Estado al 2026-10-30 (leer primero)
- Revisión del agente de SV1 y de las 45 campañas de la nube: `docs/research/REVISION_SV1_20261030.md`. 0 confirmadas; dos conductores
  movieron las mismas campañas el 28-29/10 (la nube después del traspaso a SV1): SV1 queda pausado hasta reconciliar estados.
- `HOLDOUT_VENTANAS.jsonl` restaurado (27 filas append-only borradas por `de6c3ecf`). PR #155 (404 recién lanzado no bloquea), PR #156 (KALMAN-FADE).

## Estado al 2026-10-28

- **Mandato del autopilot confirmado por Nico** (`config/autopilot/mandate.json`, commit `95c06808`; protegidos OK).
- **Holdout:** frontera única desde la sesión del 2026-10-01 (30-sep 22:00 UTC); dataset sellado v2 y 8 conteos del holdout completados
  en Kaggle (commits `2cf7af67`, `c4395bc9`). El CONTEO ya no rompe con 0 disparos (O13 + PR #151).
- **Agente del Debian:** directivas vigentes en `config/autopilot/DIRECTIVAS.md` (entran en el contexto de cada rol); pedido de 8 corridas
  en paralelo repartidas entre las dos cuentas de Kaggle (`docs/research/MENSAJES_AL_AGENTE_DEBIAN.md`).
- **Pendiente de datos:** ES 12-26 y NQ 12-26 completos en el holdout sellado (export de NT8).
- **Edges promovidos: 0.**

## Estado al 2026-10-27 (leer primero)

- **Traspaso de los conductores del embudo al Debian:** los conductores locales de la sesión en la nube están frenados; ubicación de
  las 24 campañas (`config/autopilot/grillas/campanas/`), sus estados (por ejemplo `docs/research/u1_zonas_20261025/embudo/`) y las vivas en
  `docs/research/TRASPASO_CONDUCTORES_DEBIAN_20261027.md`.
- **Barridos U1 nuevos (26-oct):** rectángulos de BigTrap2 (NQ: 9 nominadas por FDR, 3 candidatas en INTEGRIDAD), grilla de racimos de
  AVZP2 36×12 (ES: 2 candidatas; YM sin N → zonas individuales, 1 candidata), confirmación cruzada EURUSD/GBPUSD (refutada), GBPUSD
  spot (refutada) y 6B (PISTAS_VIVAS), U1 en 6E futuro (refutada).
- **Analizador sobre celdas no confirmadas** (`tools/analizar_embudo.py`) y **ATRAS** en la historia no mirada 2023-01→2025-08
  (`docs/research/atras_20261026/`): EXPZ-CFD 0 a favor / 6 en contra (las mejores recientes son negativas antes de 2025: apuesta de
  régimen, la decide el holdout); ZGAP-CFD 1/4/15.
- **Costos:** spread de 6B medido (1,06 ticks; método validado contra 6E = 1,341).
- **Historia de futuros:** el AddOn de NT8 no da más ticks; queda `nt8_tools/EdgeLabTickLogger.cs` para exportar desde el Strategy Analyzer.
- **Edges promovidos: 0.**

## Estado al 2026-10-25

- **Validación (decisiones de Nico del 24-oct, aplicadas):** D1–D4 en `docs/research/revision_20261024/DECISIONES_VALIDACION_20261024.md`;
  arreglos de falsos negativos del embudo (etapa PISTAS, linaje como información para campañas nuevas, m del FDR = evaluables,
  resolución del bootstrap): `FALSOS_NEGATIVOS_EMBUDO_20261024.md`. **D5:** reuso de las sesiones 10-01..10-22 para U1-CRUZADO y
  LUXIMB_FADE_VISOR sólo con e-proceso y cotas estructurales (U1 sin tope no califica: sigue a N fijo).
- **Reutilizar antes de construir:** `tools/existente.py` (buscar / catálogo `docs/HERRAMIENTAS.md` / detector de copias);
  `tests/test_existente.py` ya cazó una copia en la grilla LUX.
- **EXPZ-NQ/CFD:** el DESC se había corrido con módulos que cambiaron después: se descartó sin mirar y se relanzó desde PREFLIGHT
  con el código vigente, conservando el linaje como compuerta.
- **Oro (pedido de Nico):** en Kaggle `oro-0530-utc-exploratorio` (05:30 UTC = reapertura de Shanghai, EF2, 64 pruebas) y
  `u1-oro-transferencia` (U1 congelada, señal XAU → operación GC, 4 pruebas). Pre-registros en `docs/research/oro_0530_20261024/` y
  `docs/research/u1_oro_20261025/`.
- **Noticias (pedido de Nico):** las operaciones no pueden estar abiertas durante noticias USD de alto impacto; calendario y filtro
  en construcción (calendario USD tier 1 y filtro por intervalo de la operación; rama `claude/noticias-calendario`).
- **Kaggle:** las seis versiones de Dukascopy recortadas en la frontera del holdout están subidas (la v1 sigue en el historial;
  borrarla lo decide Nico).
- **Grilla LUX-IMB (907.200 celdas por canal):** integrada y apagada; falta el E0 con el chequeo de conteo del visor.
- **Edges promovidos: 0.**

## Estado al 2026-10-24

- **Revisión de los avances del 20 al 23-oct:** `docs/research/revision_20261024/REVISION_20261024.md`.
  - **U1-CRUZADO** es una hipótesis débil: linaje de unos 19,4 M pruebas, regla elegida por P&L entre 14 topes, OOS sobre USATECH 2023-25 negativo y holdout exploratorio n=8 NO_CONCLUYENTE. El fix 27 casi no lo cambia.
  - El **candidato de LUX-IMB** es dentro de muestra, con costos no canónicos, y su mirada al holdout va en contra.
- **Holdout:**
  - Las ventanas consumidas quedan en `docs/research/HOLDOUT_VENTANAS.jsonl`: LUXIMB 10-01→10-21 y U1/AREAS 10-01→10-22, las dos alcanzan a EXPANSION_ZONAS.
  - El embudo bloquea el ACTA si `holdout.desde` reusa sesiones consumidas o si la familia ya tiene su apertura.
  - U1 y EXPZ confirman desde el **2026-10-23**.
- **Embudo EXPZ:** DESC terminó (EXPZ-NQ con 0 nominadas por FDR; igual pasan 3 candidatas, punto que va a Nico) y las dos campañas están en INDAGA.
- **Descargador de Dukascopy:** arreglado. La causa era el límite de tasa del datafeed (429/503).
- **Auditoría de Kaggle y del embudo (24-oct):** `docs/research/auditoria_kaggle_20261024/AUDITORIA_CORRIDAS_KAGGLE_Y_EMBUDO_20261024.md`.
  - 33 corridas del 22 al 24-oct: todas completas, privadas, con código committeado y sin holdout. Faltaban 53 pruebas en el contador (ya registradas).
  - La densidad del feed de U1 es **mercado**, no feed: el CSV por día estaba en Kaggle.
  - Embudo listo para el Debian: 9 defectos corregidos y un solo conductor por campaña (`"conductor"`). Ocho decisiones van a Nico (P-96).
- **Edges promovidos: 0.**

## Estado al 2026-10-22

- **Sprint 2026-10-20..22 (LUX-IMB OG/VI, ORB 01:00 de Instagram, horarios ORB, picos EURUSD): 20 campañas, 1.535 pruebas**, ahora en el contador global (`tools/registrar_campanias_20261020.py`). Índice, veredictos y auditoría del embudo: `docs/research/AUDITORIA_EMBUDO_Y_SPRINT_20261020_22.md`.
- **Único candidato vivo:** regla LUX-IMB del visor en NQ (entrada al cierre de la confirmación, TP en el inicio de la zona, SL 1/5), congelada para holdout (`docs/research/luximb_parity_20261020/CANDIDATO_HOLDOUT_REGLA_VISOR_NQ_20261021.md`); mirada exploratoria del holdout (n = 14) en contra: 14 SL / 0 TP. ORB0100 NQ 01:00 (TP 1,5R + VWAP) positivo en 3 tramos, replicación NO_CONCLUYENTE. Todo lo demás: sin efecto.
- **Embudo:** correcto en lo estadístico pero no cubría estudios de eventos y no estaba señalizado; ritual nuevo en `CLAUDE.md` (registro global + etapa EF + medir primero la regla exacta).
- **Auditoría a fondo del embudo (22-oct):** `docs/research/auditoria_embudo_20261022/AUDITORIA_EMBUDO_A_FONDO_20261022.md`.
  - **El autopilot ya no podía descubrir:** riqueza de alfa en 0,0025, Holm a ~0,001; en la simulación confirma el 2 % de los edges reales moderados.
  - **Diseño nuevo:** tamiz FDR + réplica LORD++ + económico + potencia del holdout (`edgelab/funnel/escalera.py`, `secuencial.py`). Confirma el 36 % de esos edges, con FDR < 1 %.
  - **Integración en el Debian:** interruptor `decision: escalera_v1` (apagado; ningún protegido cambió).
  - **Costos canónicos únicos:** `edgelab/costos.py`, de `config/costos/costos_canonicos.json`.
  - **Arreglos del kernel del runner:** stop con hueco; timeout valorado a mercado; costo obligatorio, antes 0,5 ticks fijos.
  - **Candidatos con costos reales:** LUX-IMB +4,05 pts/op y ORB +6,3 en réplica. Los dos quedan **SIN_POTENCIA** (vivos, ~950 y ~1.050 operaciones para decidir); el holdout de LUX-IMB queda SIN_DECIDIR.
- **Holdout único (HOLDOUT-A4, Nico 22-oct):** la sesión CME del 2026-10-01 para todos los activos y L2; fuente única `edgelab/holdout.py`, verificada por `tests/test_holdout_unico.py`. Acta y cobertura: `docs/incidents/AMENDMENT_HOLDOUT-A4_2026-10-22.md`.
  - **Cobertura en Kaggle:** 9 de 14 activos terminan antes del 30-sep (ES, NQ, 6E, 6B y 6J el 25-sep; MES, MYM y RTY el 28-sep), y hay huecos internos (MYM 15, 6E 12, ES 9).
  - **Resuelto:** el autopilot resolvía contra datasets marcados REEMPLAZADO o CUARENTENA. Ahora el resolver v2 sale del release canónico: catálogo v18 en Kaggle y `tools/resolver_desde_release.py`. En el Debian falta actualizar el clon de código.
- **Repo consistente en Windows y en el Debian:** finales de línea (`.gitattributes`), caché de numba aislado en la suite, `fcntl` emulado con bloqueo real en Windows, conexiones SQLite cerradas, claves de ruta POSIX en la biblioteca del autopilot.
- **Activación de `escalera_v1`:** `tools/autopilot_activar_escalera.py`, en dos pasos: primero un ciclo de prueba sobre una copia del estado, después `--aplicar`. Pasos en `deploy/debian/LEEME.md` §8.
- **Edges promovidos: 0** (sin cambios).

## Estado al 2026-10-19

- **Agente autónomo (rama `claude/vibrant-clarke-s9z6e2`, PR #64, con `main` integrado):** arquitectura multiagente consolidada en `docs/autopilot/ARQUITECTURA_MULTIAGENTE.md` (código orquesta; roles LLM con modelos fijados: proponente/revisor/abogado Opus, revisor2/auditor Sonnet, resúmenes Haiku; encendido por etapas, todo apagado por defecto). Nuevo: biblioteca trazable del proyecto (`edgelab/autopilot/conocimiento.py`: Brain, 400+ papers, research, registros, con sha y commit), doble revisión de la promoción, auditor post-corrida y abogado del diablo (`auditoria.py`), pre-registros publicados en `autopilot/prereg/<run_id>`, dos interruptores de pausa, vigilante externo, respaldo de `runs.sqlite`. Revisión y resolución: `docs/autopilot/REVISION_ESTRUCTURA_DEBIAN_20261019.md`, `docs/autopilot/RESOLUCION_REVISION_DEBIAN_20261019.md`. Criterios del dueño en las prioridades del agente: macro antes que micro, edges por régimen detectable, cartera diversificada.
- **Funnel:** runner por etapas de #70 unificado con la custodia EF0 (guarda de holdout, registro global de pruebas, vistos, kernel, E4).
- **EdgeReplica sobre USATECH (Dukascopy, M1, 2023→2026-09):** +4,08 pts/op netos de spread en total, pero 2023 negativo y mejora monótona hacia el período de selección; post-publicación −5,27 (IC cruza 0); correlación diaria 0,96 con MNQ. No se promueve: `docs/research/edgereplica_usatech/RESULTADO.md`.
- **Edges promovidos: 0** (sin cambios).

## Estado al 2026-10-16

- **PR #121 (`feat/agente-sv1-consolidacion` → `foundation/f0b-compatibility-probe`):** autopilot (#64) y Research Ops (#117/#118) consolidados; módulo `autopilot` registrado en `docs/MODULES.md`. Arquitectura: `docs/autopilot/ARQUITECTURA.md`. Promoción automática implementada (`edgelab/autopilot/promocion.py`) pero **apagada** (`auto_promocion: false`) hasta que Nico commitee la enmienda en NORTH_STAR: `docs/incidents/AMENDMENT_AUTONOMIA-A1_2026-10-16_PROPUESTA.md`. Nico la firmó y aprobó en el chat el 2026-10-16: `docs/DECISIONES_20261016.md`.
- **Informe externo k32 (RRE, reversión en barras 100T de ES) auditado:** refuta la familia en micro-zonas de 16 ticks (−1,3 a −1,6 ticks/op netos en 153 sesiones); su "replicación virgen abr–sep" no es tal según el registro de la familia. Auditoría: `docs/research/AUDITORIA_K32_REPLICACION_RRE_20261016.md`; informe íntegro: `docs/research/INFORME_EXTERNO_K32_REPLICACION_RRE_20261016.md`; registro: `docs/research/CORREDOR_EMA_MEDIDO_Y_NO_MEDIDO.md`. Lecciones integradas al agente: replay causal de fills pasivos, "virgen se verifica", gate post-hoc = prueba nueva (`edgelab/autopilot/contexto.py`, `config/autopilot/herramientas.json`); familia agregada a `familias_retiradas` en `deploy/debian/autopilot.example.json`.
- **Edges promovidos: 0** (sin cambios).

## Estado al 2026-10-14

- **Entrada vigente:** `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md`. Producto, capas y roadmap: `docs/PRODUCT.md`; módulos: `docs/MODULES.md`; protocolo de documentación: `docs/DOCUMENTATION_PROTOCOL.md`; índice: `docs/INDEX.md`.
- **Rama viva:** `foundation/f0b-compatibility-probe`. `main` se **integró** en `foundation` (merge real, 2026-10-14; línea AVZVOL, funnel y compuerta de datos incluidos) y quedó **alineada** con ella (mismo commit): `docs/DECISIONES_20261014.md`, `docs/research/INVENTARIO_LINEA_MAIN_20261014.md`.
- **Datos:** release `liquid_tick_v1` v4 publicada, verificada y auditada, **aprobada** el 2026-10-14 (`docs/infra/RELEASE_APPROVAL_20261014.md`; uso privado, límites declarados). Recibo de auditoría: `docs/infra/liquid_v4_audit_20261014/receipt.json`.
- **Edges promovidos: 0.** Medido y refutado/acotado: HFTZones, BigTrap2 imán, AVZP2 O1; O5 real pero sin expectativa neta; GC presión/progreso de décimas de tick (`docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md`).
- **Pendientes que sólo cierra Nico:** `docs/PENDIENTES_DE_NICO_20261014.md` (captura L2 cortada desde 2026-09-28, 309 exports P0, copia externa de L2, OK de R3, cuenta de referencia, borrado de Kaggle).
- **Costos de referencia:** `docs/research/REFERENCIA_COSTOS_PROPS_BROKERS_20261014.md`. Fricción de ES ≈ 3,4–3,6 ticks por viaje.
- **R2 hecho (provisional):** el recorrido a 15–60 min supera con holgura la fricción en índices y metales; el acierto direccional mínimo ronda 52–61 %; FX y ZB no cubren la fricción a ≤ 30 min (`docs/research/R2_RECORRIDO_VS_FRICCION_RESULTADOS_20261014.md`). **R3 ejecutado (aprobado por Nico):** dirección a 15–60 min (familias A y B, 5 activos, 90 celdas) en descubrimiento: **sin efecto detectado**, 0 sobrevivientes, replicación no abierta (`docs/research/R3_DIRECCION_15_60M_RESULTADOS_20261014.md`). P&L y holdout siguen bloqueados hasta nuevo OK.

> Lo que sigue es el corte del 2026-09-26, conservado como histórico. Si contradice lo de arriba, manda lo de arriba.

## Decisiones vigentes de Nico (2026-09-21)

1. **Una única verdad, una única versión de cada cosa.** Un solo visor (`viewer/nt8_bridge/index.html`) y una sola definición de corredor: `edgelab/research/density_field.py` (HP-007 `D(p,t)`) es la referencia y `viewer/nt8_bridge/density_field.js` su puerto, atado por vectores dorados (`tests/research/test_density_field_js_parity.py`).
2. **Zonas exploratorias visibles por defecto**, con insignia persistente. Luego se sanea y estandariza el visor y se validan todas las paridades: hoy el visor es una maqueta.
3. **El modo de consumo por volumen se mantiene**, rotulado «NO certificado».
4. **Archivados** el visor `hz2a`, `visor_server`, la preview de corredores, los parches `apply_*` y el motor certificado anterior: `archive/viewer_retirado_20260921/README.md`.
5. **El indicador de clusters HFT queda FUERA del proyecto.** Solo se usa el de zonas individuales (`HFTZonesNQPureV4`): `archive/h_cluster_nq_fuera_del_proyecto/README.md`.
6. **Los análisis corren en Kaggle** (antes, por los Workers de Notion). Acceso de escritura verificado el 2026-09-21: crear, ejecutar, leer logs y borrar kernels; crear y borrar datasets. Los bundles del visor **no** se suben (`NO_UPLOAD_VIEWER_BUNDLES`).

## Líneas primarias activas (2026-09-21)

1. **Unificación del visor y de la definición de corredor — HECHA en esta rama.** Detalle y evidencia en `docs/research/VIEWER_UNIFICATION_PROPOSAL_20260921.md`. Paridad Python↔JS: 28 escenarios dorados con pruebas de mutación (17 errores deliberados, todos atrapados) y 12 casos sobre bundles reales de 3 activos con diferencia máxima 0,00 (`tools/verify_density_parity_real_bundle.py`). La paridad sobre datos reales destapó un defecto: zonas con `vol: null`.
2. **Validar la paridad de todos los indicadores en todos los activos — SIGUE.** Después: verlos todos en el visor.
3. **Mejorar la lógica de los corredores de liquidez para incluirla en los análisis — DESPUÉS.** Puntos abiertos ya identificados: la clasificación direccional BULL/BEAR/DUAL (`edgelab/research/corridor_geometry.py`) está `CHARACTERIZATION_UNCERTIFIED`; el dossier HP-007 §3.2 describe un modelo calibrado con constantes distintas a las de `density_field.py`; el consumo por volumen de vela no está certificado.
4. **Cerebro (Edge Brain) y orquestación de análisis en Kaggle.** Revisión y brecha: `docs/research/EDGE_BRAIN_GAP_ANALYSIS_20260921.md`.

5. **HFTZones en los 11 activos — perfil escalado `SCALED_FUNNEL_V1` (2026-09-21).** Mismo motor, umbrales por activo, target-free: la dispersión de densidad de zonas por tick pasó de ~29× a **1,42× en calibración** y **2,09× en validación fuera de muestra** (dos cifras distintas — no resumirlas en un único '1,8×': la corrección la pidió el auditor 2026-09-21) (`docs/research/HFTZONES_ESTANDARIZACION_MULTIACTIVO_20260921.md`, `tools/calibrate_hftzones_universal_profiles.py`, `tools/rebuild_hft_bundles_scaled.py`). Sin paridad con NT8 salvo NQ (`PARITY_ABSTAIN`); deriva fuera de muestra en MES/GC/ZB.
6. **LUX-IMB (OG+VI) reconstruido en Python — validación PARCIAL contra 6E:** 34.179/34.179 zonas exactas (bordes, vencimiento, relleno, toque) con OG cuerpo-a-cuerpo, la geometría del `.cs` (`docs/research/LUX_IMB_VALIDACION_PARCIAL_6E_20260921.md`). Falta: otros activos, barras M1 desde ticks, disponibilidad causal.
7. **L2 en el visor (GC 08-26, 29 sesiones pre-holdout) — ampliado tras la línea 7 original.** Mapa de calor del libro a 1 s de resolución (`tools/build_l2_viewer_bundle.py`); reconstrucción validada contra L1 (bid ≥99,7 %, ask ≥99,99 % en las 29 sesiones). **Reloj de GC resuelto 2026-09-22**: `ts_us` es ART (UTC-3), confirmado con 30/30 sesiones lunes-jueves donde el halt de mantenimiento CME cae exacto a las 18:00 leído como UTC (`docs/research/RESOLUCION_RELOJ_GC_L2_20260922.md`, mismo método que resolvió ES). Lo que sigue sin resolver es la correspondencia absoluta contra los ticks `.Last.txt` (conversor distinto): las velas (5 s y 1 min) siguen saliendo de los trades del mismo feed, nunca por cercanía de timestamp con otra fuente. **Cinta de trades estilo Bookmap:** cada ejecución clasificada por agresor (regla de cotización + tick-test de respaldo, **heurística sin validar contra oráculo**; `meta.trade_classification` publica la fracción por sesión, ~50/50 con <0,03 % neutral en las 29 de GC), agregada por celda tiempo/precio (dibujar cada trade suelto saturaba la pantalla con ráfagas HFT superpuestas — bug real encontrado y corregido) y con radio por percentil (2–15 px) para diferenciar tamaños. **Detectores PROVISIONALES de iceberg y spoofing** (`edgelab/research/l2_manipulation_heuristics.py`, sin ground truth — el feed MBP no trae ID de orden): iceberg = nivel consumido por un trade y rellenado repetidas veces; spoofing = orden grande que aparece y se va rápido sin llenarse. Calibrados por barrido para no marcar el ruido rutinario del touch (4–65 icebergs y 20–300 spoofs por sesión en las 29 de GC); marcados en el visor con signo de pregunta explícito. Base para DeepLOB. **Schema versionado + `price` redundante eliminada (2026-09-22, `edgelab/data/l2.py`):** el parquet L2 queda nombrado `NT8_MBP10_REPLAY_V1` (distinto de `TAPE_LONG_HORIZON_V1` de `.Last.txt` — no se mezclan bajo "ticks"). `price` (float64) se valida fila a fila contra `price_tick*tick_size` (tolerancia 1e-6; residuo real observado ~9,09e-13, puro punto flotante) ANTES de eliminarla — si una fila no cae en grilla, la conversión ABORTA (`PriceRoundtripError`, fail-closed, no escribe nada) en vez de redondear en silencio. Cada sesión ahora escribe `manifests/<sesión>.manifest.json` con procedencia (sha256 fuente+salidas), resultado de la validación y política de redondeo. Ahorro medido: -17 % en el parquet L2 de una sesión real (20260701: 5.982.620 filas L2, 0 violaciones). **Validador de continuidad entre sesiones (2026-09-22, `tools/validate_l2_session_boundaries.py`):** compara cada par de sesiones consecutivas en disco — sin inversión de reloj entre el último evento de un día y el primero del siguiente (`FAIL_CLOCK_INVERSION` si ocurre), clasifica el gap contra el patrón horario **heurístico** medido en GC (empalme <300s lunes-jueves-domingo→día siguiente, fin de semana 6h–4d viernes→siguiente; cualquier otra cosa queda `GAP_UNCLASSIFIED_REVIEW_NEEDED`, nunca aceptada en silencio), y opcionalmente corre `build()` fail-closed sobre el día derecho para exigir `book_status=PASS` antes de declarar la frontera continua. Corrido sobre las 30 sesiones reales de GC 08-26: **29/29 fronteras PASS**, 0 sin clasificar, 0 inversiones. No es un calendario CME certificado (para eso está `edgelab/data/cme_equity_index_calendar.py`, que es de índices y no modela el gap intradiario) — es una heurística explícita, con margen probado contra datos reales. **Orquestador de intake diario (2026-09-22, `tools/l2_daily_intake.py`):** encadena CSV crudo → `convert_l2_session` (price-validado, fail-closed) → chequeo de frontera contra el día anterior → log de custodia append-only (JSONL, un registro por sesión con instrumento/contrato/fecha/downloader/hashes/presencia L1-L2/rango de niveles/resultado) → borrado del CSV **solo si se pide explícitamente** (`--delete-csv-after-validation`, default no borra nada). No baja nada por su cuenta — arranca donde ya existe un CSV, sea que lo bajaste a mano o con un downloader que audites vos (ver Prohibiciones/postura sobre código de terceros en el módulo). **Hallazgo real al probarlo en datos reales de julio (post-holdout, GC 08-26):** la frontera `20260701→20260702` mide un solapamiento de **-5,68 s** (el último evento de un día es más tardío que el primero del siguiente) — el validador lo marcó `FAIL_CLOCK_INVERSION` correctamente en vez de aceptarlo, pero la causa (¿jitter de captura en el corte de NT8? ¿algo más?) queda sin investigar — no es urgente porque ambas sesiones son post-holdout, pero queda registrado para revisar antes de usar esas fechas para cualquier cosa. **Secciones H e I del contrato del visor (2026-09-22, patch externo `edgelab-l2-cells-iceberg-windows.patch`, auditado e integrado):** `trades` publica por celda `trade_count`/`buy_count`/`sell_count`/`neutral_count`/`max_trade_size` (el tooltip mostraba "n/a" honesto porque el builder nunca los calculaba) más `first_ts_us`/`last_ts_us` y el desglose por **método** de clasificación (`method_quote_rule_count`, `method_tick_test_count`, `method_neutral_count`, con sus volúmenes). Sección I (namespacing): `l2` y `trades` quedan versionados y certificados explícitos — `schema=L2_DEPTH_CELLS_V1`/`namespace=l2.depth`/`certification=<book_status>` y `schema=L2_TRADE_CELLS_V2`/`namespace=l2.trades`/`certification=HEURISTIC_AGGRESSOR_UNVALIDATED`. Los percentiles de tamaño de burbuja (`size_tiers`) se calculan en Python por sesión completa (`scale_scope=SESSION`) en vez de en el JS del cliente — estables, no dependientes del viewport (el visor ya sabía consumir `tr.size_tiers` si venía provisto, desde el patch de iteración visual anterior). **Fix real en `IcebergTracker`**: antes solo se guardaba el ÚLTIMO trade atribuido por (lado,tick) — si dos trades golpeaban el mismo nivel dentro de la ventana antes de un descenso, se perdía el volumen del primero. Ahora se suman TODOS los trades en ventana y se limpia la lista tras cada consumo (no se reutiliza el mismo trade en dos descensos). Efecto medido en datos reales (GC 20260615): icebergs bajó de 55 a **43** — menos falsos positivos, no menos cobertura. Verificado: `sum(trade_count) == meta.trades` exacto (92.515), suite completa sin regresiones, confirmado en navegador sin errores de consola y con tooltip mostrando datos reales.
8. **Indicador HFT único en el visor: `HFTZonesNQPureV4`.** Decisión de Nico 2026-09-21. Los bundles del motor `HFTZonesUniversal` se renombran al cargar (`normalizeRuns` en `index.html`) y, si el bundle trae ese indicador, se ocultan las demás corridas (BigTrap2, Gaps2, etc.). El nombre es una etiqueta: la paridad con NT8 sigue siendo solo de NQ.
9. **Bug de origen de zona corregido en los 10 activos con motor `HFTZonesUniversal` (no afecta a NQ).** Con velas de 25 ticks en mercado rápido, varias barras comparten el mismo segundo entero (6B 09-25: 505/28.216); comparar el origen de la zona en nanosegundos crudos contra el arreglo de segundos enteros saltaba esas barras y anclaba la caja lejos de su origen real. Corregido redondeando al segundo antes de buscar.
10. **LUX-IMB (OG+VI) extendido a los 11 activos, sobre barras M1 propias.** `tools/build_lux_imb_m1_bundles.py` arma M1 desde ticks pre-holdout (55 contratos) y corre el detector Python (geometría `body`, validado parcialmente solo en 6E). Sin paridad propia en los otros 10 activos (`PARITY_ABSTAIN`). Disponibles en el visor bajo "Gráfico M1 · LUX-IMB" por activo.
11. **Atlas: capa descriptiva (2026-09-24).** Son observaciones que no promueven ni descartan: registran, apoyan otros análisis y sugieren pruebas. El Brain hace cumplir "explorar ≠ confirmar" con particiones declaradas antes de medir.
   - Primer lote: absorción L2 en GC 08-26. Nulo causal 1,33× [1,27; 1,39]; la cifra vieja de 1,41× usaba información futura y quedó stale.
   - Exploración: la "barrera" resultó geometría. Con un control a igual distancia del toque, la diferencia desaparece; se retiró **antes** de gastar la reserva, que sigue intacta. El fade es débil y no paga el spread.
   - 6E (solo target-free, 4 sesiones): el detector no se separa del nulo (1,08×). La definición de GC no se transporta a un mercado de tick grande.
   - Regla de partición por potencia: 3/4 y 1/4 para horizontes ≤ 60 s; los horizontes largos necesitan datos futuros (`PARTICIONES_Y_POTENCIA_L2_20260924.md`).
   - `docs/research/ATLAS_CAPA_DESCRIPTIVA_20260924.md`, P-83.
12. **6E-REGIMES (familia registrada 2026-09-24): regímenes de liquidez en 6E.** Se usan ~260 sesiones de ticks pre-holdout con un sustituto de la profundidad; el L2 (junio y holdout, autorizado por Nico solo para esto) lo valida.
   - Etapa 1: el sustituto mide la profundidad de forma débil (V1 WEAK: 0,34; 0,17 sin reloj).
   - Los regímenes largos son el reloj. Por encima del reloj queda un estado de 15–60 min.
   - V2 falló por un error de construcción y un archivo con reloj corrido (P-85).
   - Hallazgo de integridad: 5 de 194 archivos L2 tienen el reloj corrido (P-84).
   - `docs/research/FAMILIA_6E_REGIMENES_LIQUIDEZ_20260924.md`.

13. **TBZX-R3 (2026-09-25/26): reingreso a la franja TBZX y dirección de los ticks siguientes, ES en Kaggle.** Secuencia: se crea la zona → el precio se aleja D → vuelve → penetra p → retrocede r → entrada. Manifiesto con enmiendas escritas antes de medir: `docs/research/MANIFIESTO_TBZX_REINGRESO_3T_20260925.md`. Kernel: `tools/tbzx_reingreso_kaggle.py`. Cerebro: `tools/tbzx_r3_brain.py`, ledger `artifacts/hippocampus/tbzx_r3_20260926.jsonl`, partición `P-TBZX-R3-EXP` (181 sesiones, jul-2025 a mar-2026).
   - Iteración 1 (181 sesiones, TP 3): con ejecución realista, 0 de 66.000 celdas con P&L > 0 (mejor −1,15 t).
   - La zona sí difiere del fantasma: «sigue» con r = 0 acierta +2,1 pp y «rebota» con r ≥ 2 acierta +1,5 a +1,9 pp. Son ~0,2 t, contra un costo de ~1,5 t.
   - En curso: TP/SL 3–20 (iteración 3) y escenarios macro con descubrimiento jul–nov y validación dic–mar (iteración 4). Abr–jun sigue sin tocar.

13. **IVC (2026-09-26): mapa de información contra costo por horizonte, ES/NQ/YM.** Resultados: `docs/research/IVC_RESULTADOS_20260926.md`; pre-registro `docs/research/MANIFIESTO_MAPA_INFO_COSTO_20260926.md`; cerebro `artifacts/hippocampus/ivc_20260926.jsonl` (partición `P-IVC-EXP`). 477 celdas, 38 FDR, **0 prometedoras**. Horizonte corto: hay información (reversión, |IC| 0,01–0,05) y su borde (0,1–1,6 t) no llega al costo agresivo (2,4–7 t). Horizonte ≥ 60 min, cierre y última media hora: el borde bruto se acerca al costo, pero sin potencia (MDE del IC 0,04–0,24). **Siguiente paso: historia de 1 min de varios años.** Pista sin significancia: primera media hora → última media hora con reversión en ES y YM (mismo signo en descubrimiento y validación).
14. **TBZX-R3 — CERRADA (2026-09-26), acta `docs/research/TBZX_R3_ACTA_CIERRE_20260926.md`.** La zona aporta ~+2 a +3 pp de dirección sobre el fantasma (~0,2 t). Con costo realista no alcanza en ES: 0 de 66.000 celdas con TP 3; 0 FDR con TP/SL 3–20; 0 de 14.464 escenarios macro sostenidos. Alcance: reingreso, TP/SL ≤ 20 t, horizonte ≤ 30 min. Ledger `artifacts/hippocampus/tbzx_r3_20260926.jsonl`.

15. **IVC-L (2026-09-26): horizonte largo con años de historia (proxies ETF).** `docs/research/IVC_LARGO_RESULTADOS_20260926.md`. 8 celdas, 4 FDR (concentradas en 2008–2014), **0 prometedoras**. El gap diario no predice el día (30 años de SPY/QQQ/DIA, IC ≈ 0). Única pista con el mismo signo en las dos mitades: gap → continuación 10:00–cierre en SPY 1 min (IC 0,080 / 0,050), sin margen en validación. Re-medir en futuros sólo si llega historia de NT8.

16. **Prop firms — EV del participante (2026-09-26, rama `feat/propfirm-ev-20260926`).** `docs/research/PROPFIRM_EV_DISENO_20260926.md`. Scraper de reglas (candidatos con sha256, verificación humana), reglas como datos, Monte Carlo del ciclo completo con control de ventaja cero (Hall 2026) y requisito de ventaja neta por trade (`edgelab/propfirm/`). Cruce: las ventajas de ticks chicos medidas en EdgeLab no pasan ninguna evaluación; las de objetivos grandes darían EV > 0 pero no están validadas, y `gate()` (EV en el IC inferior) las rechaza. **Reglas detalladas** (`docs/research/PROPFIRM_REGLAS_DETALLADAS_20260926.md`): crawler + taxonomía de 36 categorías + Zendesk API + Firecrawl; reglas de retiro escondidas simuladas (topes por número, colchón, días calificados, retiro mínimo, cierre tras N retiros, acceso 30 días). **Apex y TakeProfitTrader prohíben algoritmos: no aplican a EdgeLab.**

## Resultados de investigación vigentes

1. **HP-008: Clímax HFT Sobre-Extendido con Reversión a la Media y Vuelo Libre en Corredores de Vacío (NQ 25t).**  
   - Dossier: [`docs/research/INFORME_FALSACION_ABSORCION_HFT_EMA_2026-09-17.md`](research/INFORME_FALSACION_ABSORCION_HFT_EMA_2026-09-17.md).  
   - Falsación incondicional: la entrada ciega en $t_0$ es perdedora (-1.62 pt) y el micro-scalping muere por fricción CME ($PF=0.75-0.88$).  
   - Razón de Varianzas de Lo-MacKinlay $VR=0.9645$ en 20-50 barras 25t; en días rotacionales con vuelo libre a través de corredores de vacío, +7.30 pt con Win Rate 63.6 %.

2. **HP-007: Corredores de Vacío y Campo de Resistencia Microestructural.**  
   - Dossier: [`docs/research/HP-007_DOSSIER_TECNICO_Y_AUDITORIA_CORREDORES_VACIO.md`](research/HP-007_DOSSIER_TECNICO_Y_AUDITORIA_CORREDORES_VACIO.md).  
   - El precio viaja 3.03 veces más rápido en tiempo real dentro de corredores de vacío ($D \le 0.28$) frente a congestión ($D \ge 0.70$) ($p = 2.14 \times 10^{-10}$, $Z_{MC} = 5.65$). Backstop: +0.156 R en cortos y +0.076 R en largos.
   - **Ojo:** esas cifras se midieron con el modelo del dossier; el visor ahora muestra `density_field.py`, cuyas constantes difieren (ver línea 3 arriba). No están medidas sobre el objeto exacto que muestra el visor.

## Vector de estado

```text
HP-008_STATUS                           = FALSIFIED_UNCONDITIONAL_SURVIVES_ROTATIONAL_VACUUM
HP-007_STATUS                           = CERTIFIED_MICROSTRUCTURAL_EFFECT (modelo del dossier)
CORRIDOR_DEFINITION                     = density_field.py (reference) + density_field.js (port), DECIDED_2026-09-21
DENSITY_PORT_PARITY                     = 28_golden_scenarios + 12_real_bundle_cases, max_abs_diff=0
CORRIDOR_DIRECTION_CHARACTERIZATION     = CHARACTERIZATION_UNCERTIFIED
H_CLUSTER_NQ                            = OUT_OF_PROJECT (archived)
HOLDOUT_INTEGRITY                       = SEALED_UNTOUCHED (HOLDOUT-A4: una sola frontera, sesion del 2026-10-01, todos los activos y L2; ES/NQ abr-sep = replicacion, una vez por familia)
HOLDOUT_BOUNDARY_NS                     = 1782856800000000000
CI_PR48_BEFORE                          = 19_failed_1_error (causas mecanicas)
CI_LOCAL_AFTER_MERGE                    = 1567_passed_1_failed (CURRENT.md, resuelto en este commit)
ULP_TRIAGE                              = 57_entries_PROVISIONAL (lectura, no medicion; medir con tools/ulp_exposure.py)
KAGGLE_WRITE_ACCESS                     = VERIFIED_2026-09-21
CAMPAIGN_OUTCOMES_OPENED                = false
PREEXISTING_OUTCOME_EXPOSURE            = YES
HFT_SCALED_DENSITY_SPREAD_CAL            = 29x -> 1.42x (11 activos, calibracion, ver linea 5)
HFT_SCALED_DENSITY_SPREAD_VAL            = 29x -> 2.09x (11 activos, validacion fuera de muestra, ver linea 5)
HFT_VIEWER_INDICATOR                    = SINGLE_HFTZonesNQPureV4 (motor universal renombrado, paridad solo NQ)
LUX_IMB_PARITY                          = 6E_PARTIAL_34179_of_34179 (otros 10 activos PARITY_ABSTAIN, geometria body)
L2_BOOK_VALIDATION_GC                   = bid>=99.7pct_ask>=99.99pct (29 sesiones pre-holdout)
L2_CLOCK_GC                             = RESOLVED_ART_UTC-3_20260922 (30/30 sesiones, ver RESOLUCION_RELOJ_GC_L2)
L2_CLOCK_GC_VS_LAST_TXT_JOIN            = UNRESOLVED (conversor distinto; join por timestamp prohibido)
L2_TRADE_CLASSIFICATION                 = HEURISTIC_UNVALIDATED (quote_rule + tick_test)
L2_MANIPULATION_DETECTORS               = PROVISIONAL_NO_GROUND_TRUTH (iceberg + spoofing, ver linea 7)
L2_SCHEMA                               = NT8_MBP10_REPLAY_V1 (distinto de TAPE_LONG_HORIZON_V1 de .Last.txt)
L2_PRICE_ROUNDTRIP                      = VALIDATED_FAIL_CLOSED (tolerancia 1e-6, residuo real ~9.09e-13)
L2_SESSION_CONTINUITY_GC                = 29_of_29_boundaries_PASS (heuristica, ver validate_l2_session_boundaries)
L2_DAILY_INTAKE_ORCHESTRATOR             = BUILT_TESTED_NOT_SCHEDULED (l2_daily_intake.py, sin downloader auditado aun)
L2_JUL0701_0702_BOUNDARY_ANOMALY         = MEASURED_EXPLAINED_20260922 (ver L2_BOOTSTRAP_OVERLAP abajo)
L2_BOOTSTRAP_OVERLAP                     = ROOT_CAUSE_MEASURED (rafaga ADD sellada con hora nominal de arranque, no hay evento duplicado, ver SOLAPAMIENTO_FRONTERA_SESIONES_L2)
L2_VIEWER_CONTRACT_SECTION_H              = CLOSED (trade_count/buy_count/sell_count/neutral_count/max_trade_size/method_*)
L2_VIEWER_CONTRACT_SECTION_I              = PARTIAL (schema/namespace/certification en l2.depth y l2.trades; falta leyenda visible en UI)
L2_ICEBERG_MULTI_TRADE_ATTRIBUTION_FIX    = MEASURED (GC 20260615: icebergs 55 -> 43, menos falsos positivos)
```

## Medido: P-68

El volumen del scan v2 ya excluye la ventana de mantenimiento. No hace falta una normalización adicional de NQ 09-26 para calcular los rolls.

Sensibilidad sobre la implementación real:

| Variante | Días | Rolls |
|---|---:|---|
| weekdays | 237 | 2025-09-17, 2025-12-16, 2026-03-17, 2026-06-16 |
| weekdays menos 9 feriados | 229 | las mismas cuatro fechas |

Contratos y ratios `leader_over_current` fueron idénticos a 6 decimales: 3,396162; 1,260126; 1,125767; 2,286790.

**No medido/certificado:** completitud de fuente. La sensibilidad asume `complete_session=True` para aislar el efecto del calendario. Por eso no certifica el manifiesto.

## Bloqueos actuales

1. ~~Obtener las horas oficiales CME.~~ **RESUELTO 2026-09-02 (`4f365bf`)**: el WAF bloquea `curl` y el fetcher, pero el endpoint JSON oficial que la propia página consume (`/services/trading-hours-by-product`) responde 200 desde el origen y **sirve fechas históricas**, así que 2025 también quedó cubierto. Calendario con evidencia hasheada en `docs/research/cme_equity_index_calendar_20260902/`, valida contra el gate. Corrobora el patrón de 1140 min = early close 12:00 CT (7 de 8 early-close dentro de 0-6 min). **Pendiente**: Juneteenth 2026-06-19 (fuente ambigua vs 115.146 ticks observados), por eso corta el 18-jun.
2. Construir cobertura de fuente separada del calendario.
3. Producir evidencia de completitud aprobable.
4. Reconstruir el manifiesto y verificar formalmente los cuatro rolls.
5. Reconstruir los traces por intervalo contractual con reset total.
6. Resolver paridad/lifecycle aVolClusterPOI: 19 `GEOMETRY_DIFF`, 57 `MISSING_IN_NT8`, 48 `MISSING_IN_PYTHON`; primero corregir alineación de borde de ~3 ticks.

## NQ 09-26

Medido: 363.601 ticks y volumen 398.066 en 16:00–17:00 CT, nueve días hábiles del 17 al 30-jun. `ts_local_ns == ts_utc_ns` en todas las 6.235.464 filas. El re-corte no introdujo el fenómeno.

Inferido: plantilla NT8 distinta. Sigue sin confirmación directa y el artefacto conserva `root_cause_status=UNRESOLVED`.

Consecuencia: no afecta la señal causal del roll del 16-jun, que usa D-1. Sí afecta comparaciones crudas de volumen del 17–30 si no se excluye mantenimiento; el scan v2 ya lo excluye.

## Ramas

- **Head real del PR #48:** `feat/unified-nt8-viewer-20260920`. **Rama de trabajo local:** `feat/unified-viewer-canonical-20260921`, se empuja como fast-forward sobre la de arriba.
- `foundation/f0b-compatibility-probe`: integración.
- `audit/notion-ai-sltp-p2b-provenance-20260830`: congelada, no mergear ni borrar.
- Cadena del Edge Brain (#43 → #46 → #52, más #49): sin mergear; arreglo de conexiones sqlite pendiente en `fix/brain-close-sqlite-connections-20260921` (local, no empujada).
- Registro: `docs/BRANCH_REGISTRY_2026-09-02.md`.
- `research/avolcluster-nq-parity-oracle-20260901`: mergeada a `foundation` el 2026-09-03. Índice y reservas: `docs/research/PARIDAD_AVOLCLUSTERPOI_INDICE.md` (P-71). Outcomes: `CAMPAIGN_OUTCOMES_OPENED = false`.
- `research/gate-regime-context`: `FOUNDATION_EXECUTABLE`, `CHECKPOINT_PENDING_REAL_DATA`, `NOT_YET_OPERATIONAL`.
- `work/crypto-context-foundation-20260824`: PR #14 draft; CI roja; no mergear.

## No tocar sin decisión explícita

- outcomes, P&L, MAE/MFE, EF0 o holdout;
- reglas de completitud o tolerancias;
- specs/splits congelados;
- ramas G2 rivales;
- borrado/cierre/merge de ramas;
- parquets, artefactos o cuarentenas publicados.

## Índices canónicos

- `PROJECT_INDEX.md`
- `AUDITOR_START_HERE.md`
- `docs/PROJECT_CHRONOLOGY_2026-09-02.md`
- `docs/BRANCH_REGISTRY_2026-09-02.md`
- `docs/OPEN_IDEAS_INDEX_2026-09-02.md`
- `PENDIENTE.md`

## Aporte al referente

 Un solo visor y una sola definición de corredor con puerto verificado (28 escenarios dorados + 12 casos reales, diferencia 0); Kaggle con acceso de escritura probado de punta a punta; y medido qué le falta al Brain para orquestar análisis con garantías (corredor de episodios con auditoría de holdout). Ampliado en el resto de la sesión (líneas 5–10 y el vector de estado): HFTZones queda con densidad comparable en los 11 activos (29×→1,42× en calibración, 29×→2,09× fuera de muestra) y un único indicador visible en el visor; se corrigió un desfase real de las cajas HFT en 10 activos (origen de zona con múltiples barras por segundo); LUX-IMB se extendió a los 11 activos sobre M1 propio, con validación parcial solo en 6E; y el visor sumó una vista tipo Bookmap de L2 (libro, trades clasificados por agresor, detectores provisionales de iceberg/spoofing) para GC, con todas las heurísticas explícitamente marcadas como no validadas.

**2026-09-22 (reloj GC L2):** se resolvió el reloj de `ts_us` para GC 08-26 (ART, UTC-3) con el mismo método forense que ES, sobre 30/30 sesiones sin excepción — reduce la distancia hacia un pipeline L2 auditable porque saca de "sin resolver" al reloj interno del libro (bloqueo técnico que el auditor externo marcó como prioridad 1 para poder versionar el schema L2 y automatizar la captura diaria). No resuelve la correspondencia GC L2 ↔ `.Last.txt` (sigue prohibido unir por cercanía de timestamp) ni toca `CUTOFF_DATE`/holdout.

**2026-09-22 (schema L2 + `price` eliminada con validación):** siguiendo la segunda prioridad del auditor externo, el parquet L2 queda versionado (`NT8_MBP10_REPLAY_V1`) y `price` (float64, redundante con `price_tick`+`tick_size`) se elimina solo después de validar fila a fila que reconstruye dentro de una tolerancia de punto flotante (1e-6; el residuo real medido es ~9,09e-13) — si una fila no cae en grilla, la conversión aborta en vez de redondear en silencio (`PriceRoundtripError`, fail-closed). Cada sesión ahora queda con manifest propio (procedencia + resultado de la validación). Reduce la distancia hacia automatizar la captura diaria porque cierra el punto que el auditor marcó como condición para tocar `price`: no alcanza con que el cálculo sea autoconsistente, hay que probar que la fila original estaba en grilla.

**2026-09-22 (validador de continuidad entre sesiones):** tercera pieza de la cola del auditor externo. `tools/validate_l2_session_boundaries.py` deja de asumir que diez descargas de fechas consecutivas son diez sesiones continuas — lo mide, por frontera, contra reloj (inversión = fail duro) y contra un patrón horario heurístico explícito (nunca acepta un gap en silencio si no calza). Corrido sobre las 30 sesiones reales de GC: 29/29 fronteras PASS. Reduce la distancia hacia poder automatizar la descarga diaria sin tener que confiar a ciegas en que "llegó el archivo" implica "el libro es reconstruible sin agujeros".

**2026-09-22 (orquestador de intake diario):** cuarta pieza — `tools/l2_daily_intake.py` encadena las tres piezas anteriores (conversión validada, chequeo de frontera, custodia) en un solo paso reproducible, listo para que Task Scheduler lo dispare apenas exista un CSV nuevo. Deliberadamente no baja nada por su cuenta (la descarga sigue siendo responsabilidad de Nico, por la postura del proyecto sobre no ejecutar código de terceros no auditado). Probado de punta a punta con datos reales de julio y encontró algo real sin buscarlo: un solapamiento de -5,68s entre dos sesiones consecutivas que el chequeo de frontera marcó correctamente en vez de aceptar en silencio — queda registrado como hallazgo abierto, no bloqueante. Reduce la distancia hacia automatizar la captura porque ya no falta más que decidir el mecanismo de descarga; todo lo de después está construido y probado.

**2026-09-22 (causa raíz del solapamiento de frontera entre sesiones — antes `MEASURED_UNEXPLAINED`):** al reconvertir GC 12-26 con el pipeline actual, 5 de 6 fronteras lunes-jueves midieron el mismo solapamiento negativo chico (-4,0s a -7,6s) que ya había visto sin explicar en GC 08-26 (20260701→20260702, -5,68s) — dejó de ser un caso raro para ser un patrón sistemático. Inspección fila a fila: no hay ningún evento duplicado (los precios de la cola de un día y la cabeza del siguiente no coinciden) — la ráfaga de bootstrap (ADD) que reconstruye el libro al arrancar el archivo nuevo queda sellada con la hora NOMINAL de arranque de sesión, no con una hora de llegada real, y por eso puede quedar "antes" de la cola genuina de actividad del día anterior. `tools/validate_l2_session_boundaries.py` ahora reconoce este patrón específico (`EXPECTED_BOOTSTRAP_OVERLAP`, margen de -30s calibrado sobre 6 mediciones reales en dos contratos, ~4-7× más laxo que lo medido) sin dejar de fallar duro ante cualquier otra inversión de reloj. Acta: `docs/research/SOLAPAMIENTO_FRONTERA_SESIONES_L2_20260922.md`.

**2026-09-22 (secciones H e I del contrato del visor L2 — auditoría e integración de patch externo):** quinta pieza, retomando lo que había quedado explícitamente sin cerrar en la iteración visual anterior. Audité el patch `edgelab-l2-cells-iceberg-windows.patch` contra el HEAD correcto, revisé la lógica línea por línea, lo reconcilié con mi propia versión más simple de la sección H (la reemplacé, no las dejé superpuestas) y lo integré. Cierra H (conteos/timestamps/método por celda) e I parcialmente (schema/namespace/certification explícitos en `l2.depth` y `l2.trades`) — y de paso corrige un bug real de conteo en `IcebergTracker` que ni mi versión ni la anterior habían tocado (medido: 55→43 icebergs en la misma sesión real, menos falsos positivos).

**2026-09-22 (revisión global con Opus — consolidación antes de research nuevo):** diagnóstico contra el referente: mucha infraestructura de calidad, ningún candidato vivo, y 40 PRs abiertos como riesgo principal de integración. Hecho en esta tanda, en orden: (1) triage objetivo de los 40 PRs (`docs/audits/TRIAGE_PRS_20260922.md`: 3 troncos vivos reales; #28/#29/#31 ya absorbidos por `foundation`; la raíz de la cadena de septiembre `audit/edge-discovery-factory-foundation-20260919` no tiene PR; #51 apunta a `main` — merges/cierres quedan para Nico); (2) primera memoria de mercado del Edge Brain: 7 hipótesis cerradas ingeridas al Hipocampo durable con su condición de reapertura (#56, `86c24b1`); (3) paquete STOP para la próxima campaña (`docs/research/STOP_PAQUETE_PROXIMA_CAMPANA_20260922.md`: recomienda réplica multicontrato de HP-008 condicional — 1 hipótesis — antes que P7 Frontier — 48 políticas —; nada corrido sobre retornos, espera OK); (4) `tools/l2_intake_sweep.py`: todo lo posterior a los dos clics de NT8 (downloader + NRDToCSV) en un comando idempotente. Aporte al referente: bajo el costo de integración y dejó la próxima campaña lista para decisión, en vez de sumar un frente más.

**2026-09-23 (BUG del reloj L2 + retractación + absorción en el visor):** la fracción de segundo que escribe NT8 viene en ticks de 100 ns y el conversor la sumaba como µs, así que salía ×10: hasta +9,99 s de error y decenas de miles de inversiones por sesión. El arreglo existía desde el 25/08 en una rama que nunca se integró. **El "solapamiento de bootstrap" del 22/09 era este bug: queda retractado y se retira su tolerancia.** Los parquets convertidos el 22 y 23/09 quedan en cuarentena y se reexportan desde NT8. **Se pierden 8 sesiones pre-holdout de 6E** (08/06 al 16/06): su `.nrd` ya se había borrado y la reparación sin fuente dejó el 17,5 % de las filas ambiguas. Además: reloj de 6E resuelto (ART); detector PROVISIONAL de absorción; tooltips de iceberg/spoof que nunca se mostraban; velas de 15 s por defecto; sesiones del holdout admitidas solo para el visor. Queda abierto (decide Nico) el DELETE del nivel 10 sobre un libro de 10 niveles. Acta: `docs/research/L2_VISOR_RESOLUCION_20260923.md`.

**2026-09-23 (L2 Fase 0 sobre GC pre-holdout, target-free):** en GC 08-26 quedan 29 de 30 sesiones usables. En este feed el spread mediano es **~4 ticks**, con 1 tick ~0 % del tiempo y ~1,5 contratos en el mejor nivel; **está abierto si el feed de NT8 refleja el libro completo** (lo resuelve la paridad contra Databento). El mid cambia 2 veces en 0,14–0,8 s, así que ese horizonte queda fuera del alcance a latencia minorista; 10 y 100 cambios toman 1–9 s y 10–95 s. Movimiento absoluto contra costo: a 60 s hace falta acertar la dirección 65–83 % de las veces (descartado); a 300 s, 56–62 %. Acta: `docs/research/L2_FASE0_RESULTADOS_20260923.md`. El Downloader V5 (CSV atómico) y `EdgeLabLatencyProbe` están instalados en NT8.

**2026-09-23 (detectores L2 contra su nulo, GC 08-26, 29 sesiones pre-holdout):**
- Iceberg: **2,34×** su nulo (trades desplazados), IC [1,74; 3,23].
- Absorción: **1,41×** su nulo (tamaños permutados), IC [1,36; 1,47].
- "Spoof": **0,79×**; el 79 % aparece igual sin el vínculo con los trades. **Se renombra "Liquidez fugaz"** en el visor.
- Además, P-75 quedó resuelta: resincronización del borde con tope de 0,1 %.

**2026-09-23 (L2 Fase 2, pre-registrada, GC 08-26 pre-holdout): el libro no agrega información direccional.**
- En las 6 pruebas (30, 60 y 300 s; canal direccional y no direccional), ΔIC(M1−M0) no rechaza H0.
- A 30 s el libro **empeora** (−0,024, IC [−0,038; −0,010]).
- A 60 s el nulo es informativo (IC [−0,014; 0,011], MDE 0,011). A 300 s tiene poca potencia (MDE 0,040).
- Con latencia 0 ms da igual que con 250 o 500 ms, así que no es un problema de latencia.
- **Veredicto con alcance:** se cierra "predicción direccional con el libro" para GC 08-26, mayo–junio 2026, feed NT8. El L2 queda para costos, ejecución y contexto.
- Acta: `docs/research/L2_FASE2_RESULTADOS_20260923.md`.

**2026-09-23 (6E, Fase 0 descriptiva, 4 sesiones pre-holdout):** es un mercado de tick grande. Spread ~1,2 ticks, 35–50 contratos en el mejor nivel, barrido 0,5 tick. A 5 min, apostar la dirección cruzando el spread exige 68–95 % de acierto, así que no hay espacio; el espacio posible está en ejecución pasiva (M4) u horizontes largos. El visor tiene 76 sesiones L2 del 6E: 5 pre-holdout y 71 solo visor.

**2026-09-24 (campaña multi-instrumento sobre ticks, pre-registrada y aprobada, 100 pruebas):** **0 sobrevivientes.**
- Hubo un bug en F3/F4: tomaban la barra de las 18:00 ET de la noche previa como apertura. Esas 40 pruebas quedaron invalidadas en el Brain y se re-corrieron corregidas. Registrar la re-corrida como pruebas espera la aprobación de Nico (P-81).
- F2 (reversión al VWAP) tiene timing en 5/5 instrumentos, pero su neto es negativo.
- **F4 (cierre de gap) pasó el MCPT en ES, NQ e YM**, pero su validación no tiene potencia (25–56 trades). Queda como pista para un pre-registro con años de datos diarios. No es sobreviviente.
- Todo quedó registrado y anclado en el Brain (`campaign_ticks_multi_20260923.jsonl`, 151 registros).
- Acta: `docs/research/CAMPANA_TICKS_MULTI_RESULTADOS_20260923.md`.

**2026-09-24 (revisión ciega de specs + absorción causal):**
- Antes de correr una prueba de entradas, Nico la revisa en `spec_review.html`: ejemplos, stop/target/BE/tiempo con barra deslizante, acierto necesario y alertas, **sin ningún precio posterior a la entrada en los datos**.
- El Brain exige una spec confirmada por `human:` para aceptar campañas nuevas.
- `AbsorptionTracker` pasa a ser causal por defecto. El nulo de absorción de la Fase 0 hay que re-medirlo.
- Primer caso: absorción L2 en 6E (814 eventos, 24 ejemplos).
- Protocolo: `docs/research/REVISION_CIEGA_DE_SPECS_20260924.md`.
