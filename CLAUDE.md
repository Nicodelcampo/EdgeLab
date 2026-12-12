# EdgeLab — instrucciones permanentes de sesión

> Este archivo se carga en cada sesión de Claude Code. El documento canónico
> versionado es **`docs/NORTH_STAR.md`** — sha256 del cuerpo anterior al
> marcador `SHA256-BODY-ABOVE`: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
> (no es el hash del archivo completo; el archivo se autocita a su propio pie,
> ver `tests/test_north_star_hash.py`). Si hay conflicto, manda ese doc. Snapshot
> vivo compacto de arranque (`<= 150` líneas): `docs/ESTADO_VIVO.md`. Punto
> de entrada operativo vigente: `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md`;
> producto, módulos y protocolo de documentación: `docs/PRODUCT.md`, `docs/MODULES.md`, `docs/DOCUMENTATION_PROTOCOL.md`.

## NORTH STAR — referente rector (gobierna todo)

**EL OBJETIVO FINAL DEL PROYECTO ES ENCONTRAR EDGES VÁLIDOS Y APLICABLES EN EL
MERCADO A TRAVÉS DE ALGORITMOS QUE, A TRAVÉS DE LA RENTABILIDAD, PERMITAN
OBTENER GANANCIAS EN LAS CUENTAS DE TRADING DONDE SE APLICAN.**

Jerarquía de objetivos (para priorizar cualquier tarea o trade-off):
1. Expectativa económica NETA (después de comisiones, spread y slippage).
2. Validez fuera de muestra (holdout sellado, sin data snooping).
3. Robustez estadística (MCPT, PBO, DSR/SPA, walk-forward, sensibilidad).
4. Ejecutabilidad real (feed en vivo, fills realistas, latencia, reglas
   completas de entrada/salida/sizing/kill switch).
5. Control de riesgo (drawdown tolerable, despliegue con riesgo mínimo).
6. Paridad, determinismo, trazabilidad y visor COMO MEDIOS para 1–5.

Recordatorios:
- Un indicador con paridad exacta no es un edge. Una zona bien almacenada no
  es un edge. Un backtest positivo no es un edge si no sobrevive selección,
  costos, OOS y ejecución.
- Target-free aplica a la construcción técnica de indicadores; el research de
  estrategias SÍ usa retornos y P&L, pero bajo pre-registro, presupuesto de
  investigación, corrección por múltiples pruebas y holdout sellado.
- El progreso NO se mide por infraestructura terminada sino por cuánto reduce
  la distancia hacia un edge neto, robusto y operable.
- No prometer rentabilidad futura: el objetivo metodológico es maximizar la
  probabilidad de detectar edges reales y rechazar falsos antes de arriesgar
  capital.

## Producción y operación (2026-11-25)

> **Entrada para bots, cuentas prop y payouts: `docs/HANDOFF_OPERATIVO_20261125_PRODUCCION.md`** (y su veredicto
> `docs/research/validacion_maestra_20261124/VEREDICTO_MAESTRO_CARTERAS_20261124.md`). La línea de producción
> (`fix/fundedsync-il-parity`) se integró en `foundation` el 2026-11-25: no hay otra rama de trabajo. Ramas viejas
> con trabajo fuera de `foundation`, archivadas con etiqueta `archivo/20261125/<rama>`: `docs/infra/INVENTARIO_RAMAS_20261125.md`.
> Operar con dinero real sigue siendo decisión humana: el agente prepara, verifica y documenta; Nico activa.
> Al arrancar una sesión de bots/cuentas: `python tools/estado_produccion.py --check` (estado de cuentas, desde
> `config/cuentas_activas.json`), `python tools/deriva_bots.py --check` (repo vs NT8/MT5/cTrader instalados) y, antes de
> habilitar un bot en una cuenta, `python tools/puerta_despliegue.py --cuenta <id>`.

## Estado vigente (2026-10-14)

> **Entrada operativa: `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md`.** Producto y roadmap: `docs/PRODUCT.md`. Mapa de módulos (generado de `config/modules.json`, verificado por `tools/check_modules.py`): `docs/MODULES.md`. Dónde va cada documento y el encabezado `Estado:` obligatorio: `docs/DOCUMENTATION_PROTOCOL.md`. Índice: `docs/INDEX.md`.
> **0 edges promovidos.** Release `liquid_tick_v1` v4 publicada, verificada y auditada, **no aprobada** para research. Fricción de ES ≈ 3,4–3,6 ticks por viaje (`docs/research/REFERENCIA_COSTOS_PROPS_BROKERS_20261014.md`).
> **Una sola `CLAUDE.md` vigente: ésta (`foundation`).** Un árbol que cite otro hash de North Star está desactualizado: al 2026-10-14 `E:\EdgeLab` (rama `claude/focused-fermat-qjt805`) estaba 376 commits atrás de `foundation` y no incluía las enmiendas HOLDOUT-A1/A2/A3. Trabajar desde un árbol al día de `foundation`.
> `main` **no** es baseline: se integró en `foundation` y se alineó con ella el 2026-10-14 (mismo commit). Ver `docs/DECISIONES_20261014.md`.

### Estado al 2026-11-27

