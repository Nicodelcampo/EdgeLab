# Qué está desconectado en EdgeLab y qué empalmar primero

Estado: INFORME DE SUBAGENTE (2026-12-24). Insumo de `EXPLORACION.md`; propuestas sin aprobar.

Árbol revisado: rama `motor/fichas-20261221`, HEAD `ce32445a4`. Rutas relativas a ese árbol. Marcas: **[V]** verificado (lo corrí o lo leí en el código), **[S]** supuesto o estimación.

## 0. Conclusión

La mitad de investigación (idea → ficha → factor → REP) está casi toda conectada. **La cadena se corta después de tener la ventaja**: de las operaciones a la cuenta, del robot a la comprobación, y del papel de vuelta al repo.

1. Nada en el repo lee el CSV del robot de T+R+Z, la apuesta principal. Además ese CSV se borra cada vez que el robot reinicia.
2. La boleta diaria del Núcleo 3P no puede emitir ningún día vivo.
3. El motor de fichas calcula las operaciones y las tira.
4. En las carpetas donde deberían estar, no hay ninguna salida de seguimiento en vivo del Núcleo 3P.

## 1. Tabla eslabón por eslabón

| Eslabón | Módulo real | Entrada → salida | Estado |
|---|---|---|---|
| Idea → antecedentes | `cli_workflow.py:129` `cmd_buscar`; `fichas.py:199` `ya_medidas`; `memoria_activa.py:94` | texto → texto | **CONECTADO, pero por palabras.** Las colisiones sólo miran NO_REPETIR (`:91`), con 4 palabras comunes y 45 % de cobertura (`:123`) [V] |
| Matriz: recorrido contra costo | `research/matriz.py:15-17`; `cmd_matriz` `:204`; `cmd_movimiento` `:195` | tres CSV fijos → tabla | **CONECTADO en lectura** [V] |
| Ficha / explorar | `sdk/fichas.py:216`; `cmd_explorar` `:231` | FICHAS.json → MEDIDAS.json, TABLA.md, índice | **CONECTADO**; corre en la nube: 34 fichas de ES en 19 s [V] |
| Operaciones en formato común | `fichas.py:166` y `:218`; `regla_fija.py:20` y `:74` | tabla `fecha, bloque, clase, bruto, costo, R, R_adv, stop` | **ROTO al explorar**: se calculan y no se guardan. `confirmar` y `regla_fija` sí las guardan [V] |
| La matriz se alimenta sola | `docs/research/matriz_examen_20261222/reunir.py`, `estados.py` | pickles en `E:/` | **FALTA**: no hay función de alta; las capas de estrategias y relaciones no están en el CLI [V] |
| Factor | `sdk/cierre_campana.py`, `research/factores.py` | LECTURA.json → FACTORES.jsonl | **CONECTADO**; `siguiente` es texto libre [V] |
| Potencia | `cmd_potencia` `:249` | t y meses tecleados | **A MANO**: no lee la campaña ni las variantes probadas [V] |
| Confirmar en REP | `fichas.py:248`, `cmd_confirmar` `:241` | carpeta → RESULTADO.json, OPS | **CONECTADO** [V] |
| HOLDOUT | `holdout.py`, `registrar_apertura_a6` | permiso → lectura única | **A MANO, y así debe ser** |
| Libro de evidencia | `tools/vias_rentabilidad.py:258` `fusionar_resultados_limpios` | `muestras_limpias` en RESULTADO.json → libro | **A MEDIAS**: la función existe; el alta sigue a mano [V] |
| EDGES_PROBABLES | `tools/edges_probables.py` | libro + config → .md | **CONECTADO** [V] |
| Cuenta prop | `propfirm/cuenta.py:79`; `cmd_cuenta` `:161` | serie diaria con mínimo del día, 200+ días → tabla | **A MANO en la entrada**: nadie pasa operaciones a serie diaria; cada campaña lo reescribe [V] |
| Boleta | `live_swing/senales.py:54`; `tools/boleta_diaria_nucleo3p.py` | fecha → órdenes | **ROTO**: error para toda fecha ≥ 2026-10-01 (`:67`); cripto devuelve un texto fijo sin monedas ni pesos (`:121`) [V] |
| Robot NT8 | `nt8/strategies/*.cs` | barras → CSV local | **A MANO**: cada robot con su formato [V] |
| Robot MT5 | `EdgeLabTRZ_US100.mq5`, `FS_CoordinatorAndAdapter.mqh:161-177` | barras → `EdgeLab_TRZ_US100.csv` | **ROTO al reiniciar**: ver §2 [V por lectura] |
| Robot cripto | `cripto_ejecutor_repeg.py` | objetivo → órdenes simuladas | **DESCONECTADO** de cualquier señal [V] |
| Robot ↔ Python | `ftmo_us100_trz_20261223/paridad.py`, `senales_nt8.py` `comparar`, `nt8_cartera_paridad.py`, `verify_mt5_numerical_parity.py` | cada uno lo suyo | **FALTA uno general**; ninguno lee el CSV de T+R+Z en MT5 [V] |
| Papel y e-proceso | `tools/forward_*.py`, `edgelab/cartera/{ficha,papel,ciclo}.py` | kernels privados y ritual manual | **A MANO y atrasado**: `regimen_forward` lleva 31 días [V] |
| Vuelta a la matriz | — | — | **FALTA** [V] |

