# Evaluador independiente de propuestas de fuentes V1 — plan previo

Estado: PREREGISTRADO, enmienda v2 (2026-12-18) para la segunda auditoría de Astra. La v1 no se corrió; la v2 la reemplaza entera (`VERSION = "evaluador_fuentes_v2"`). El evaluador está listo para que Astra lo audite. No se corrió la evaluación principal: hasta ahora sólo hubo pruebas de ingeniería (tests y un piloto de 3 mundos para medir costo y número de eventos). No se usó ningún resultado neto para fijar nada de este plan.

Frecuencia: no aplica. Es una evaluación de método sobre mundos sintéticos; no se miden operaciones reales.

Lectura en dos preguntas: no aplica. No hay resultado económico. Las dos preguntas de este plan son de método:
1. ¿El detector recupera la fuente correcta (instrumento, exposición, sentido y régimen) sin recibir la respuesta?
2. ¿Con qué frecuencia confirma algo cuando no hay fuente, o cuando la fuente no está en el espacio propuesto?

## Enmienda v2 (tras la primera auditoría de Astra)

Astra corrió la suite (13 aprobados: el test de integración se salta sin los datos m1nt8 locales; aquí corren los 14) y encontró cuatro problemas. Los diez puntos de su pedido y cómo quedan:

| # | Pedido | Cambio | Test de regresión |
|---|---|---|---|
| 1 | Separar columna exacta, mecanismo, dirección y régimen | `adjudicar` registra `columna_exacta`, `recupera_mecanismo`, `recupera_direccion`, `evidencia_regimen` y `regimen_vs_verdad` por separado. Resultado: exacta / parcial / incorrecta / aproximación / empate / falso / abstención. Otra columna nunca es «exacta». | `test_regresion_caso_de_astra_otra_columna_nunca_es_exacta` (su caso: verdad base/cont, elegida compresión/cont, p 0,002, régimen 0,60 → parcial, no exacta) |
| 2 | Compresión sin contraste significativo = indeterminado | `evidencia_regimen = indeterminado`; nunca se adjudica la base por defecto | `test_regimen_separado_de_columna_y_direccion` |
| 3 | Contraste de régimen independiente de la selección | El coordinador genera 8 réplicas aparte (misma fuente, innovaciones nuevas) que el detector no ve; el contraste para adjudicar usa sólo ésas. El de la misma muestra queda como `p_regimen_diagnostico` | mismo test (sin contraste independiente queda indeterminado aunque el diagnóstico dé p bajo) |
| 4 | Régimen plantado vs. observado tras modificar la trayectoria | `plantar` calcula los pesos por punto fijo sobre el mundo ya plantado (hasta 30 iteraciones; registra los pesos usados, `convergio` y `sesiones_distintas`). `confusion_regimen` da la matriz plantado × filtro observado por fuente, sólo en sesiones con eventos de la base | `test_plantar_regimen_por_punto_fijo...`, `test_matriz_de_confusion_de_regimen` |
| 5 | D0830 lunes no es expresable en V1 | Pasa a `fuera` (`F_D0830_ES_cont_lunes`): `admitir` de `proponer.py` sólo acepta `mov` sin filtro, reloj NY y cont/rev; la composición agrega únicamente el filtro de compresión 0,75 | `test_lunes_queda_fuera_de_la_gramatica_v1` |
| 6 | Registrar por separado ausencia, insuficiencia, falta de variabilidad y exclusiones | `estado_columnas`: sin_eventos / insuficiente / sin_variabilidad / elegible por columna y nivel; `exclusiones`: sesiones totales, en bloques DESC y con ATR20 previo finito, por instrumento | `test_estado_de_columnas_por_separado`, integración |
| 7 | No dar HRV por inactiva | Se mantiene y se mide su frecuencia en cada mundo (`ops_compresion`, `estado_verdad`). El diagnóstico de abajo le da 8 operaciones por instrumento con 2 réplicas, así que con 8 podría ser elegible: la afirmación de la v1 era apresurada | — |
| 8–9 | Frontera V2 | Ver la enmienda en `OPUS_DETECTABILITY_FRONTIER_V2.md` (lectura por neto externo; C y D eligen el mismo ranking) | — |
| 10 | Congelar y no lanzar | Congelado en este commit; no se lanzó nada ni se tocó la calibración de Astra | 21 tests |