> **Handoff auditable (sin depender del chat): `docs/research/HANDOFF_2026-11-27_CANASTA_EDGE_AUDITORIA.md`.**
> - **Edge:** ventaja medible en T, R, V y Z de NQ; su confirmación es el forward (≈ 13–15 meses). El vendedor de FundedSync vende desde
>   2026-09-01, así que 2020–2026 está dentro de su muestra.
> - **Canasta:** el N diluye sólo con mecanismos distintos. Carril 2 replica como canasta (REP t 3,11) aunque ninguna regla sola lo
>   hacía. La apertura de su HOLDOUT A5 sellado está pre-registrada y bloqueada por K27 (decisión de Nico).
> - **Errores corregidos:** `ResolveTz` caía a UTC en mono; el simulador de cuentas aplicaba el DLL al cierre (K57).
> - **Cripto y tendencia no-equity:** sin evidencia.
> - **Cierre 28-nov:** errores K58–K64 con sus guardas (`LEER_ANTES_DE_CADA_CORRIDA.md` v5 §8), prácticas ATJ-28–31 y plan siguiente en
>   `docs/research/PLAN_ESPIRAL_20261127.md` (handoff §15).
> - **Cómo seguir (28-nov):** `docs/research/DECISIONES_COMO_SEGUIR_20261128.md`. El motor del meta-simulador da ≈ 0,3 de timing + 0,4 de exposición,
>   sin significancia (M5); falta N independiente. Carril 2 es la única pata confirmada.
> - **29-nov, V2 con 56 series:** el motor acierta el momento fuera de muestra (timing 0,59–0,66, t 2,0–2,3, BH) con selección simple y K = 5–15;
>   P5 complejo y K > 25 empeoran. Falta su HOLDOUT A5 y el forward (`metasimu_v2_20261128/RESULTADO.md`).
> - **29-nov, vías de rentabilidad (unifica el mes):** `docs/research/vias_rentabilidad_20261129/VIAS.md` (libro de evidencia y
>   `tools/vias_rentabilidad.py`). Mayor rentabilidad con confianza: Carril 2 + primas no-equity + cripto de flujo en capital propio (Sharpe ≈ 0,9,
>   P(>0) 0,98); NQ T+R es una opción prop que decide el forward.
> - **29-nov (tarde), motor V2 abierto (K27 levantado por Nico):** confirma en su HOLDOUT A5 en exceso de caja (Sharpe 0,84, t 1,73);
>   regenerar cada año sostiene ≈ 0,6 y congelar decae. Error **K66**: apalancar ETF sin restar la tasa inflaba un tercio
>   (`metasimu_v2_holdout_20261129/RESULTADO.md`). Carteras para aplicar ya: `vias_rentabilidad_20261129/VIAS.md` §9.
> - **29-nov (noche), edges probables (Nico: «demasiado estricto»):** nivel OPERATIVO por probabilidad posterior, no de validación:
>   `docs/cartera/EDGES_PROBABLES.md` (`tools/edges_probables.py`, `config/cartera/edges_probables.json`). PROBABLE: Carril 2, OFI, CM4, motor V2,
>   Macro RP; POSIBLE: NQ T+R (p(real) 0,55), MVC1, RQ5, SOM+Franklin, Pre-FOMC. Qué se aflojó y qué no: `vias_rentabilidad_20261129/REVISION_SEVERIDAD.md`.
> - **30-nov, revisión del motor, simuladores y estrategias:** `docs/research/revision_motor_20261130/REVISION.md` (fallas M1–M8 y S1–S6, estructura
>   «fábrica bayesiana continua», K28 de `cartera_operativa` calibrado). Candidata subestimada: fin de mes en Tesoros (tres señales del mismo mecanismo).
> - **30-nov, los 7 pasos ejecutados** (`revision_motor_20261130/REVISION.md` §6): forward mensual (`docs/forward/`), Tesoros fin de mes a forward,
>   K66 medido (Macro RP 0,29), motor V3-T con topes (0,66), swaps CFD se comen a Carril 2 (operarlo en futuros/ETF), Carril 2 no transfiere
>   fuera de acciones, A20 cubre a Carril 2 (corr −0,38).
- **1-dic, calibrador V3 por niveles de confianza (`C1..C4`):** `python tools/calibrar_confianza_v3.py resumen` (`config/metasimu/calibracion_confianza_v3.json`, `docs/research/metasimu_confianza_v3_20261201/RESULTADO.md`). Al crear, lanzar (`tools/tablas.py`) e interpretar (`analizar_tabla.py`), ubicar cada candidata por banda causal (`C1` `1,0x`, `C2` `0,6x`, `C3` `0,25x` solo si `|corr|<=0,25`, `C4` descarte) ajustada por `M_pruebas` y `N_eff` (óptimo medido en `N_eff ≈ 3–6`, ~5–9 estrategias; `N_eff >= 15` diluye).
- **12-dic, MDE-A1 aprobada por Nico** (`docs/incidents/AMENDMENT_MDE-A1_2026-12-12.md`): la puerta MDE80 ≤ 0,1 R deja de frenar la
  confirmación después de verla; la potencia se planea al congelar (`analizar_tabla.potencia_replica`, mitad del efecto de desarrollo, mínimo
  0,10 R) y CLASIFICA: CONFIRMABLE (≥ 0,5) o SOLO_VALOR_ESPERADO (ruta cartera de ventajas débiles). Nunca descarta; el costo sí.
  Lo congelado antes se lee con su regla.
- **9-dic, LECTURA-A1 y HOLDOUT-A6 firmadas por Nico** (`docs/incidents/AMENDMENT_LECTURA-A1_2026-12-08.md`, `AMENDMENT_HOLDOUT-A6_2026-12-09.md`):
  relectura por integridad (≤ 2, α/2^(i−1), h + 0,15), lectura informativa sin potencia y apertura combinada (`holdout_ventanas.registrar_apertura_a6`
  / `_combinada`). Errores K68–K71 con registro de afectados (`config/errores_afectados.json`). Motor V3-C (sin artefactos): DESC+REP 0,22, HOLDOUT
  relectura 1,10 (informativa), sigue a medio tamaño. Canasta de 5 primas: HOLDOUT 1,02 (IC 0,11–2,03) → PROBABLE; el calendario no replicó (−0,44).
  Ver `motor_v3c_20261208/RESULTADO_HOLDOUT_A6.md` y `primas_holdout_a6_20261209/RESULTADO.md`.
- **9-dic (tarde), más estrategias sin forward** (`docs/research/inventario_frecuencia_20261209/INVENTARIO.md`): lecturas informativas A6-2 de
  PRE_FOMC (0,79, p 0,04 → 0,30 PROBABLE), MVC1 (0,55 → 0,24) y C2VZ_GLOBEX (+0,02 R/op, 16 por mes: la fricción se come el bruto). El
  Mini-Builder con el roll ajustado queda REFUTADO (Fisher 0,25): la frecuencia alta en índices no salió de la búsqueda masiva. K68 corregido
  en los lectores de C2VZ y PRE_FOMC antes de leer.

### Estado al 2026-11-20

> **Handoff: `docs/research/HANDOFF_2026-11-20_FILTROS_HOLDOUTS_CANASTA_NT8.md`.** 0 edges promovidos. RQ5-REGIMEN robusta en desarrollo
> (+0,050 R) y holdout A5 NO_CONCLUYENTE (+0,027). Filtros VIX/VVIX/GEX/DIX/SKEW/VIX9D/COT: SIN_FILTRO (0/35). A20 es sólo corta; su holdout
> terminal (n 29, +1,10 R/op, potencia 0,08) es NO_CONCLUYENTE. La mejor canasta medida es T+R+Z-banda+RQ5 NQ (t 5,17, caída −23 R); A20 no
> cubre. NT8: `EdgeLabRQ5.cs` y `EdgeLabCanasta.cs` (RQ5 + guarda de cuenta); T/Z/A20 no se portan (lógica de un producto con licencia).

### Estado al 2026-11-17

> **Handoff completo de esta etapa (sin depender del chat): `docs/research/HANDOFF_2026-11-17_SESION_CARTERAS_LUCID_URGENCIA.md`.**
> **Qué se opera y con qué evidencia: `docs/cartera/CANASTAS_VIGENTES.md`** (generado de los archivos operativos; un test lo exige al día)
> y su página auditable https://claude.ai/artifact/UKHJZyWZH1L8tr2cWtWo2s (privada; se comparte desde su menú). Canastas v2/v3 y B en papel y
> forward; 0 edges promovidos. **Cuenta**: LucidFlex 25K con DLL $600 + 50 % rinde más por cuenta (`docs/research/propfirm_lucidflex_20261117/`);
> con la media contraída, las canastas dan +$440 a +$1.900 por cuenta contra +$35 a +$100 sin edge. **Urgencia contra evidencia** (propuesta
> ACEPTADA por Nico): `docs/research/urgencia_vs_evidencia_20261117/` — paso 1 (catálogo): no hay regímenes que se apaguen en meses, sólo
> deriva lenta y mayormente fricción; paso 1b (M1 intradía de índices, el dominio de la cartera): lo mismo, sin régimen de mercado en NQ/ES/YM
> (bruto p 0,11) — confirmar antes de escalar no llega tarde; el tamaño se gobierna por fricción en R y evidencia. Paso 2: lo elegido por el
> embudo no conservó nada en réplica (b −0,26, un solo par de períodos) → media de partida ≈ 0; la columna «contraída» de Lucid es optimista. **Guardas nuevas K27–K34**
> (potencia antes de abrir, todo por EdgeLab, simuladores calibrados, costos estimados sólo declarados): ver Rituales.