`forward_mensual.py:133` usa la fecha del archivo en disco. En una copia recién bajada del repo eso da "al día" sin serlo [V].

## 2. Dónde se corta cada ventaja

### A. Las que ya tienen evidencia

| Ventaja | Señal | Operaciones | Cuenta | Robot o boleta | Papel | **Se corta en** |
|---|---|---|---|---|---|---|
| Núcleo 3P: IBS YM/RTY | sí | sí | swing, a mano | boleta rota | sin salidas | **boleta** |
| Núcleo 3P: TEMPORADA_INTL4 | sí, con datos en `E:` | no halladas en sus dos carpetas | no hallada | boleta rota | sin salidas | **datos y boleta** |
| Núcleo 3P: CRIPTO_COMBO | sí | series diarias y mínimos de 1 h | sí, HyroTrader | sólo un texto fijo | sin salidas | **pesos por moneda** |
| IBS < 0,10 con límite 0,25 U | sí, en su script | sí, formato común | sí, LucidFlex | **ninguno** | ninguno | **robot** |
| IBS NQ | sí | sí | con la canasta | ninguno propio | ninguno | **robot** |
| Carril 2 (VZ y EVRP) | sí | sí | a mano | robot NT8 | CSV local | **lectura del CSV** |
| ORB NQ con contexto | sí | sí | a mano | robot NT8; 815 de 817 iguales según su `PAPEL.md` | listo para cargar | **lectura del CSV** |
| RQ5 | sí | sí | a mano | robot NT8 | CSV local | **lectura del CSV** |
| PRE_FOMC | sí | sí | a mano | no hallado | ninguno | **robot** |
| Primas, OFI, macro | sí | series diarias | sin comprobar | no hallado | ninguno | **boleta de rebalanceo** |

### B. Las principales en estudio

| Ventaja | **Se corta en** |
|---|---|
| T+R+Z en FTMO US100 | **Comprobación del robot.** Operaciones y referencia (`robot.pkl`) sólo en `E:`. El robot MT5 nunca se corrió en el probador |
| PÁNICO | **Señal**: vive en `libro_de_razones_20261223/panico.py`; no está en `SENALES` ni guardó operaciones |
| Noche arriba / día abajo | **Señal**, igual que PÁNICO |
| V con contexto | **Señal**, igual que PÁNICO |
| ID08 (VIX9D) | **Operaciones**: la señal sí está en `SENALES` |
| Cripto FC84 | **Datos en la nube y ejecución.** Hay serie diaria DESC |
| Cripto K4H10 8H | **No debería avanzar**: ver la contradicción abajo |