**Revisión adversarial de la v2 (agente independiente, 2026-12-18) y arreglos, antes de cualquier corrida:**

| Hallazgo | Arreglo | Test |
|---|---|---|
| El punto fijo marcaba `convergio=True` aunque agotara las iteraciones, y la etiqueta `pesos` no eran los pesos usados para plantar | La etiqueta guarda los pesos usados. `convergio` compara esos pesos con los recalculados sobre el mundo devuelto. El tope pasa de 10 a 30 iteraciones (con intensidad 4 hacen falta hasta 14; con 8, hasta 64). Los mundos no convergidos se reportan aparte. | `test_punto_fijo_registra_no_convergencia_y_pesos_usados` |
| `exclusiones` ignoraba el corte en dos mitades de `medir`, que reinicia el ATR: contaba 15 sesiones por instrumento y réplica que no se pueden disparar (3,2 %). Además usaba sólo la primera réplica. | Se calcula con el mismo corte y por nivel (suma de las réplicas del prefijo). | integración |
| En fuentes no propuestas, la compresión de la misma ventana quedaba «parcial» (mejor que la aproximación) y el error de régimen no se registraba | Sólo las propuestas pueden ser «parcial». En las demás: «incorrecta» con `regimen_vs_verdad` = error (compresión confirmada) o fuera_de_gramatica (base). `empate_con_aproximacion` va aparte de `empate_con_verdad`. | `test_fuentes_no_propuestas_y_registro_de_regimen` |
| El p del contraste independiente se perdía en abstención, falso y empate | `p_regimen` se registra siempre que se calcula | mismo test |
| El `generador_viable.py` firmado por el manifiesto es la copia de Astra sin commitear de este worktree; el de HEAD tiene otro hash | `firmas_locales(manifiesto, raiz)` compara cada dependencia. La herramienta de lote debe exigir True en `generador_viable.py` y empaquetar ese archivo. | `test_firmas_de_dependencias_locales` |

**Detectores intercambiables (para la propuesta de Astra).** `mundo_evaluacion(..., detectores={nombre: f(M, N, familias)})` corre varios detectores sobre las mismas matrices anonimizadas y adjudica cada uno por separado; por defecto sólo el actual («C»). `familias_anonimas` da a cada columna una etiqueta de familia (misma exposición, sentido y régimen, distinto instrumento) numerada por orden de aparición en el orden permutado: no revela nombres, ventanas ni la verdad. En el manifiesto V1 todas las familias son de 2 columnas (ES y NQ).

**Diagnóstico de la v2 (2 réplicas, intensidad 2, un mundo por fuente de compresión cont; no es resultado):**

| Fuente | Sesiones con evento base | Plantado y observado | Plantado, no observado | Observado, no plantado | Iteraciones |
|---|---|---|---|---|---|
| D0830 ES compresión | 79 | 3 | 0 | 0 | 5 |
| D0830 NQ compresión | 69 | 4 | 0 | 0 | 5 |
| HRV ES compresión | 52 | 8 | 0 | 0 | 6 |
| HRV NQ compresión | 45 | 8 | 0 | 0 | 5 |
| LNY ES compresión | 180 | 19 | 0 | 0 | 4 |
| LNY NQ compresión | 132 | 16 | 0 | 0 | 4 |

Tras el punto fijo, el régimen plantado y el filtro que ve la regla coinciden en todas las sesiones con evento. Sin el punto fijo (v1) se plantaba con el régimen del mundo original. El costo sube a unos 10–12 s por mundo con 2+1 réplicas en esta PC.

