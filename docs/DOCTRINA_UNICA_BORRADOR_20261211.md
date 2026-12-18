# Doctrina única de EdgeLab: North Star y enmiendas en un solo texto (BORRADOR, 2026-12-11)

Estado: BORRADOR para que Nico decida. **No reemplaza, no modifica y no deroga nada.** Mandan, como hasta hoy, `docs/NORTH_STAR.md`
(cuerpo sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`) y las enmiendas firmadas de `docs/incidents/`.
Si este texto y una fuente difieren, manda la fuente y este texto tiene un error.

Pedido (plan del 2026-12-11, `docs/research/HANDOFF_PLAN_NICO_20261211.md`, ítem 9): «Borrador de doctrina única (North Star +
enmiendas)». Lo redactó una sesión en la nube leyendo cada documento citado; no agrega reglas nuevas, salvo el §2.1, que suma un criterio que Nico fijó en
el chat el 2026-12-12 sobre lo que ya decía ATJ-24. Cada regla lleva entre corchetes
la fuente que la fija. Lo que una enmienda posterior dejó sin efecto figura en «Historia», no en el cuerpo.

## 0. Cómo leer este borrador

- **[NS]** es `docs/NORTH_STAR.md`. Las enmiendas se citan por su nombre (A4 es `AMENDMENT_HOLDOUT-A4_2026-10-22.md`, y así).
- **[D-AAAAMMDD]** es `docs/DECISIONES_AAAAMMDD*.md`: decisiones de Nico registradas, que no son enmiendas del North Star pero rigen.
- El §8 lista siete puntos abiertos: el primero (si este texto pasa a ser el North Star) es de Nico; los otros seis traen una lectura recomendada según el North Star, sin cambiar ninguna regla.

## 1. Objetivo y jerarquía

**Objetivo final:** encontrar edges válidos y aplicables en el mercado, mediante algoritmos que a través de la rentabilidad permitan
obtener ganancias en las cuentas donde se aplican. [NS]

**Jerarquía para priorizar cualquier tarea o trade-off** [NS]:
1. Expectativa económica NETA (después de comisiones, spread y slippage).
2. Validez fuera de muestra (holdout sellado, sin data snooping).
3. Robustez estadística (MCPT, PBO, DSR/SPA, walk-forward, sensibilidad).
4. Ejecutabilidad real (feed en vivo, fills realistas, latencia, reglas completas, kill switch).
5. Control de riesgo (drawdown tolerable, despliegue con riesgo mínimo).
6. Paridad, determinismo, trazabilidad y visor, como medios para 1–5.

**Recordatorios** [NS]: un indicador con paridad exacta, una zona bien almacenada o un backtest positivo no son un edge si no
sobreviven selección, costos, OOS y ejecución. El progreso se mide por cuánto se acerca un edge neto, robusto y operable, no por
infraestructura. No se promete rentabilidad futura.

**Target-free** [NS]: aplica a la construcción técnica de indicadores. El research de estrategias sí usa retornos y P&L, pero bajo
pre-registro, presupuesto, corrección por múltiples pruebas y holdout sellado.

## 2. Qué es un edge válido y cómo se promueve

**Cuatro clases de validez, en orden y sin saltos** [NS]: técnica (lineage, as-of, identidad, paridad, determinismo), estadística
(sobrevive múltiples pruebas, walk-forward y sensibilidad, contando todas las variantes), económica (neto positivo con costos
desglosados, sin colapso en escenario adverso) y aplicabilidad (ejecutable en vivo con reglas completas, paridad research↔live,
paper/shadow).

**Cadena de estados** [NS]: idea → technically_valid (G0) → exploratory_candidate (G1) → statistically_supported (G2) →
economically_viable (G3) → holdout_confirmed (G4) → paper_validated (G5) → live_candidate; o retired/failed. Gates definidos antes de
ver resultados (`docs/edge_validation_contract.md`). `EDGES_DISCOVERED.md` exige ≥ statistically_supported y paridad exacta propia;
`LIVE_CANDIDATES` exige ≥ paper_validated. Un resultado negativo se registra, no relaja gates ni abre el holdout.

**G2 tiene una sola definición ejecutable** [G2-A1]: `g2_decision.G2ValidationDecision.passed`. El gate de robustez es el intervalo
bootstrap estacionario-t por sesión con extremo inferior > 0 (`PrimaryCI`); la concentración temporal (ex `mcpt`) es diagnóstico, no
gate. DSR ≥ 0,95 con el método autorizado por hash.

**Multiplicidad y tamiz** [D-20261102, D-20261103]: el tamiz nomina con FDR q 0,10 (también para el control de ruido del preflight);
el t por operación usa cola t de Student con n−1 grados de libertad. Cada prueba se cuenta en el registro global antes de correr.

**Estabilidad y canastas** [D-20261108, D-20261126]: la unidad de evidencia es la sesión; la estabilidad se mide en sub-bloques
independientes del desarrollo. Se prefieren canastas de reglas poco correlacionadas y de varios activos, con curvas lo más estables
posibles, antes que la mejor regla aislada.

### 2.1 Edges de régimen: un edge no tiene que haber funcionado siempre [Nico, 2026-12-12; ATJ-24]

**Criterio de Nico** (chat, 2026-12-12): «no necesariamente un edge tiene que haber funcionado siempre», y se aplica a toda evaluación
donde corresponda (generadores, banco de eventos, canastas, cartera y forward), no sólo a una campaña. Ya lo decía ATJ-24
(`docs/research_funnel_playbook.md`, Nico, 2026-10-22: «el pasado no mata; lo reciente no se elige a posteriori») y lo aplicó T-REGIMEN
(`docs/research/t_regimen_20261118/`). Un edge de régimen es uno que gana dentro de un período o de una condición de mercado y no fuera.
Que pierda fuera del régimen no lo refuta; lo que se le exige es esto:

1. **El régimen se declara antes de mirar el P&L**, de una de tres formas: una ventana fija en el manifiesto (canal `reciente` de
   ATJ-24); un quiebre ubicado sin elegirlo a mano (sup-F con recorte, con p por permutación que incluye la búsqueda sobre todas las
   fechas posibles, como en `t_regimen_20261118/PROPUESTA.md` §2); o una condición causal medida antes de la sesión (as-of), por ejemplo
   gamma o volatilidad del cierre previo. Elegir la ventana donde algo gana después de ver el resultado es data snooping y no cuenta.
2. **Estabilidad dentro del régimen**: se mide en sub-bloques independientes del régimen (años o bloques de sesiones, como pide
   D-20261108), con la ganancia repartida y no concentrada en un bloque; y con meseta de parámetros y PBO por CSCV dentro del régimen.
   Los umbrales se fijan en el pre-registro; el antecedente es T-REGIMEN (`REGIMEN_ROBUSTO` si hay meseta y PBO < 0,3;
   `SOBREAJUSTE_PROBABLE` si PBO > 0,5 o menos de la mitad de las variantes positivas).
3. **Explicación, si existe**: el mecanismo se prueba con una sola prueba direccional pre-registrada, que cuenta en el registro. Si no se
   encuentra mecanismo, el edge queda como «régimen sin mecanismo»: no lo mata, pero se dice así en el resultado y en el tamaño que se
   proponga (antecedente: prueba 3 de `t_regimen_20261118/PROPUESTA.md`).
4. **Regla de corte fijada antes de operar o seguir en papel**: corte por drawdown y futilidad con e-proceso
   (`edgelab/funnel/secuencial.py::EProceso`, válido mirando cuando sea), calibrados al nivel medido dentro del régimen. Se publica cuánto
   tarda en detectar el fin del régimen y la tasa de falsa alarma, y el tamaño se elige para que la caída hasta el corte sea tolerable en
   la cuenta. Suspender no es refutar: se revisa el mecanismo antes de volver. Antecedente: `t_regimen_20261118/VIGILANCIA.md`.
5. **Conteo de pruebas, para no inflar falsos positivos**: cada definición de régimen que se prueba para una regla (cada ventana, cada
   condición, cada búsqueda de quiebre) cuenta como prueba en el registro global antes de correr, y entra en la misma familia con BH
   q 0,10 (§2). La búsqueda de quiebre cuenta como una sola prueba sólo si su p ya incluye la búsqueda sobre todas las fechas (sup-F o
   permutación); probar varias ventanas a mano cuenta cada una. Fuera del régimen los datos son descriptivos: no matan y tampoco suman
   evidencia a favor.
6. **La lectura sigue siendo la de §3, dentro del régimen**: la Pregunta 1 (¿gana?) se mide en meses del régimen no usados para elegir;
   la Pregunta 2 (¿de dónde?) compara contra la exposición más simple en el mismo régimen, porque un régimen alcista puede explicar sólo
   el lado. La confirmación de que el régimen sigue es lo más reciente sin usar y el forward, con las reglas del holdout de §4.

## 3. Cómo se lee una prueba: dos preguntas [LECTURA-A1]

Toda corrida nueva con desenlaces declara y lee por separado:

- **Pregunta 1, ¿gana?** Neto contra cero (en exceso de caja si es un ETF) en meses no usados para elegir, con BH q 0,10 sobre la familia.
  Estados: GANA, NO_GANA (sólo con potencia: IC 90 % del Sharpe anual por debajo de 0,30), NO_CONCLUYENTE (se publica el MDE) y TRIAJE
  (datos ya usados para elegir; nunca promueve).
- **Pregunta 2, ¿de dónde?** Contra placebos de dirección y de momento con el mismo lado, y contra la exposición equivalente más simple:
  ACIERTO, LADO o EXPOSICION. Clasifica, no mata.
- **Decisión** (`edgelab/research/lectura_dos_preguntas.py`): OPERAR_REGLA, OPERAR_LO_MAS_SIMPLE, FORWARD_REGLA,
  FORWARD_LO_MAS_SIMPLE, DESCARTAR o TRIAJE. Cada pregunta cuenta como prueba (k = 2 por familia).
- Todo pre-registro nuevo lleva las líneas «Pregunta 1:» y «Pregunta 2:», y todo RESULTADO nuevo la línea «Lectura en dos preguntas:».
  El placebo de momento trunca en el stop cuando la regla lo tiene.
- No reabre veredictos de campañas ya pre-registradas.

## 4. El holdout

**Frontera única** [NS, A4]: desde la sesión CME del 2026-10-01 (apertura 2026-09-30 17:00 CT = 22:00 UTC), a futuro, para todos los
instrumentos y todo tipo de dato. Fuente única en código: `edgelab/holdout.py`. La frontera es un sello, no un cursor: sólo la mueve una
enmienda firmada por Nico, nunca un cambio de código (regla 95, INC-006).

**Prohibido** [NS]: usar el holdout para elegir dirección, entradas/salidas, thresholds, bar_spec, costos o candidatos.
**Permitido** [NS]: validaciones target-free (paridad, determinismo, geometría, integridad, visor).

**Particiones del desarrollo:**
- **Campañas nuevas que declaran `"particion": "A5"`** [A5]: en cada año desde 2006, una permutación fija (semilla
  `EdgeLab-HOLDOUT-A5-v1`) asigna 7 meses a DESC, 2 a REP y 3 a HOLDOUT, con embargo de una sesión a cada lado de cada mes HOLDOUT.
  DESC elige, REP replica pistas, y se abren todos los meses HOLDOUT de la familia a la vez, a N fijo, con plan de potencia previo.
  Confirma con p ≤ nivel LORD++ de la familia, media > 0 y estabilidad (positiva en ≥ 60 % de los años con operaciones y ningún tercil
  de volatilidad en contra significativo). No rige para familias con linaje en meses ya gastados.
- **El tramo TERMINAL** (≥ 2026-10-01) [A5]: deja de confirmar; vigila que la ventaja siga viva (e-proceso, futilidad) y gobierna el
  tamaño. Lo lee sólo el runner pre-registrado [A6].
- **ES y NQ con las particiones anteriores** [A3, recogida en NS]: descubrimiento hasta 2026-03-31 y réplica abr–sep una vez por familia.
  Para el resto de instrumentos, todo lo anterior al 2026-10-01 es desarrollo y la réplica se pre-registra antes de mirar [A4].
- **Preguntas condicionadas por climas L2** [A3, adenda]: abr–sep es desarrollo target-free y la confirmación es desde octubre.

**Aperturas** [NS, A5, A6, D-20261020]:
- Regla base: una apertura por familia (por candidato en el texto del NS), registrada antes de leer, con regla congelada, sólo datos del
  holdout y auditoría. El resultado confirma o refuta; nunca se usa para elegir, ajustar ni reintentar.
- **Relectura por integridad** [A6-1]: hasta 2 relecturas por familia, sólo si la versión nueva sale de una corrección registrada en
  `config/errores_afectados.json` antes de leer. La i-ésima lectura se prueba a α / 2^(i−1) y entra al libro de evidencia con `h` + 0,15
  por lectura anterior. Se opera la versión corregida, nunca la que mejor salió.
- **Lectura informativa sin potencia** [A6-2]: permitida si el pre-registro declara que sólo alimenta la posterior del libro de
  evidencia, sin veredicto ni cambio de tamaño. Cuenta como la apertura de la familia.
- **Apertura combinada** [A6-3]: familias del mismo mecanismo con una prueba combinada declarada antes y potencia combinada ≥ 0,8;
  individuales con BH q 0,10 dentro del grupo. Consume la apertura de cada una.
- **Quién aprueba la apertura** [D-20261020, D2]: el agente, con el protocolo en código (`edgelab/autopilot/holdout_apertura.py`):
  candidato con auditoría conforme, regla congelada, sólo holdout, una apertura registrada en `holdout_aperturas.jsonl`, más todo lo de
  cualquier corrida. Cambiar el protocolo de apertura sigue siendo sólo de Nico.

## 5. Pre-registro, corridas y quién decide

- **Pre-registro antes de mirar** [NS]: todo manifiesto de campaña cita el hash del North Star; toda plantilla generadora incluye
  «justificación económica» y «cómo podría refutarse».
- **Las corridas las aprueba el agente** [D-20261020, D1]: pre-registro committeado y publicado antes de lanzar, chequeos mecánicos,
  doble revisión (dos modelos), guardas de holdout y archivos protegidos, registro global de pruebas, alpha-investing y auditoría
  post-corrida.
- **Sólo humano (Nico)** [D-20261020; AUTONOMIA-A1 (d)]: cambiar gates, FDR, mandato, archivos protegidos, el protocolo de apertura
  del holdout o la semántica de validación; operar con dinero real.
- **Ninguna salida de un LLM es evidencia** [AUTONOMIA-A1 (b)]; un hallazgo del agente es exploratorio hasta replicarse en datos no
  usados [AUTONOMIA-A1 (e)]. (Ver §8: AUTONOMIA-A1 sigue en estado PROPUESTA.)
- **Búsqueda a ciegas congelada** [plan del 2026-12-11]: hipótesis con antecedente antes que barridos.

## 6. Integridad de resultados

- Un error de integridad se registra como K en `config/errores_afectados.json` con las carpetas afectadas; mientras una carpeta figure
  ahí, sus cifras no sostienen evidencia ni ejecución (`tests/test_errores_afectados.py`). Guía de K66–K72:
  `docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md`.
- Corregir la cuenta de un resultado ya leído con la misma regla y los mismos datos es corrección de integridad, no una apertura nueva
  [D-20261208, decisión 5].
- Para que una corrección marque sola lo afectado: `python tools/grafo_integridad.py afectados K<n>` (resultado ← datos ← código, con
  sellos por hash en `config/integridad/sellos.json`). Proponer, no decidir: el registro lo actualiza quien firma el K.

## 7. Rituales y prioridades

- Todo checkpoint de turno termina con «Aporte al referente: …» [NS].
- **F9 (nuevos indicadores) pausada** hasta una campaña formal sobre los 5 indicadores existentes [NS]. (Ver §8.)

## 8. Decisiones abiertas

Este borrador encontró siete puntos donde el texto vigente y la práctica no coinciden, o donde unir los documentos exige elegir. La
primera es sólo de Nico: cambiar el North Star exige su firma. Las otras seis tienen una respuesta recomendada que sale del propio
North Star (su jerarquía: lo firmado manda, y una enmienda firmada posterior prevalece sobre el párrafo que modifica). Ninguna
respuesta cambia una regla ni un archivo de gobierno: dicen cómo leer lo que ya está firmado. Donde llevarla al texto del North Star
cambiaría la semántica de validación, queda marcado que eso necesita la decisión explícita de Nico.

1. **¿Este texto pasa a ser el North Star?** *Decisión de Nico, sin respuesta recomendada.* Si sí, el cuerpo cambia de hash: hay que
   firmar una enmienda, actualizar la autocita, `tests/test_north_star_hash.py` y cada documento rector que cita el hash. Si no, este
   archivo queda como guía de lectura y el North Star sigue con sus enmiendas aparte. Mientras no decida, rige lo segundo.
2. **Firewall del North Star desactualizado frente a A5 y A6.** El NS dice «una sola apertura por candidato» y no menciona los bloques
   A5 ni los tres permisos de A6.
   *Recomendado:* no tocar el párrafo ahora. A5 y A6 están firmadas y son posteriores, así que ya prevalecen; esta guía (§4) y
   `AGENTS.md` remiten a ellas. Reescribir el párrafo cambia el hash y la semántica del firewall, y va junto con la decisión 1.
3. **AUTONOMIA-A1 sigue PROPUESTA.** Se firmó en el chat el 2026-10-16 pero su propio texto dice que no rige hasta entrar al North Star.
   *Recomendado:* dejarla como está, PROPUESTA y sin efecto, y leer las delegaciones del agente desde D-20261020, que sí está firmada y
   cubre lo mismo (aprobar corridas y aperturas). No se archiva ni se borra: queda como antecedente de D-20261020.
4. **«Por candidato» o «por familia».** El NS dice una apertura por candidato; A5, A6 y D-20261020 hablan de familia y linaje.
   *Recomendado:* para lo que cubren A5 y A6, leer «familia y su linaje», porque son enmiendas firmadas posteriores; fuera de ellas
   sigue «por candidato». Unificar la palabra en el North Star cambia la semántica de validación: necesita la decisión explícita de
   Nico.
5. **F9 pausada.** El NS la pausa hasta una campaña formal de descubrimiento sobre los 5 indicadores existentes.
   *Recomendado:* sigue pausada. Este borrador no encontró en `docs/research` un resultado que se presente como esa campaña, y abrir
   indicadores nuevos agranda el espacio de búsqueda, que es justo lo que el congelamiento de la búsqueda a ciegas (punto 6) intenta
   achicar. Si alguien encuentra esa campaña, la pausa se levanta citándola, sin enmienda.
6. **Búsqueda a ciegas congelada.** Hoy vive en el plan del 2026-12-11.
   *Recomendado:* que quede como decisión de etapa, no como doctrina. Ya está hecha cumplir en código (`config/congelamientos.json`,
   `edgelab/autopilot/generate.py::busqueda_ciega_congelada`, `tests/test_congelamiento_busqueda_ciega.py`) y se apoya en una tasa
   base medida (`docs/research/tasa_base_fuentes_20261211`), que puede cambiar. Es coherente con el North Star, que ya exige
   «justificación económica» y «cómo podría refutarse» en toda plantilla generadora.
7. **G2-A1 cita un hash viejo del North Star** (`21bb3b01…`).
   *Recomendado:* dejarla como está. Es el hash vigente cuando se firmó, igual que en INC-007; corregir un documento firmado le cambia
   la historia. Los documentos rectores de hoy citan el hash vigente y un test lo verifica.

## 9. Historia (lo que quedó sin efecto y por qué)

- **HOLDOUT-A1** (2026-09-26): exploración ≤ 2026-03-31 más jul–sep; reserva abr–jun; holdout desde el 2026-10-01 sólo para ES.
  Superada por A2 y A3.
- **HOLDOUT-A2** (2026-09-27): eliminó la reserva y puso todo como exploración. Superada por A3 para ES y NQ.
- **HOLDOUT-A3** (2026-09-27): partición descubrimiento / réplica / holdout para ES y NQ. Sigue vigente para esas familias; su frontera
  quedó absorbida por A4.
- **Fronteras parciales** (holdout jul–dic para el resto de instrumentos, L2 desde el 2026-11-01): reemplazadas por la frontera única
  de A4. Las aperturas exploratorias sobre jul–sep quedan como historia.
- **STOP antes de correr búsqueda sobre retornos** (OK humano por manifiesto): reemplazado por D-20261020.
- **`mcpt` como gate de G2** y `DSR_MIN = 0`: reemplazados por G2-A1.
- **Lectura de una sola pregunta** («pierde contra el placebo» como «no hay edge»): reemplazada por LECTURA-A1 para corridas nuevas.
- **Holdout terminal como confirmación**: para campañas A5 pasa a vigilancia y tamaño.
- **Leer años negativos fuera del régimen como descalificantes** (respuestas del 2026-11-18 sobre T): contradecían ATJ-24; quedan
  reemplazadas por §2.1.

## 10. Fuentes leídas

`docs/NORTH_STAR.md`; `docs/incidents/AMENDMENT_G2-A1_2026-08-10.md`, `AMENDMENT_HOLDOUT-A1_2026-09-26.md`,
`AMENDMENT_HOLDOUT-A2_2026-09-27.md`, `AMENDMENT_HOLDOUT-A3_2026-09-27.md`, `AMENDMENT_HOLDOUT-A4_2026-10-22.md`,
`AMENDMENT_HOLDOUT-A5_2026-11-17.md`, `AMENDMENT_HOLDOUT-A6_2026-12-09.md`, `AMENDMENT_LECTURA-A1_2026-12-08.md`,
`AMENDMENT_AUTONOMIA-A1_2026-10-16_PROPUESTA.md`; `docs/DECISIONES_20261016.md`, `docs/DECISIONES_20261020.md`,
`docs/DECISIONES_20261102_PREFLIGHT_RUIDO.md`, `docs/DECISIONES_20261103_COLA_T_FDR.md`, `docs/DECISIONES_20261108.md`,
`docs/DECISIONES_20261126.md`, `docs/DECISIONES_20261208.md`; `docs/research/HANDOFF_PLAN_NICO_20261211.md`;
`docs/research_funnel_playbook.md` (ATJ-24, ATJ-25); `docs/research/t_regimen_20261118/` (PROPUESTA, PREREGISTRO, RESULTADO, VIGILANCIA).

Aporte al referente: junta en un solo lugar qué cuenta como evidencia y cómo se abre el holdout hoy, deja una lectura recomendada para seis
de los siete puntos abiertos y deja para Nico el único que cambia el North Star.