### Tres fallas concretas

1. **El CSV del robot MT5 se pisa.** `FS_CoordinatorAndAdapter.mqh:166` abre con `FILE_WRITE` sin `FILE_READ`, que en MQL5 vacía el archivo. Tampoco fuerza el guardado por operación: recién cierra en el destructor (`:440`). Un reinicio durante las 20 ruedas de prueba borra lo anterior. [V por lectura; no lo corrí en MT5]
2. **El registro se contradice en cripto.** `F-S2I-NEON-CRIPTO-HYRO-4H8H` sigue como PISTA_VIVA y el panorama propone leer REP. `F-CRIPTO-8H-NEON-COSTO-Y-RELOJ` dice "No gastar REP en esa regla": con 10 pb por lado baja a 1,04 y 1,18, y con otro reloj a 0,73 y 0,18. Las dos están vigentes. [V]
3. **`doctor-datos` se equivoca en la nube.** `inventario_datos` (`sdk/datos.py:28`) no usa `raiz_datos()` (`:23`). Dice que faltan los futuros de un minuto, y están. [V]

## 3. Huérfanos y duplicados

### Huérfanos
- 619 módulos en `edgelab/`; 158 se alcanzan desde el CLI. Noventa no tienen importador de producción (13.705 líneas) y 76 de ellos tampoco se ejecutan solos. [V; el grafo no ve toda carga dinámica]
- **Congelados, no tocar:** `research/luximb_*`, `intento_fallido_*`, `gen/indices1_*`, `u1_*`.
- **Infraestructura sin uso:** `edge_factory/orchestrator`, `external/{kronos,causality,feasibility,mock}`, `edge_brain/eligibility`, `funnel/eligibility`, `autopilot/optimizer`, `data/{contract_session_gate,continuous_contract}`, `stats/{fixed_b,estimando_diario}`, `research/{gestor_canastas_regimen,surface_optimizer,explore,nulls}`, `discovery/{escenarios_realistas,frontera_lectura,reto_pares}`.
- **Útiles y mal conectados:** `cartera/{ficha,papel,ciclo}.py`, `tools/datos.py` (baja los datos, pero ni `inicio` ni `doctor-datos` lo nombran), `cripto_ejecutor_repeg.py`.

### Duplicados

| Función | Canónico | Vivos que compiten | Históricos |
|---|---|---|---|
| Cuenta con piso por saldo | `propfirm/cuenta.py` | ninguno necesario | `_sim_hyro` (igualado por test), `simulador_challenges_propfirm.py`, `sim_ftmo_100k` |
| Cuenta intradía con piso móvil (Lucid) | **No hay uno declarado.** Propongo `tools/cartera_lucid.py:154`, del que cuelgan los análisis del IBS límite | `lucid_canastas.py:28`, `lucid_plan.py`, `motor_prop_retiros.py` | `optimizar_cartera_v2.py`, `cartera_operativa_20261127.py` |
| Bootstrap y BH | `sdk/stats.py` (87 importadores); `stats/bootstrap_estacionario.py` para bloque óptimo | — | 75 herramientas con uno propio |
| IBS | `sdk/senales.py` | `live_swing/senales.py:24` | 21 herramientas |
| ATR | **No hay uno**: `sdk/datos` y fichas usan definiciones distintas | esas dos | 39 herramientas |
| Cargadores | `sdk/datos.py` | `cargar_sesiones_dukascopy_m1`, con ruta `E:` fija | 127 herramientas |

Sólo 53 de 1.153 herramientas usan el SDK. **No hay que migrarlas**: sostienen resultados cerrados. Alcanza con exigirlo en lo nuevo.

## 4. Empalmes, por valor

Tamaños en líneas estimados [S]. Los tres primeros destraban ventajas concretas.