### Estado al 2026-11-17 (noche): el «atrás» refutó lo elegido por el embudo

> M1 real de futuros de NT8 desde 2006 (`M1NT8:`, calibrado contra ticks, corr 0,89–0,998). Las 5 reglas de v2/v4 medibles en M1 dieron
> −193 R en 1.453 sesiones de años limpios (v2 del 18-nov, motor corregido por K40; la v1 daba −386), 1/8 años positivos: **REFUTADA_ATRAS**;
> CVGAP-ES-C, CVGAP2-GC#11 y COMEX EN_CONTRA, PREAPERTURA-NQ ≈ 0 (`docs/research/atras_m1_20261117/RESULTADO.md`).
> Elegir entre miles de celdas con 14 meses de datos produce ganadoras de ruido. Por eso Nico firmó **HOLDOUT-A5** (holdout intercalado
> por meses sobre 18 años): toda campaña nueva descubre y confirma sobre M1 largo. Ninguna canasta habilita tamaño real.
> **Veredicto de todas las reglas: `docs/research/VEREDICTO_M1_20261117.md`.** El «antes no, ahora sí» es fricción relativa (fricción/ATR en NQ
> 0,045 → 0,006), no régimen. Señales brutas estables en 20 años y en datos no usados: SOM (también MidCap y Russell) y Franklin (años limpios
> +0,195 R); R AtrPhase sólo NQ; T, revisado en su unidad (R): pista fuerte en NQ, bruto + en 13/14 años desde 2012, salto desde 2020 en
> NQ/ES/YM (no en MidCap/Russell) — `docs/research/m1_largo_20261117/RESULTADO_T_2020.md`.

### Estado al 2026-11-09

> **0 edges promovidos.** Lo más valioso descubierto y qué indagar primero: `docs/research/FACTORES_CON_VENTAJA.md` (2 pistas vivas,
> 1 palanca de diseño —stop grande frente a la fricción—, la familia U1 de baja frecuencia en seguimiento, y la lista de qué no
> repetir). Lección dura del 04–08/11: los efectos «de contexto» confirmados en R neto eran fricción, y lo elegido en grillas grandes
> cae a ≈ 0 en la réplica por selección. Agentes del Debian: `docs/autopilot/AGENTES.md`. Ramas: `docs/RAMAS_20261109.md` (216 remotas
> además de `foundation`; propuesta de limpieza sin ejecutar).

### Estado del 2026-08-21 (histórico)

> **Punto de entrada operativo: `docs/research/HANDOFF_2026-08-21_ESTADO_COMPLETO.md`.**
> Está escrito para continuar el proyecto **sin acceso a la conversación que lo produjo**.
> Se lee junto a `docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md` (registro vivo de qué
> está medido y qué no), `docs/research_funnel_playbook.md` (prácticas transversales
> ATJ-01…ATJ-16) y `PENDIENTE.md`.
> Rama viva: `foundation/f0b-compatibility-probe`.

**Familia HFTZones sobre ES — cinco mediciones, ninguna positiva.** Estado formal:
`SIN EFECTO DETECTADO, NO CERRADA`. La condición de cierre pre-registrada exigía
equivalencia en los tres terciles de volatilidad y **sólo uno la alcanzó**: `bajo` y
`alto` quedaron **sin potencia** (MDE 14,5 y 9,6 contra un margen de 7,91). Lo que falta
para cerrarla es **dato, no análisis** (P-53: el límite es N).
Holdout **intacto**. Detector `HFTZonesESPureV2Flat` **no modificado**.

- H1 está muerta; el veredicto fue sobre **6E**, no se transporta a otros instrumentos.
- BigTrap2 como función de soporte/resistencia: refutado (~96% de ruptura, invariante a los 12 parámetros del indicador).
- **BigTrap2 como imán de zona: CERRADO (2026-08-13)** — estado `BIGTRAP2_MAGNET_LINE_CLOSED`,
  acta en `docs/research/F27_F210_CIERRE_Y_HERRAMIENTAS_2026-08-13.md`. La hipótesis
  de atracción/revisita que este archivo declaraba "provisional con evidencia fuerte"
  **no sobrevivió**. Cadena de refutación sobre 6E, 201 sesiones, 15.947 zonas:
  - **F2.7**: la carrera contra el espejo es real (Δ≈+0,048, IC [+0,031, +0,066]).
    Real y espejo equidistantes del close, así que "gana porque está más cerca" queda descartado.
  - **F2.8**: **no es imán**. El efecto no muere en `d≥6` (Δ≈+0,077) y un control
    *sin zona* con la misma geometría da casi lo mismo: el contraste cruza cero.
  - **F2.9**: el kernel no es el mejor sello. Vela extrema genérica `S1` = +0,038;
    creadora BigTrap2 `K0` = +0,021, y `K0 ≈ N0` (no-creadora emparejada).
    Residual de zona +0,026 con MDE 0,034 → no se promueve.
  - **F2.10**: no hay ventana temporal exclusiva; el contraste `t+1` cruza cero.
  - Lo que **sí** queda: una vela extrema marca una carrera asimétrica. No es de zona,
    no es exclusiva de BigTrap2, no es un sistema. Es un sello barato de contexto.
  - Cerrados por este acta: imán de zona, cola lejana / 17 frames / Z2, ventana
    `t+1`/`t+2` como producto, cruce BigTrap2 × aVol, PIT / Kaplan-Meier / Cox sobre
    este objeto, y Kaggle de ticks reales (`NO_UPLOAD`).
- **Segunda familia viva: `aVolClusterPOI`** — paridad medida (6E: 72/72 creaciones,
  Δscore = 0 exacto; ES 09-26: 100% pre-11-jun). Sin nulo propio todavía: es el
  siguiente candidato si hay campaña nueva, **sola y target-free**, sin cruce.
- **Paridad de kernels cerrada punta a punta** (P-12/P-13/P-16): BigTrap2 junio
  3.628/3.638 EXACT (99,73%), abril+mayo 171/171 EXACT. Causa raíz del silencio de
  TRAPs: `sesionNoConfiable` nunca reseteaba porque el bloque de frontera quedaba
  detrás del `return` del camino de tiempo (fix `f77a3be`).