## Insumos y su identidad

Los archivos se copiaron de `C:/Users/Usuario/.codex/worktrees/ipc-l2-repo-audit/EdgeLab/runs/motor/runs/puerta_fuentes` a `runs/puerta_fuentes_copia/`. Esa carpeta está ignorada por git y no se publica.

| Archivo | SHA256 | Verificación |
|---|---|---|
| `candidatos_v1.json` | `c134162dc7854ce10c25a38c8c03abda42bc25a3bb2a5852c8fd8d16d465ac64` | igual al `.sha256` y al valor del prompt |
| `CONTRATO_V1.md` | `3be4e8b6d6abbfce9dddc89710699834682f1320cb069e3b4c33eaecd5f12fc5` | igual a la firma dentro del JSON |
| `PROMPT_OPUS.md` | `f3d73dd313768278a2e6a78df3d9aaf0114ffe9b85c8377a10e2d3de16f83625` | copia de la indicación |

- El JSON tiene `estado` = SOLO_SINTETICO, `head` = 7a52be48c y el árbol de Astra sucio al generarlo (`dirty_start`/`dirty_end` = true).
- Las 9 dependencias firmadas en `firmas` coinciden byte a byte en este worktree y en el de Astra: `generador_viable.py`, `memoria_activa.py`, las plantillas, `no_repetir.json`, `FACTORES.jsonl`, `LINAJES.jsonl` y `proponer.py`.
- `cargar()` rechaza el manifiesto si cambia un byte (test incluido).
- No se modificó el generador, su cola ni los bancos activos.

## Mapa explícito de columnas

`evaluador_fuentes.mapa()` arma una fila por regla en el orden del JSON. Las 24 columnas van grupo por grupo, así que los instrumentos quedan intercalados: 0–3 son D0830 ES, 4–7 D0830 NQ, 8–11 HRV ES, y así. No es 0–11 ES y 12–23 NQ.

Cada fila guarda columna, id, grupo, instrumento, exposición (t0, t1, u, entrada, salida, stop), plantilla madre, régimen (base o compresión) y sentido (cont o rev). El mapa verifica que cada grupo sea exactamente base/compresión × cont/rev de una misma exposición. Cualquier otro filtro, condición o reloj se informa como `Incompatible`; no se improvisa una equivalencia.

## Separación de procesos

1. **Coordinador.** Conoce la verdad: arma el mundo, planta la fuente y guarda la etiqueta aparte. Calcula el régimen con la definición del contrato (ATR5 anterior < 0,75 ATR20 anterior) y código propio, no el del generador.
2. **Medición.** Corre las 24 reglas con `generador_viable.eventos_de` mediante `banco_m1.panel`, sobre los precios del mundo. No recibe la etiqueta.
3. **Detector.** Recibe sólo M (R neto por sesión y regla) y N (operaciones), con las columnas permutadas al azar. No recibe ids, nombres, grupos, intensidades ni semillas del generador; su semilla es fija del evaluador.
   - Busca entre todas las columnas con al menos 30 operaciones. Cada sentido es una columna, así que la búsqueda incluye los dos.
   - Estadístico: máximo z de una cola, con p de familia por nulo de signos de sesión.
   - Ordena las columnas por contenido antes del nulo, para que nada dependa del orden ni de los nombres.
   - Si hay empate, devuelve todas las columnas empatadas y no desempata.
4. **Adjudicación.** Vuelve a los ids originales fuera del detector y compara con el mapa de verdad fijado antes de medir.
   - El contraste de régimen usa sólo la estructura pública del manifiesto (qué columna es la base de cuál).

## Mapa de verdad (ex ante)