### 1. Comprobador único robot ↔ Python
- **Destraba:** T+R+Z (apuesta 1), ORB con contexto, Carril 2, RQ5.
- **Problema:** el criterio del panorama es ≥ 95 % de entradas iguales y ≤ 1 pb de costo extra. Hoy nada lo calcula sobre el CSV del robot.
- **Archivos:** nuevo `edgelab/research/paridad_robot.py`; subcomando en `cli_workflow.py`; `FS_CoordinatorAndAdapter.mqh:161-177`.
- **Diseño:**
  - `leer_robot(ruta, formato) -> DataFrame[fecha, modulo, lado, t_entrada_ny, precio_entrada, riesgo, precio_salida, R]`
  - `comparar(robot, ref, tol_min=2) -> dict(entradas_iguales, faltan, sobran, costo_extra_pb, dif_R, veredicto)`
  - `python -m edgelab paridad <csv> --formato mt5|orb_nt8 --referencia <OPS.csv.gz>`
  - Robot: abrir en modo agregar, ir al final, escribir encabezado sólo si está vacío y `FileFlush` por fila.
  - Referencia: exportar `robot.pkl` desde la PC de Nico, sólo DESC, con hora y precio de entrada.
- **Base a reutilizar:** la lógica de `ftmo_us100_trz_20261223/paridad.py`. Para NT8 ya existe además `EdgeLabSignalReplay.cs` con `senales_nt8.py comparar`, que repite señales y mide llenados.
- **Prueba:** CSV sintético con 100 entradas, 4 faltantes, una corrida 5 minutos y 0,8 pb de costo; debe dar 95 % y aprobar. Con una más corrida, debe rechazar. Reiniciar el robot dos veces y contar filas.
- **Tamaño:** 120–160 más 10 en MQL5. **Riesgo:** bajo en Python; el cambio MQL5 hay que compilarlo en Windows. Los días ≥ 2026-10-01 necesitan permiso de Nico: el comando debe cortar por defecto.

### 2. Operaciones guardadas y puente a la cuenta
- **Destraba:** ID08 ya; PÁNICO, noche/día y V al hacer el empalme 3; T+R+Z al traer sus operaciones.
- **Archivos:** `sdk/fichas.py:216`, `propfirm/cuenta.py`, `cli_workflow.py:161`.
- **Diseño:**
  - `explorar` escribe `OPS.csv.gz`, sólo filas EVENTO de DESC, con columna `regla`.
  - `serie_diaria(ops, sesiones, riesgo=1.0) -> DataFrame[neto, minimo]`: suma R por día, rellena con cero y resta el peor movimiento en contra (`mae`) más el costo.
  - `python -m edgelab cuenta --ops <OPS.csv.gz> --regla <id> --plan <PLAN>`
- **Comprobado:** guardar EVENTO de 34 fichas ocupa 131 KB; todo, 1.529 KB. El puente corrió de punta a punta en 6 s: IBS10 en ES, 3.024 días, 238 activos, evaluador FTMO sin errores. Es prueba de conexión, no un resultado de la estrategia.
- **Prueba:** tres operaciones a mano, dos el mismo día; comprobar neto, mínimo ≤ neto y días en cero. Repetir una serie ya publicada y exigir igualdad.
- **Tamaño:** 50–70. **Riesgo:** medio. Sumar los peores momentos del día es prudente, no exacto. No sirve para LucidFlex: su piso móvil dentro del día pide orden horario.

### 3. Pasar PÁNICO, noche/día y V con contexto a `SENALES`
- **Archivos:** `sdk/senales.py:435-464`, `tests/test_fichas.py`.
- **Diseño:** una función por señal, misma firma que las actuales. Las canastas usan `unir_patas` (`fichas.py:231`).
- **Prueba:** mismas fechas y lados que el script original en DESC (≥ 99 %), más la prueba de no mirar el futuro que ya existe.
- **Tamaño:** 15–40 cada una. PÁNICO es la más cara: cuenta razones de un libro de señales. **Riesgo:** medio; si no coincide, es otra regla y cuenta como prueba nueva.