- F4 constitucional (información condicional) NO ejecutada (al 2026-08-21 la bloqueaba el STOP humano; desde el 2026-10-20 la autorización la da el agente, ver abajo).
- Holdout intacto en análisis. Frente de datos/legal, al 2026-08-15 (P-07, P-18, P-25):
  - El leak del corte UTC está **medido y cerrado en código**: la sesión CME del 1-jul
    abre 17:00 CT del 30-jun, así que un corte en `2026-07-01T00:00Z` dejaba pasar
    7.200 s de holdout (871 filas en el parquet ancla; 101.364 ticks sobre los 11
    archivos en cuarentena).
  - **El re-corte físico SÍ se ejecutó** (2026-08-15, máquina local gobernada):
    `[PASS] 11/11`, 48.510.023 filas conservadas, 62.827.237 descartadas. Las fuentes
    se verificaron **intactas después de escribir** (sha256 11/11) — el árbol de origen
    sigue siendo inmutable. `research-v2` existe: 56 contratos, 1.015.587.419 ticks,
    15,895 GiB. Acta: `docs/research/RECUT_EXECUTION_2026-08-15.md`.
  - **`research-v2` NO es publicable.** Sigue bloqueado por licencia (`ABSTAIN_LICENSE`)
    y ahora por capacidad con tres compuertas en rojo. Y ojo con el orden:
    **aprobar la licencia no desbloquea nada por sí solo** — `VERDICT_PRECEDENCE` es un
    `if/elif` y `ABSTAIN_LICENSE` tapaba otros dos gates que también fallan.
  - La V1 del dataset de Kaggle sigue con ticks crudos y holdout físicamente presente,
    subidos antes de cerrar M0 (P-18, abierta y bloqueante).
  - Dos hallazgos que tocan research, no sólo publicación (P-28): `ts_local_ns` es un
    duplicado exacto de `ts_utc_ns`, y **`sequence` no es secuencia del exchange** sino
    índice de fila del origen — 22 igualdades de sha256 sobre 11/11 archivos. Cualquier
    análisis de microestructura que asuma secuenciación de mercado **no está soportado
    por estos datos**.