| Clase | Fuentes | Columna verdadera | Aproximación |
|---|---|---|---|
| nulo | sin fuente | — | — |
| propuesta | 24, una por columna: misma ventana, instrumento, sentido y régimen | exactamente una; si no es única, `Incompatible` | — |
| no_propuesta (la genera la gramática V1, fuera del manifiesto) | AEU ES rev y AEU NQ cont (admitidas y descartadas por presupuesto en el registro) | ninguna | base con la misma ventana, instrumento y sentido |
| fuera (la gramática V1 no la genera) | D0830 ES cont sólo los lunes; HRV ES cont en expansión (ATR5 > 1,25 ATR20); D0830 NQ cont si la sesión anterior subió; D0830 ES volatilidad sin dirección | ninguna | igual que arriba; la fuente sin dirección no tiene aproximación |

- **La aproximación nunca cuenta como acierto.** Se informa aparte, como «aproximación».
- **No se imputa dirección** a la fuente que no la define: su error de sentido queda «no aplica».
- **Operaciones de compresión = operaciones de la base.** Cada operación de compresión debe ser la misma operación de su base, y se verifica en cada contraste. En el piloto se cumplió en las 12 columnas de compresión.
- **Las dos definiciones de régimen coinciden en el 99,8 %.** El generador calcula el ATR por bloque DESC y el coordinador de forma continua. Coincidieron en 1.678 de 1.682 sesiones con eventos base del piloto; el test exige al menos 95 %.
- **Casos sin eventos.** Una columna con menos de 30 operaciones no es elegible. Si es la verdadera, el mundo cuenta como «propuesta, no activa» y queda en el denominador; nunca se trata como un cero económico. El motivo se registra aparte: sin eventos, insuficiente o sin variabilidad.
- **Reglas equivalentes.** Si dos columnas dan exactamente el mismo z, es un empate. Un empate que incluye la verdad se informa como «empate», no como acierto.

## Qué se registra por mundo

- **Pasos:** fuente, clase, representable (propuesta o no_propuesta), propuesta, activa (`estado_verdad` = elegible), elegida (conjunto empatado con ids originales) y confirmada (p ≤ α). Por nivel y por detector.
- **Resultado:** exacta / parcial / incorrecta / aproximación / empate / falso / abstención.
- **Por separado:** columna exacta, error de instrumento, error de exposición, recupera mecanismo, recupera dirección (None sin dirección), evidencia de régimen (base_elegida / compresion_confirmada / indeterminado) y régimen contra la verdad (consistente / recuperado / no_recuperado / indeterminado / error).
- **Contraste de régimen:** p sobre réplicas independientes (adjudica) y p sobre la misma muestra (diagnóstico del sesgo).
- **Estados y exclusiones:** estados de las 24 columnas, estado y operaciones de la verdad, de la base y de la compresión; exclusiones por instrumento; matriz de confusión del régimen; convergencia del punto fijo por réplica.

**No medido** (el manifiesto no permite distinguirlo):
- Si el generador consideró y descartó las fuentes «fuera»: el registro sólo lista plantillas que vio.
- Ejecución real: el contrato no certifica fills.

## Diseño

- **Mundos:** los del banco DR (`banco_dr.mundo`, régimen amplio). Cada mundo de evaluación apila 8 réplicas nuevas de 958 sesiones para la selección y 8 aparte para el contraste de régimen. Los niveles 2, 4 y 8 réplicas son prefijos del mismo mundo, igual que en Frontera V2.
- **Calibración (semillas propias, antes de la corrida principal):** por exposición e instrumento (6 casos × 20 mundos), la intensidad que da una mediana de z = 3 en la columna verdadera base con 8 réplicas, medida por un oráculo que conoce la columna. Se miden intensidades, no rentabilidades de la búsqueda.
- **Intensidades:** 0,5×, 1× y 2× la calibrada.

| Clase | Fuentes | Mundos por fuente | Intensidades | Mundos |
|---|---|---|---|---|
| nulo | 1 | 300 | — | 300 |
| propuesta | 24 | 8 | 3 | 576 |
| no_propuesta | 2 | 20 | 1× | 40 |
| fuera | 4 | 20 | 1× | 80 |
| **Total** | | | | **996** (+120 de calibración) |