### 4. Boleta viva y papel automático de reglas congeladas
- **Destraba:** Núcleo 3P e IBS con límite.
- **Archivos:** `live_swing/senales.py`, `tools/boleta_diaria_nucleo3p.py`, `cartera/papel.py`.
- **Diseño:**
  - Separar `emitir_senal(regla, datos_hasta_ayer)` de toda medición de resultados.
  - Libro que sólo agrega: `emitido_utc, regla, hash_regla, fecha, mercado, lado, tipo_orden, precio, tamaño`.
  - El resultado se completa después, en otro archivo, y de ahí al e-proceso que ya existe.
  - CRIPTO_COMBO debe devolver pesos por moneda o "SIN SEÑAL", nunca `REBALANCEO_ACTIVO`.
- **Prueba:** para fechas DESC, la señal emitida coincide con la operación guardada; cambiar los datos de mañana no cambia la de hoy.
- **Tamaño:** 150–200. **Riesgo:** alto por gobernanza. **Nico debe decidir** si un proceso puede leer precios ≥ 2026-10-01 sólo para emitir señales. Sin eso no se construye.

### 5. Que el agente sepa qué datos tiene
- **Archivos:** `sdk/datos.py:28`, `cli_workflow.py:50` y `:81`, `docs/RELEVO_20261224.md`.
- **Diseño:** `inventario_datos` usa `raiz_datos()`; `inicio` imprime una línea por grupo (presente, parcial, vacío) y sugiere `python tools/datos.py traer`.
- **Hoy en esta nube:** 14 futuros de un minuto (faltan 6J y NKD), VIX, calendario y parte de Dukascopy. Las carpetas `crypto_*` están vacías. El relevo dice que no hay precios: es falso acá.
- **Prueba:** carpeta temporal con un conjunto lleno, uno vacío y uno ausente.
- **Tamaño:** 15–25. **Riesgo:** mínimo. **Es el más barato: hacerlo primero en el tiempo.**

### 6. Próximo paso como acción
- **Archivos:** `research/factores.py`, `cmd_inicio`.
- **Diseño:** campo opcional `accion = {tipo: medir|papel|esperar_datos|decide_nico|cerrado, comando, espera, vence}`. `inicio` ordena por tipo. Aviso si dos factores vigentes de la misma familia se contradicen sobre REP.
- **Hoy:** 210 pistas abiertas con texto libre; cerca de 120 nombran papel. [V, clasificación aproximada por palabras]
- **Prueba:** el caso K4H10 debe disparar el aviso. Ojo: sus familias no coinciden en el registro, así que hay que enlazarlas primero con `reemplaza`.
- **Tamaño:** 40–60. **Riesgo:** bajo si se aplica a lo nuevo y a unas 15 pistas; migrar las 210 no vale la pena.

### 7. Antecedente por contenido
- **Archivos:** `sdk/fichas.py:199`, `cmd_buscar`. Depende del empalme 2.
- **Diseño:** `parecidas(ops, archivo) -> [(regla, coincidencia, exceso_sobre_azar)]`, comparando días y lados, con ±1 sesión y descuento por azar. Guardar señal, mercados, lado y ventana en cada fila del índice.
- **Comprobado con 32 reglas guardadas:** IBS10 en ES encontró primero a IBS10-ES con 84 % de días comunes (75 puntos sobre el azar). PRE_FOMC y C2_VZ no hallaron pariente fuerte (17 y 14 puntos). El buscador actual devolvió familias ajenas para el IBS descrito con palabras.
- **Falla vista:** sin descontar el azar, una regla que opera casi siempre parece pariente de todas (62 % contra PRE_FOMC).
- **Prueba:** esos mismos casos. **Tamaño:** 50–70. **Riesgo:** bajo; debe avisar, no bloquear.