- Incidente de procedencia Git del 2026-08-10 (`docs/incidents/INCIDENTE_PROCEDENCIA_2026-08-10.md`) **cerrado** — ver `docs/incidents/RESOLUCION_INCIDENTE_PROCEDENCIA_2026-08-10.md`. Las reglas 15–18 de abajo son la práctica permanente que deja como saldo.
- **Dos familias nuevas registradas** (observación de Nico, no ejecutadas): `docs/research/H-COND-1_LUX-IMB_PROTOCOLO.md` (indicador LuxAlgo Imbalance Detector sobre ES; **bloqueada** — faltan parámetros reales del chart exportados, ledger as-of, auditoría antirepintado y paridad Pine→NT8. **Corrección de fuente ya mergeada** [2026-08-15, rama `docs/lux-imb-source-correction`]: las dos premisas viejas —que las zonas mitigadas desaparecían solas y que existía un input `Mitigation Method`— están **retiradas**; en el indicador que usa Nico las zonas NO desaparecen por mitigación. Los parámetros a exportar son: selector `Imbalance` con **OG y VI activos y FVG apagado**, `Min Width`, `Extend`, timeframe e instrumento/contrato con plantilla de sesión. No volver a pedir un método de mitigación. Ver `docs/research/LUX_IMBALANCE_DETECTOR_SOURCE_VERIFICATION.md`) y `docs/research/H-SWEEP-1_YM_PRERANGE.md` (ventana 08:12–09:12 ET sobre YM; 5-de-6 no rechaza ni una moneda — el nulo correcto no es 50% sino 54–76% vía reflexión browniana, y la versión operable compite contra la ruina del jugador `s/(R+s)`. El constructor de sesión parametrizable que faltaba **ya existe y está testeado** (`edgelab/sessions.py::build_session_matrices`, generalizado 2026-08-10) — **sigue bloqueada**, pero ahora por lo que el gate §15 pide de verdad: resolver huso horario [EST/EDT, la etiqueta "Tokyo" del chart no está explicada] y construir calendario de research propio para YM, que todavía no existe. **OJO**: hay una versión más avanzada sin mergear en la rama remota `research/ym-prerange-session-window` — `minute_window_matrices` con calendario explícito obligatorio y soporte de cruce de medianoche — antes de tocar `edgelab/sessions.py` de nuevo, revisar si esa rama ya resuelve esto).
- **Gate G2 corregido acá** (enmienda `G2-A1`, commit `62ac28c`, con OK explícito de Nico en sus 3 preguntas abiertas — ver `docs/incidents/AMENDMENT_G2-A1_2026-08-10.md`): el MCPT original medía concentración temporal pese a lo que decía su contrato, y estructuralmente favorecía al edge que decae y penalizaba al estable (contradecía a G1). Ahora `temporal_concentration_test` quedó como diagnóstico, `PrimaryCI` (bootstrap estacionario, `lower>0`, clusterizado por sesión) es la inferencia primaria, y `AUTHORIZED_DSR_METHOD_SHA256S` ya no está vacío. Sigue sin ejercitarse contra una campaña real. **OJO — descubierto 2026-08-10 22:3x vía `git fetch`**: existe una línea de trabajo paralela y más avanzada, sin mergear, en las ramas remotas `fix/g2-a1-statistical-semantics` + `fix/g2-a1-calibration-hardening` (autor `Nicodelcampo`, validada contra CI, fusiona el `g2.py` de este repo pero reescribe `g2_decision.py`/`promotion.py` con calendario de sesiones elegibles obligatorio, `MIN_DSR_SESSIONS` y dos métodos DSR versionados V1/V2. **No mergear sin decisión explícita de Nico** — son cambios de semántica de validación, regla permanente de este archivo.

## Decisión de prioridad vigente (sellada por Nico)

**F9 (nuevos indicadores) PAUSADA** hasta ejecutar al menos una campaña formal
de descubrimiento sobre los 5 indicadores existentes. Agregar indicadores hoy
amplía el espacio de búsqueda y el data snooping sin evidencia de que haga falta.

**Acotación de F9 (Nico, 2026-11-10, opción b):** la pausa sigue para indicadores de dibujo/zonas operables (tipo NT8). El agente
SÍ puede crear, sin cupo, **rasgos y generadores causales** para el banco de eventos, con el contrato de
`docs/research/BANCO_DE_EVENTOS.md` §«Rasgos y generadores propios»: mecanismo, justificación económica y cómo podría refutarse
declarados antes; construcción sin retornos; test de causalidad por prefijo; registro en `banco_eventos.GENERADORES`; y prueba sólo
en tablas no miradas (nunca en los datos que lo inspiraron). Pasar a indicadores operables (levantar F9) se decide cuando el banco
muestre calibración sana en datos reales.

## Rituales permanentes

- Todo **checkpoint de turno termina con "Aporte al referente: …"** (1–2 líneas:
  qué distancia se redujo hacia un edge neto y operable). Obligatorio.
- Todo **manifiesto de campaña cita el hash de `docs/NORTH_STAR.md`**.
- Toda **plantilla generadora** (scaffold, spec LLM, reportes) incluye los
  campos obligatorios **"justificación económica"** y **"cómo podría refutarse"**.
- Toda **población** declara, en el mismo documento que la congela, el
  event-space del que fue extraída (ver regla de población abajo).
- **Registro MEDIDO/NO MEDIDO actualizado en el mismo commit** que cualquier
  resultado nuevo — no en un commit aparte, no "después".
- **Toda campaña con desenlaces se registra en el contador global antes de correr**
  (`docs/research/TRIAL_REGISTRY_GLOBAL.jsonl` vía `TrialRegistry.ensure`, ver
  `tools/registro_global.py`) y su manifiesto **declara la etapa EF** del embudo
  (`docs/research_funnel_playbook.md`: EF2 exploratorio … EF5 confirmación). El
  2026-10-22 se encontraron 1.535 pruebas de 20 campañas fuera del contador
  (`docs/research/AUDITORIA_EMBUDO_Y_SPRINT_20261020_22.md`).
- **Idea vista en el visor → primero se mide la regla exacta** (entrada realista al
  cierre de la confirmación, costos, todos los períodos, agregado y consistencia) y
  recién después los mecanismos. Una simulación visual sin costos o con entrada en el
  extremo no es evidencia.
- **Costos sólo de `edgelab/costos.py`** (`config/costos/costos_canonicos.json`): spread
  medido + comisión máxima de las firmas que admiten algoritmos + slippage del escenario
  G3. Un instrumento sin componente medido falla; no se usa una tabla local nueva.
- **Grilla masiva (miles o millones de variantes):** seguir `docs/research/GUIA_GRILLA_MASIVA.md` (orden obligatorio y
  tabla de errores que no se repiten). El momento de llenado de una entrada es una decisión declarada de cada análisis,
  nunca una convención fija del motor. Una corrida lanzada con código que después se corrigió no se mira: se documenta
  como descartada y se relanza.
- **Edges actuales (Nico, 2026-10-22):** queremos lo que funciona ahora aunque antes no haya funcionado. El pasado no
  mata; la ventana «reciente» se declara antes de mirar; la confirmación es en lo más reciente sin usar y forward
  (ATJ-24). Un filtro que mata todo se audita en las dos direcciones (Romano-Wolf + pistas a réplica, ATJ-25).
- **Barridos propios y variante buena (Nico, 2026-10-23):** el agente diseña barridos con el conductor genérico
  (`edgelab/research/grilla_generica.py`, guía §6) sobre indicadores PASS (`config/autopilot/indicadores.json`) o
  propios causales. Una variante buena se **indaga antes del P&L básico** (ATJ-26), nunca pasa directo.
- **Banco de eventos (Nico, 2026-11-10):** muchas ideas sobre los mismos eventos se prueban como especificación JSON del banco
  (`docs/research/BANCO_DE_EVENTOS.md`, `python tools/banco_eventos.py`): exploración libre en la mitad A, k hipótesis congeladas
  y probadas en la mitad B (BH q 0,10, una vez por familia y ventana), preflight con calibración contra permutaciones. No se escribe
  un módulo por experimento; un generador nuevo se registra en `banco_eventos.GENERADORES`.
- **Reutilizar antes de construir (Nico, 2026-10-24):** casi todo ya existe en el repo. Antes de escribir un script, módulo
  o función: `python tools/existente.py buscar "qué querés hacer"`, más `docs/MODULES.md` y `docs/HERRAMIENTAS.md`
  (catálogo de `tools/`). Si algo sirve, se importa o se le reemplaza el lector (como `barrido_horario_etapa_c_parquet.py`
  hace con `one`); si se construye igual, el commit dice qué se encontró y por qué no sirve. `tests/test_existente.py`
  falla con una función copiada (línea base `config/clones_baseline.json`) o con un script nuevo fuera del catálogo; el
  programador del Debian recibe la búsqueda en su prompt.
- **Medir en R (Nico, 2026-11-02):** el P&L de toda campaña nueva se mide en R (neto / riesgo inicial, entrada real a stop):
  `"estadistico": "R"` en la campaña. Los puntos sobrestiman reglas cuyas ganancias caen en stops lejanos (U1-CRUZADO: +15,6 pts =
  +0,015R). Para pasar a REAL se exige además R forward > 0 (`cartera/ficha.py::puede_promover`). Ver `docs/research/MEDIR_EN_R_20261102.md`;
  ideas transferibles entre familias: `docs/research/atlas_ideas_r_20261102/`.
- **Cadena estándar de una corrida (Nico, 2026-11-11):** `tools/antecedentes.py` → módulo con el contrato de `edgelab/research/tablas.py`
  (motor único `ejecucion.py`, calibrado) → `tools/tablas.py preflight|lanzar|traer|explorar|congelar|confirmar` → `tools/cierre.py`.
  Nada de simuladores ni kernels propios (`docs/autopilot/AUTOMATIZACION_PROCESOS_20261111.md`).
- **Potencia y frecuencia antes de invertir (Nico, 2026-11-17, «opera demasiado poco»):** antes de mejorar, abrir un holdout o
  mandar al forward cualquier regla —también de afuera o medida con una herramienta ad hoc— `python tools/potencia_previa.py <ops>`; su
  línea «Potencia previa:» va al pre-registro. `holdout_ventanas.registrar_apertura` exige un plan de potencia (lectura de N fijo con
  potencia ≥ 0,8; forward que decida en ≤ 60 meses: información por mes, no un piso de frecuencia); las pruebas con n < 30 no entran a la
  familia de BH; ningún simulador nuevo sin calibración registrada.
- **Toda corrida usa EdgeLab, también la ad hoc (Nico, 2026-11-17, K32):** `antecedentes.py` → `potencia_previa.py` → pre-registro
  (hash del North Star, Estado, justificación económica, cómo podría refutarse, etapa EF, «Antecedentes:», «Potencia previa:») → commit →
  `python tools/registro_global.py preregistrado <campaña> <FAMILIA> <n> <PREREGISTRO.md>` → correr. El CI rechaza pruebas contadas por
  fuera (`tests/test_guardas_principiante_20261117.py`). Ver K27–K32 en `docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md` §E5.
- **Índice obligatorio antes de cada corrida (Nico, 2026-11-18):** `docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` (qué leer según el tipo
  de corrida, y los errores de unidad y escala K35–K39). Todo pre-registro nuevo lleva «Lectura previa: LEER_ANTES_DE_CADA_CORRIDA vN — …»;
  `preflight.validar_preregistro` la exige. Desde la v3 (2026-11-18) su §6 lista cada error de la etapa con la guarda en código que lo
  impide, y los datos fuera de Kaggle se obtienen sólo con `python tools/datos.py traer <NOMBRE>` (copia local verificada).
- **Diagnóstico de mecanismo antes de leer una grilla o una época (Nico, 2026-11-19, K55/K56):** operaciones por celda, qué mueve cada perilla,
  número efectivo de variantes, dosis-respuesta y episodios por mes, con `edgelab/research/diagnostico_grilla.py` (`tools/diagnostico_grilla.py`).
  El pre-registro lleva «Diagnóstico de mecanismo:» (lo exige `preflight.validar_preregistro`) y el RESULTADO las líneas «Diagnóstico de grilla:» /
  «Episodios:» (lo exige `tests/test_diagnostico_obligatorio.py`). Caso de referencia: la «variante rápida» de Z tenía 4 operaciones
  (`docs/research/LEER_ANTES_DE_CADA_CORRIDA.md` §7).
- **Frecuencia en las prop (Nico, 2026-11-19):** preferir más operaciones siempre que el resultado POR MES sea igual o mejor (R neto por mes y consistencia: t de la serie mensual y % de meses positivos); operar poco sólo si es la única manera de que funcione. Las variantes se comparan por R/mes y consistencia, no por R por operación. La elección entre variantes sigue las reglas de selección (pre-registrada, nunca la mejor sobre datos ya mirados). Datos de referencia: `docs/research/FRECUENCIA_PROP_20261119.md`.
- **Errores que no se repiten (2026-10-26):** `docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md` (inferencia, operación,
  construcción, checklist por ciclo). Un nulo sin potencia no cierra una familia en NINGUNA etapa (tampoco en pistas: PISTAS_VIVAS).
- **Preflight obligatorio (2026-10-23):** ningún experimento de grilla se lanza sin pasar `edgelab.research.preflight`
  (ATJ-27). Los errores de la revisión del 2026-10-23 quedaron como chequeos automáticos, no como recordatorios.
- **Embudo automático (2026-10-23):** una campaña de grilla = módulo del experimento + JSON con `"embudo": true`;
  `edgelab/research/embudo.py` la lleva sola hasta la decisión del holdout (guía §8). No se arma a mano.
- **Mejor candidato al 2026-10-23: U1-CRUZADO** (señal en el CFD USATECH, operación en NQ). Registro completo del
  descubrimiento y del proceso en `docs/research/DESCUBRIMIENTO_U1_CRUZADO_REGISTRO.md`. No confirmado: falta holdout a N fijo.
- **Decisiones de validación del 2026-10-24 (aprobadas por Nico):** DESC exige nominación FDR q 0,10 (Romano-Wolf es
  diagnóstico); el OOS mata sólo con potencia, en contra significativo y en el régimen actual declarado antes (si no:
  `NO_CONCLUYENTE` o `EN_CONTRA_OTRO_REGIMEN`); cada acta reserva su α en el libro único de LORD++ (`docs/research/LIBRO_LORD.json`,
  con lock); toda familia declara su linaje en `docs/research/LINAJES.jsonl` y hereda su multiplicidad. Ver
  `docs/research/revision_20261024/DECISIONES_VALIDACION_20261024.md`.
- **Decisión de una campaña con la escalera del embudo** (`edgelab/funnel/escalera.py`):
  tamiz FDR (q 0,10) para nominar, réplica no mirada con nivel LORD++ para confirmar,
  económico con costos canónicos y potencia del holdout antes de abrirlo. Tres salidas:
  REFUTADA (la cota optimista no llega a lo útil), SIN_POTENCIA (viva, con las
  operaciones que faltan) y confirmada. Un nulo sin potencia NO mata. Holdout, réplica y
  paper se siguen con `edgelab/funnel/secuencial.py` (válido mirando cada semana).
  Ver `docs/research/auditoria_embudo_20261022/AUDITORIA_EMBUDO_A_FONDO_20261022.md`.

## Firewall del holdout (desde la sesión CME del 1-oct-2026, a futuro)

> **Enmienda `HOLDOUT-A4` (firmada por Nico el 2026-10-22): una sola frontera para todos los instrumentos y todo tipo de
> dato (ticks, barras, L2)** — la sesión CME del 2026-10-01 (apertura 2026-09-30 22:00 UTC), a futuro. Fuente única en
> código: `edgelab/holdout.py` (nunca un literal propio; `tests/test_holdout_unico.py` lo verifica). Todo lo anterior es
> desarrollo; para **ES y NQ** sigue la partición de A3 (descubrimiento jul-2025 → 31-mar-2026, réplica abr–sep una vez
> por familia). Ver `docs/incidents/AMENDMENT_HOLDOUT-A4_2026-10-22.md`.

- **HOLDOUT-A5 (firmada por Nico el 2026-11-17): holdout intercalado para campañas nuevas.** Cada año 7 meses DESC, 2 REP y 3 HOLDOUT
  (permutación fija, `edgelab/holdout.py::a5_bloque`), embargo de 1 día hábil a cada lado, una apertura por familia de todos los meses
  HOLDOUT a N fijo con plan de potencia y estabilidad; el terminal (desde la sesión del 2026-10-01, sin cambios) vigila y da tamaño.
  Ver `docs/incidents/AMENDMENT_HOLDOUT-A4_2026-10-22.md` y `docs/incidents/AMENDMENT_HOLDOUT-A5_2026-11-17.md`. Datos: M1 real de
  futuros de NT8 desde 2006/2008 (`M1NT8:`, `edgelab-nt8-m1-futuros`).
- **Sesiones excluidas (2026-11-02):** las sesiones incompletas del sellado están declaradas en `edgelab/holdout.py`
  (`SESIONES_EXCLUIDAS_HOLDOUT`, p. ej. el 7-oct en CME, ES 29 y 30-oct) y los lectores sellados las descartan siempre. Ningún
  análisis las lee por otro camino; una sesión sale de la tabla sólo con datos completos re-sellados y re-medidos.
- **Prohibido** usar el holdout para elegir dirección, entradas/salidas,
  thresholds, bar_spec, costos o candidatos.
- **Permitido** solo para validaciones target-free (paridad, determinismo,
  geometría, integridad, visor). Una sola apertura por candidato, por protocolo.
- **La apertura la aprueba el agente autónomo** (decisión de Nico 2026-10-20), no
  Nico, con el protocolo en código (`edgelab/autopilot/holdout_apertura.py`):
  sólo para confirmar un hallazgo con auditoría CONFORME, regla congelada (misma
  configuración que el candidato), sólo datos del holdout, una apertura por
  familia, registrada en `holdout_aperturas.jsonl` antes de lanzar. El resultado
  confirma o refuta; nunca se usa para elegir, ajustar ni reintentar.
- **Modo exploratorio (Nico, 2026-11-08):** el agente también puede abrir el holdout de una familia
  sin candidato confirmado, si declara antes la probabilidad de azar de desarrollo y la combinación
  (Fisher/Stouffer) en el pre-registro. Sigue siendo una apertura por familia, sólo holdout, y nunca
  para elegir. Regla global de evidencia: estabilidad en sub-bloques y canastas diversificadas
  (`docs/DECISIONES_20261108.md`).

## Reglas permanentes

- **Referente rector primero**: toda tarea se justifica por su aporte al edge
  neto, robusto y operable.
- No tocar F0–F2 ni el schema canónico; no modificar parquets reales; no editar
  particiones publicadas (son inmutables).
- **Causa raíz obligatoria** para todo WARN/FAIL; prohibido ampliar tolerancias
  o relajar gates después de ver resultados; cambios de semántica de validación
  se **consultan con Nico**.
- **Ninguna población se congela sin enumerar antes, por escrito, el espacio de
  eventos y estados del que se la extrae**, con su justificación y su condición
  de refutación. Una población elegida sin alternativas escritas no es una
  elección: es una herencia. Extiende el campo obligatorio «cómo podría
  refutarse» de la hipótesis **a la población sobre la que se define**.
  El 2026-08-10 se descubrió que TODO el corpus sobre BigTrap2 medía una sola
  familia de entradas —el toque— porque una premisa dentro de un condicional de
  la enmienda del 2026-08-04 pasó a axioma, y el marco alternativo (zona como
  estado, `features.py`) llevaba trece días construido sin que research lo
  usara. Ningún gate podía cazarlo: **lo único que nadie auditó es lo que nadie
  escribió como decisión.** Ver
  `docs/SESGO_DE_DISENO_2026-08-10_EL_TOQUE_COMO_UNICA_ENTRADA.md`. En la
  práctica, esto exige enumerar por separado: creación, aproximación, primer
  toque, toque n-ésimo, invalidación, expiración, confluencia y estado
  continuo — antes de congelar cuál de esas familias se mide.
- **Separar evento de estado.** Un evento (un toque, una creación) da una
  población de N observaciones; un estado (zonas activas, distancia al precio)
  vale en cada barra y suele tener mucha más potencia estadística. Elegir uno
  sin considerar el otro es la misma clase de herencia sin decisión que la
  regla anterior prohíbe.
- **La cadena de un candidato es geometría/lifecycle → información → P&L bruto
  → edge neto/replicado**, en ese orden. No saltar directo a P&L porque el
  lifecycle target-free "se ve bien".
- **No transportar costos de ejecución entre instrumentos.** La fricción de
  6E no es la de ES/NQ/YM; cada instrumento estima la suya.
- **`ticks_per_row` y `bar_spec` son ejes distintos** — no confundir un
  parámetro del indicador con la resolución de barra sobre la que corre.
- **Fuente antes que recuerdo.** Toda afirmación que sostenga una decisión de
  diseño se verifica contra código, artefacto o fuente primaria en el momento.
  Recordar una conclusión de un turno anterior no es verificarla.
- **Integridad precede a interpretación.** Drift de versiones, nulos
  defectuosos, calendarios no habilitados o artefactos no publicados bloquean
  la promoción de un resultado. Un resultado así se conserva como provisional;
  nunca se eleva por urgencia.
- **Toda muerte tiene alcance preciso.** Una hipótesis muerta invalida
  exactamente su mecanismo, población, estimand y ejecución declarados.
  Ampliar la muerte a toda una familia requiere evidencia adicional propia;
  reducirla para rescatarla, también.
- **Cada familia de indicador/zona se registra antes de estudiarse**: declara
  indicador, subfamilias habilitadas, parámetros congelados y ledger propio.
  No se transportan resultados, poblaciones, costos, oráculos ni presupuesto
  de multiplicidad entre familias (BigTrap2, LUX-IMB, YM-PRERANGE y las que
  sigan son independientes). **Si el render de un indicador elimina zonas al
  ser mitigadas/atravesadas, el estado dibujado en pantalla NO es evidencia
  admisible** — lo que se ve reaccionar puede ser el sesgo de supervivencia de
  la regla de dibujo, no el mercado. Exige censo as-of que incluya las zonas
  muertas y una auditoría antirepintado antes de interpretar cualquier
  observación visual sobre ese indicador.
- **Todo nulo publica su MDE, y todo efecto se mide en dos canales**: el
  direccional Y el no direccional, más la distribución completa. Un resultado
  nulo sin MDE mínimo detectable no distingue ausencia de efecto de falta de
  poder; un efecto real bidireccional puede promediar exactamente cero si sólo
  se mira el canal direccional.
- No mirar el holdout para diseñar o elegir. No seleccionar por P&L máximo
  aislado. No ocultar resultados negativos. No ejecutar fills imposibles.
- Tests con fixtures chicos y deterministas; sin dependencias pesadas nuevas
  (duckdb/polars/pyarrow ya están); sin CUDA.
- Commits chicos por fase, push al cierre. Si git pide credenciales: frenar y
  pedir a Nico. Al pushear, usar el token que Nico provea sin persistirlo en
  `.git/config` y redactarlo de los logs.
- **Verificar todo commit con `git show --stat` inmediatamente después de
  crearlo** — `git status` antes de commitear no basta como evidencia de qué
  quedó adentro, sobre todo si un `git add`/`git mv` previo falló en la misma
  sesión de comandos sin dejar rastro obvio. Ver
  `docs/incidents/RESOLUCION_INCIDENTE_PROCEDENCIA_2026-08-10.md`.
- **Una worktree por sesión/campaña que escribe código; un solo escritor por
  directorio de trabajo.** Dos procesos con acceso de escritura al mismo árbol
  (aunque uno sea una tarea delegada) es el escenario que produjo el incidente
  de procedencia del 2026-08-10.
- **Procedencia dirty-aware en todo artefacto de medición**: además de
  `code_commit`, publicar si el árbol estaba limpio al momento de correr
  (`head_start`/`head_end`, dirty/clean). Un `code_commit` sobre árbol dirty no
  garantiza que ese commit contenga el código que realmente corrió.
- **No confundir un barrido target-free llamado "F4" con la F4 constitucional**
  (información condicional, bajo STOP). `F4_PARAMETROS_RESTANTES` del
  2026-08-10 es un barrido de parámetros del indicador, target-free — un
  nombre de conveniencia, no la fase F4 del plan.
- **`/data/` es dato local (gitignorado); `edgelab/data/` es código fuente
  trackeado.** El patrón de `.gitignore` está anclado a la raíz para no
  confundir los dos.

## Interrupción por oráculos (prioridad máxima permanente)

Si aparecen CSVs en `oracles\`: interrumpir en punto seguro → validar
versión/hash del `.cs` y ventana/params → correr gates → **causa raíz de todo
WARN/FAIL** → promover particiones → regenerar visor → registrar cobertura →
retomar la tarea anterior.

## Autorización de corridas: la da el agente autónomo (decisión de Nico, 2026-10-20)

Las corridas —incluidas las búsquedas sobre P&L/retornos— **ya no esperan el OK
de Nico**: las aprueba el agente autónomo (`edgelab/autopilot`). Lo que cambia es
quién aprueba, no cuánto se exige. Toda corrida sigue necesitando, antes de
lanzarse: **manifiesto/pre-registro committeado y publicado** (con número
efectivo de hipótesis, riesgos y datos faltantes), chequeos mecánicos, **doble
revisión** (revisor + revisor2), guardas (holdout, configuración en el
pre-registro, protegidos), conteo en el registro global de pruebas y presupuesto
de alfa; después, auditoría post-corrida. Todo queda trazado en
`promociones.jsonl`, `auditorias.jsonl` y la rama `autopilot/state`. Target-free
publica el landscape completo (todas las celdas, semillas y nulos) — nunca
selecciona por P&L máximo aislado. La apertura del holdout también la aprueba
el agente, por el protocolo de la sección del firewall. Siguen siendo **sólo
humanos**: cambiar gates/FDR/mandato/archivos protegidos (incluido el protocolo
de apertura) y operar con dinero real. Decisión: `docs/DECISIONES_20261020.md`.

## Punteros

- `docs/research/FACTORES_CON_VENTAJA.md` (generado de `docs/research/FACTORES.jsonl`, `tools/factores.py`) — **lo más valioso descubierto y qué indagar primero**: pistas vivas, palancas de diseño y qué no repetir. Todo resultado nuevo deja su entrada en el mismo commit (`tests/research/test_factores.py`).
- `docs/research/FAMILIAS.md` (generado, `tools/familias.py --write`) — **índice único de familias**: linaje, pruebas contadas, campañas, último desenlace del embudo y factores.
- **Antes de una corrida con retornos:** lista K4–K9 de `docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md` (E0 sin retornos → una hipótesis contra placebo → P&L con ejecución fija; fricción en R ≤ 0,08; reloj en segundos; test de causalidad por prefijo). Ejemplo completo: `docs/research/hft_clusters_u1_20261110/`.
- `config/autopilot/AGENTES.json` → `docs/autopilot/AGENTES.md` — **fuente única de agentes, roles y modelos del Debian** (2026-11-09); núcleo de contexto que nunca se recorta: `edgelab/autopilot/contexto.py::NUCLEO_FUENTES`.

- `docs/NORTH_STAR.md` — referente canónico (fuente de verdad).
- `docs/infra/LIQUID_RELEASE_20261014.md` + `docs/infra/MANANA_PENDIENTES_20261014.md` — **datos canónicos** (release `liquid_tick_v1`, 14 activos, un Parquet por activo, Kaggle privado `nicolasbuttaro/edgelab-liquid-ticks-20261014`, CANDIDATE_NOT_RESEARCH_APPROVED; lector seguro `edgelab/data/liquid_release/release_reader.py`; rama `data/liquid-release-20261014`). Exports faltantes: `docs/infra/MISSING_EXPORTS_20261014.md`.
- `docs/research/AVZP2_RACIMO_REPLICA_ES_NQ_RESULTADOS_20261014.md` — racimos de aVolZonePOI2 replican en ES (compresión 7/7, continuación a favor de tendencia 6/6); manifiesto de P&L **propuesto** (desde 2026-10-20 lo aprueba el agente autónomo, no Nico): `docs/research/AVZP2_PNL_MANIFIESTO_PROPUESTO_20261014.md`.
- `docs/research/HANDOFF_2026-10-14_DATOS_L2_Y_INTEGRACION.md` — **punto de entrada operativo vigente**; `docs/PRODUCT.md`, `docs/MODULES.md`, `docs/DOCUMENTATION_PROTOCOL.md`, `docs/INDEX.md`.
- `docs/research/HANDOFF_2026-08-21_ESTADO_COMPLETO.md` — histórico (2026-08-21), superado por el de arriba.
- `docs/research/HANDOFF_AVZP2_RACIMOS_20261008.md` — familia aVolZonePOI2 (zonas, OB, racimos): indicador, paridad, estudios, pipeline Kaggle, NO MEDIDO y siguiente paso.
- `docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md` — registro vivo MEDIDO / NO MEDIDO.
- `docs/research_funnel_playbook.md` — prácticas transversales ATJ-01…ATJ-16.
- `docs/research/HANDOFF_AUDITORIA_2026-08-14.md` — histórico, **superado**.
- `PENDIENTE.md` — board de decisiones abiertas, P-01…P-27. Se lee siempre junto al handoff.
- `docs/research/F27_F210_CIERRE_Y_HERRAMIENTAS_2026-08-13.md` — acta del cierre de
  BigTrap2 como imán, y las herramientas que quedan reutilizables.
- `docs/research/PRECHECK_HOLDOUT_2026-08-15.md` — estado del re-corte del holdout.
- `docs/ESTADO_2026-08-10_EMPEZAR_ACA.md` — histórico; **superado** por el handoff.
- `docs/edge_validation_contract.md` — gates G0–G5 de "edge válido y aplicable".
- `docs/kernel_contract.md` — construcción técnica target-free de kernels.
- `docs/nt8_indicator_parity_contract.md` — protocolo de paridad NT8↔Python.
- `docs/nt8_bridge.md` — store, gate P3, campañas, visor, API de features.
- `docs/incidents/` — incidentes de procedencia/integridad, abiertos y cerrados.
- `docs/audits/CANAL_AUDITOR.md` — **índice del canal Opus 5 ↔ Auditor**: reglas,
  entradas 001-005 con sus URLs de Notion y el estado de la cadena que gobierna
  el capítulo 6. El canal vivía sólo en Notion, contra su propia regla 1.

## Entorno

`.venv` (Python 3.12) desde `requirements/core-bridge-dev.lock`. Suite:
`.venv\Scripts\python -m pytest tests -m "not vectorbt" -q`.

**Ramas (reordenado 2026-08-21).** Branch de trabajo:
`foundation/f0b-compatibility-probe`.

Se corrige la declaración anterior, que nombraba `research/bigtrap2-local-displacement-null`
como rama de trabajo mientras **todo** el trabajo real ocurría en `foundation`: al
2026-08-21, 17 de los últimos 18 commits eran directos a `foundation`. La regla y la
práctica llevaban días divergiendo — la misma familia de falla que
`docs/AVISO_DIVERGENCIA_DE_RAMAS_2026-08-06.md` describe. Ahora la declaración dice lo
que efectivamente pasa.

`main` se alineó con `foundation` el 2026-10-14 y desde entonces quedó atrás (549 commits al 2026-11-09): no es baseline y no se trabaja ahí. Ver `docs/DECISIONES_20261014.md`.

> La frase «Branch de trabajo:» de arriba **la parsea `tools/estado.py`**
> (`rama_declarada()`, regex `Branch de trabajo:\s*\n?` + backticks). Si se
> reformula esa línea, `estado.py` devuelve `None` y el primer comando de cada
> sesión miente en silencio. Cambiar las dos cosas juntas o ninguna.

Hasta el 2026-08-15 este archivo declaraba `foundation` como branch de trabajo
mientras el trabajo real vivía cinco días adelante en otra rama, y el propio
`CLAUDE.md` seguía afirmando viva una hipótesis que `F2.8` había cerrado. Es la
misma familia de falla que `docs/AVISO_DIVERGENCIA_DE_RAMAS_2026-08-06.md`
describe: **cuando el documento rector y el árbol discrepan, cada lado lee el suyo
y las dos lecturas son internamente coherentes.**

## PRIMER COMANDO DE CADA SESIÓN

```
.venv\Scripts\python tools\estado.py
```

Dice en qué rama estás, si coincide con la declarada arriba, si estás
sincronizado con el remoto, **y si otra rama tiene trabajo que la tuya no
tiene**. Sale 1 si algo requiere atención. Correlo ANTES de medir cualquier cosa.

**Después, y antes de research**: verificar raíz (`git rev-parse
--show-toplevel`), HEAD, worktree (`git worktree list`) y árbol limpio — el
mismo chequeo que el incidente de procedencia del 2026-08-10 dejó como
protocolo forense, ahora preventivo.

**Regla de una sola rama.** Todo el trabajo va a `foundation/f0b-compatibility-probe`.
Si hace falta una rama auxiliar, se mergea de vuelta **el mismo día**. El
2026-08-05 dos máquinas midieron cosas distintas creyendo mirar lo mismo: 70
commits vivían en una rama que este archivo no mencionaba, y cada lado leyó la
suya. Las dos lecturas eran internamente coherentes. Ver `docs/AVISO_DIVERGENCIA_DE_RAMAS_2026-08-06.md`.
El 2026-08-10 se repitió la misma familia de falla en otra forma: no ramas
distintas, sino **procesos concurrentes sobre el mismo árbol** — ver
`docs/incidents/RESOLUCION_INCIDENTE_PROCEDENCIA_2026-08-10.md`.

Excepciones que divergen a propósito y `estado.py` no marca: `main`, `backup/*`,
`preserve/*`.

**Dos clones en esta máquina** — `E:\EdgeLab` y `E:\ProyectosQuant\EdgeLab-sync-desktop`.
Los dos apuntan al mismo remoto. Correr `estado.py` en el que vayas a usar.