## Multiplicidad

- **Por mundo:**
  - Una prueba de familia sobre la búsqueda completa: el máximo entre hasta 24 columnas elegibles, en los dos sentidos. El nulo de signos controla el error de familia. α = 0,05 principal y 0,01 secundario; 999 sorteos, p mínimo 0,001.
  - Además, como mucho un contraste de régimen condicional (α = 0,05), sobre réplicas que la selección no vio: no hereda el sesgo de selección.
- **Sesgo de selección del contraste en la misma muestra:** se mide (p diagnóstico contra p independiente en los mismos mundos), no se usa para adjudicar.
- **Entre mundos:** no hay multiplicidad. Son réplicas de evaluación. Intervalos de Clopper-Pearson al 95 %.

## Potencia (antes de calibrar)

Operaciones esperadas por columna con 8 réplicas, del piloto sin señal:

| Exposición | Base ES | Base NQ | Compresión ES | Compresión NQ |
|---|---|---|---|---|
| D0830 | ≈ 280 | ≈ 280 | ≈ 55 | ≈ 50 |
| HRV | ≈ 300 | ≈ 220 | ≈ 18 | ≈ 12 |
| LNY | ≈ 520 | ≈ 600 | ≈ 70 | ≈ 45 |

- **HRV en compresión puede quedar justo en el borde de elegibilidad.** El piloto sin señal dio unas 12–18 operaciones con 8 réplicas; el diagnóstico v2 con señal plantada, 8 con 2 réplicas. Se mide en cada mundo; si no es elegible, cuenta como «propuesta, no activa», no como fallo del detector.
- **La compresión es rara en el banco.** Cae en el 7,5 % de los eventos base (126 de 1.682), así que con 1 réplica ninguna columna de compresión es elegible.
- **Umbral del máximo.** Con unas 16 a 20 columnas elegibles, correlacionadas por pares cont/rev, el z que exige el máximo al 5 % es de 2,7 a 2,9.
- **Potencia esperada.** Con la mediana del oráculo en 3, la potencia de elegir y confirmar la columna exacta debería rondar el 50–60 % a 1×, ser casi nula a 0,5× y casi total a 2×.
- **Precisión.** Con 192 mundos por intensidad, ±7 puntos. Con 300 nulos, la tasa de falsos al 5 % se estima con ±2,5 puntos.
- Son estimaciones previas: la calibración fija las intensidades y la tabla final da la potencia medida.

## Costo

- Piloto: 4 réplicas y 24 reglas tardaron 8–10 s por mundo en esta PC, así que 8 réplicas tardan unos 18 s.
- Corrida: con las 8 réplicas de régimen el costo casi se duplica, unos 35 s por mundo. 996 mundos ≈ 10 h en un proceso, o unos 40 minutos en Kaggle (2 cuentas secundarias, 10 kernels). Cada detector extra suma poco (la medición domina).
- La calibración agrega unos 3 minutos en Kaggle.
- Memoria: menos de 2 GB por proceso.

## Discrepancias e incompatibilidades a informar a Astra

1. Ninguna incompatibilidad en el manifiesto: los hashes coinciden, el mapa queda completo y la equivalencia de régimen es del 99,8 %.
2. El banco sintético produce poca compresión: D0830/LNY en compresión sólo son elegibles desde 4–8 réplicas y HRV queda en el borde. Es una limitación de representación del banco, no del manifiesto.
3. `eventos_de` sólo opera en bloques DESC de A5 (7 de cada 12 sesiones) y reinicia el ATR en cada bloque. Las primeras 20 sesiones de cada bloque no generan eventos.
4. El contraste de régimen sobre la misma muestra está sesgado. En la v2 se adjudica con réplicas independientes y el sesgo se mide.
5. El régimen depende de sesiones anteriores, que el plantado modifica. La v2 usa punto fijo; si alguna réplica no converge en 30 iteraciones, queda registrada y se reporta aparte.
6. `medir` corta cada réplica en dos mitades y reinicia el ATR: unas 15 sesiones por instrumento y réplica no pueden disparar (3,2 %). Queda registrado en `exclusiones`.