### 8. Conteo de variantes exploradas
- **Archivos:** `sdk/fichas.py`, `cmd_potencia`.
- **Diseño:** `variantes(familia|senal) -> (fichas, conjuntos_de_dias_distintos)`, impreso al explorar, en potencia y en el pre-registro.
- **Comprobado:** en un lote, 34 fichas tenían sólo 11 conjuntos de días distintos. De 75 carpetas de exploración de diciembre, 57 no tienen FICHAS.json: sus variantes no entran en ningún conteo automático.
- **Prueba:** ese lote debe dar 34 y 11. **Tamaño:** 15–30. **Riesgo:** falsa precisión; decir siempre "al menos".

**La matriz que se alimenta sola** queda como agregado del 2: un comando que lea los `OPS.csv.gz` en formato común (hoy 24 de 508 archivos). No acerca un cobro; no va sola.

**Orden de trabajo:** 5 → 1 → 2 → 3 → 8 → 7 → 6; el 4 cuando Nico decida.

**Fuera de empalmes, lo más útil para cobrar pronto:** el IBS con límite tiene señal, operaciones y cuenta, y no tiene robot. `EdgeLabCartera` ya manda órdenes límite, pero sólo las vi usadas para objetivos (`EdgeLabCarteraBook.cs:295`); habría que agregar la entrada límite y la señal IBS. Tamaño sin estimar.

## 5. Qué no construir ahora

- **Más capas, modelos o sugeridores sobre la matriz.** Ya hay tres listas de ideas y 210 pistas abiertas. Faltan cobros, no ideas.
- **Otro simulador de cuenta.** Sobran. Falta alimentar el que existe.
- **Migrar herramientas viejas o borrar huérfanos en masa.** Riesgo de romper evidencia, beneficio nulo.
- **Orquestadores, fábricas o agentes nuevos.** `edge_factory` y `autopilot` ya son ejemplos sin uso.
- **Tableros y visores.** No hay datos vivos que mostrar.
- **Ejecutor cripto con dinero real.** Primero caída dentro de la hora y pesos reales.
- **Ampliar la forja o abrir opciones y gamma.** No sirven a ninguna de las dos apuestas.
- **Un formato universal para los 508 archivos viejos.** Hay 100 esquemas. Convertir sólo los de la sección A cuando se usen.

Regla sugerida: si una herramienta no acorta el camino de una ventaja de §2, no se construye.

## 6. Verificado, supuesto y sin comprobar

**Supuesto:** todos los tamaños; que la referencia `robot.pkl` siga en la PC de Nico; que el orden de empalmes sea el de mayor cobro.

**Sin comprobar:**
- El robot en MT5 y NinjaTrader: no se pueden ejecutar acá.
- Los CSV y el papel que existan sólo en la PC de Nico. "Sin salidas" quiere decir que no están en el repo.
- "Robot no hallado" sale de buscar por nombre en `nt8/`, `mt5/` y `ctrader/`; un robot con otro nombre se me pudo pasar.
- El panorama del 24-dic es una propuesta todavía no aprobada por Nico.

## 7. Dos desvíos míos

1. **Cargué datos sellados sin querer.** Corrí la boleta con fecha 2026-08-14 para ver si funcionaba. `live_swing/senales.py:73` carga DESC, REP y HOLDOUT de YM y RTY. El programa cayó antes de imprimir: no vi ningún valor ni decidí nada con eso, pero incumple la orden de no leer REP/HOLDOUT. No se leyó nada ≥ 2026-10-01. Conviene que el coordinador lo asiente.
2. **Quedó un archivo en el árbol de sólo lectura.** `buscar` generó `docs/research/research_index.sqlite` (27 MB, ignorado por git, regenerable). No lo borré. Los archivos versionados están intactos.

Scripts de comprobación en `scratchpad/agentes/conexion/`: `grafo.py`, `ops.py`, `fichas_ops.py`, `contenido.py`, `puente_cuenta.py`.