## Código y reproducción

- `edgelab/discovery/evaluador_fuentes.py`: cargar, mapa, fuentes, plantar, medir, detectar, contraste y adjudicar.
- `tests/research/test_evaluador_fuentes.py`, 24 tests (los 14 de la v1 adaptados, más regresiones v2, estados, matriz de confusión, punto fijo, lunes fuera de la gramática, familias anónimas y detectores enchufables):
  - hash y alteración del manifiesto, y mapa intercalado;
  - filtro sin equivalencia;
  - recuperación con respuesta conocida;
  - invariancia al permutar columnas, también con empates y bajo nulo;
  - uniformidad aproximada del p nulo;
  - elegibilidad;
  - detector igual al reemplazar la verdad;
  - todas las clasificaciones;
  - contraste contra el complemento;
  - integración de la cadena completa en mundos del banco (se salta si faltan los datos locales).
- Pendiente tras la auditoría: la herramienta de lote (reusa el empaquetado de Frontera V2 en `tools/frontera/`) y la corrida.

## Enmienda v3 (segunda auditoría de Astra, 2026-12-18). Congelada antes de correr.

Estado: listo para lanzar; no se corrió ningún mundo de calibración ni de evaluación.

| Pedido | Qué se hizo | Test |
|---|---|---|
| 1. Detectores unificados | `detectores_estandar`: R (λ = 0), V1 (único peso 0,5) y V2 (0; 0,5; 1) usan `para_evaluador`, con los mismos sorteos, semilla, mínimo, condición de mitades y desempate. `detector_actual` es ahora R. La primitiva `detectar` no exige mitades: con el mismo ranking daba p 0,001 donde R da 1. | `test_regresion_detector_actual_exige_mitades_como_los_demas`, `test_detectores_estandar_comparten_todo_salvo_lambda` |
| 2. Fuentes compartidas | `fuentes_compartidas`: por cada exposición base (D0830, LNY, HRV), sólo ES, sólo NQ, ES+NQ igual, desigual (NQ a 0,5×) y opuesta (ES cont, NQ rev). Son 15 fuentes y cada una se reporta aparte, sin promediar. | `test_fuentes_compartidas_y_nulos_dependientes`, `test_plantar_componentes_y_nulo_dependiente` |
| 2. Intensidades sin mirar resultados | Etapa de calibración propia (semillas `[S,0,…]`, 20 mundos por exposición × instrumento): intensidad 1× = ref × 3 / mediana del z del oráculo en la columna verdadera. La evaluación exige ese archivo y guarda su hash. Las propuestas se evalúan a 0,5×, 1× y 2×. | — |
| 3. Familia ≠ instrumento | `adjudicar` registra `recupera_familia`, `recupera_instrumento`, `recupera_direccion`, `recupera_regimen`, `lam_ganador`, `p_maximo`, `p_bloque` y `confirma_sin_senal_en_familia` (confirma la hermana sin señal en una familia parcialmente verdadera, por ejemplo NQ en «sólo ES»). Esa confirmación cuenta como incorrecta, no como acierto. | mismo test |
| 4. Nulos dependientes | `nulos_dependientes`: ES y NQ reciben la misma presión AR(1) (ρ = 0,9, media 0, desvío 1) en D0830 y LNY; 100 mundos cada uno. | — |
| 4. Bloques vs sesión | Cada detector devuelve los dos p: signos por sesión (`p`) y signos por bloques de 5 sesiones (`p_bloque`). Ambos se reportan siempre, declarados ahora. La lectura principal es la de bloques si la tasa de falsos por sesión en nulos dependientes supera 5 % + 2 EE; esta regla se fija antes de ver resultados. | — |
| 4. Calibración separada | 300 nulos de calibración de umbral (`[S,1,…]`) y 300 de evaluación (`[S,2,…]`), distintos. El umbral a igual tasa de falsos se fija sólo con los primeros. | — |
| 4. Incertidumbre pareada | Las comparaciones entre detectores se hacen sobre los mismos mundos: se reportan las discordancias (b = sólo A acierta, c = sólo B) con un intervalo exacto para la diferencia pareada. «56 contra 53 de 1.500» no se lee como ausencia de aumento sin ese intervalo. | — |
| Canal protegido (Astra, parentesco V1) | `V2g` = `protegido(R, V2, α)`: confirma sólo si R y V2 eligen la misma columna única y ambos p ≤ α. Por construcción es un subconjunto de R: es el canal de confirmación. V2 libre queda como canal de exploración. Se conservan las dos salidas. | `test_protegido_es_subconjunto_de_la_referencia` |
| 5. No convergencia | Si alguna réplica no converge, cada detector conserva `resultado_bruto` y su `resultado` pasa a «no_convergio»: nunca cuenta como recuperación. | `test_no_convergencia_nunca_cuenta_como_recuperacion` |
| 5. Congelado único | `tools/evaluador/lanzamiento.py congelar` fija de una vez el hash de cada módulo de edgelab importado y del lanzador, los parámetros, las semillas y la lista de mundos. `correr` se niega a correr si algo difiere o si la firma de `generador_viable.py` no coincide. Cada línea de salida lleva el hash de fuentes. | — |

**Manifiesto congelado** (`runs/evaluador_v3/manifiesto.json`, local; el lote se empaqueta con el `generador_viable.py` firmado):
- hash de fuentes `487fe1466b08fe6bf0db14420ee39dde93a682403859af5b2b2f22e74f732655`;
- hash de mundos `8a8898e80936b9efed7882062526113dcfd9f57d458e77434b2e2b356d9c5bdc`.

| Rol | Mundos |
|---|---|
| calibración de intensidad | 120 |
| calibración de umbral | 300 |
| evaluación | 1.496 |
| **total** | **1.916** |

La evaluación comprende:
- 300 nulos;
- 24 propuestas × 3 intensidades × 8 mundos (576);
- 6 no propuestas y fuera × 20 (120);
- 15 compartidas × 20 (300);
- 2 nulos dependientes × 100 (200).

**Presupuesto de cómputo.** Cada mundo de evaluación mide 8 réplicas de selección y 8 de régimen y corre 3 detectores con 999 sorteos por nivel y por p (sesión y bloques).
- MEDIDO en esta PC, con un hilo y el lanzador congelado (humo en `runs/evaluador_v3/humo`, mismo hash): unos 19 s por mundo de calibración y unos 57 s por mundo de evaluación, a la vez que otro proceso. Total: 120 × 19 s + 1.796 × 57 s ≈ 29 horas-CPU.
- El humo corrió 6 mundos de calibración (z del oráculo con intensidad 1: entre 6,4 y 12,7, de modo que la intensidad 1× queda entre 0,24 y 0,47) y 2 de evaluación: C_D0830_solo_ES, exacta en R, V2 y V2g desde 4 réplicas, y ND_D0830, sin falsos. Las 8 líneas llevan el mismo hash de fuentes.
- En Kaggle son 4 lotes de 4 núcleos por cuenta secundaria, unas 4 a 8 horas de reloj por etapa.
- En Kaggle, cuya CPU es más lenta, conviene medir un lote chico antes de repartir. No se cambian mundos ni parámetros: eso cambiaría el hash.

**Orden de lanzamiento:**
1. `congelar` (una vez).
2. Etapa de calibración en 4 lotes.
3. Se unen los 4 archivos de calibración y se guarda su hash.
4. Etapa de evaluación en N lotes con `--intensidades`.
5. Se verifica que todas las líneas tengan el mismo `hash_fuentes`.
6. Lectura.
