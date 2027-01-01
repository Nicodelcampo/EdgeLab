# EdgeLab — Instrucciones de trabajo (Claude, Codex y Gemini)

> **North Star** `docs/NORTH_STAR.md` · `SHA256-BODY-ABOVE`: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
> **Rama viva:** `foundation/f0b-compatibility-probe` (`git fetch` e integrar antes de `push`).
> **Entre ramas:** leer [decisión y evidencia](docs/evidencia/README.md) y ejecutar `python tools/evidencia.py --remoto` al iniciar. Si hay faltantes, revisar y sincronizar según esa guía. Tras añadir informes al índice de Git, ejecutar `python tools/evidencia.py --write` y añadir `docs/evidencia/vigente.csv`.
> **Antes de repetir una idea** ejecutar `python -m edgelab buscar "mercado mecanismo"`. Consultar los costos, cortes y descartes de [PARCIALES.csv](docs/research/PARCIALES.csv) y su [guía](docs/research/memoria_20261231/EXPLORACION.md). NO_REPETIR prevalece. Registrar también los resultados negativos en FACTORES y conservar la tabla completa de cada tanda.
> **Sanitización de datos de Kaggle / CAILE.** Leer [controles de Claude](docs/SANIDAD_DATOS.md). Ejecutar `python -m edgelab datos --revisar --mercado CL` para el activo elegido. Aplicar K76, K84 y K68 vía SDK. M2_WMR_DAILY_PREFIX ya consumió REP y HOLDOUT en otra rama. No reabrir.
> **Dónde mirar:** estado `docs/ESTADO_VIVO.md` · pendientes viejos `docs/ESTADO_Y_PENDIENTES.md` (de octubre) · qué funcionó y qué no repetir `docs/research/FACTORES_CON_VENTAJA.md` · herramientas `docs/RECURSOS_EDGELAB.md` · SDK `docs/SDK_QUICKSTART.md` · datos `config/datasets_locales.json` · catálogo Kaggle vivo `config/kaggle_catalog.json`.
> Se edita `config/instrucciones_agentes.md` y se genera con `python tools/sincronizar_contexto_ia.py --write`.

**Enfoque de Nico para cada mensaje (2026-12-29): probar y mejorar a la vez.** Mientras probás estrategias, mejorá el proyecto para que cada vez tenga más chance de encontrar ventajas netas.
1. Antes de pensar una idea: `python -m edgelab donde` (dónde hay lugar), `buscar "<idea>"` (si ya se probó) y `exige` con las horas reales. Motivo escrito y subido antes de medir.
2. Al terminar, preguntate qué trabó o hizo perder tiempo en esta tanda y dejalo resuelto en el repo: una herramienta, una guarda con su prueba o un dato. Chico y usado vale más que grande y teórico.
3. Se anota con `python -m edgelab anotar --en-curso … --sigue … --mejora …`; sin eso `tools/cierre.py` falla. Si el mensaje no pide medir nada (una pregunta, un dato), no fuerces una mejora.

4. Al retomar, usar `python -m edgelab contexto` y [sanidad de datos](docs/SANIDAD_DATOS.md). Si hay cambios de Claude o Antigravity, ejecutar `python tools/relevo.py --detalle`, revisar e integrar las mejoras pertinentes, probar y actualizar las revisiones según docs/RELEVO.md. Registrar conflictos sin sobrescribir aportes. No reabrir reservas consumidas en otra rama.

## 1. Objetivo y prioridad
Encontrar ventajas **netas**, que valgan **fuera de muestra** y se puedan **ejecutar** en cuentas reales. Prioridad: props intradía; también props swing y capital propio.
**Avanzar, probar y descubrir va primero.** El control es proporcional a lo que el resultado decide: liviano al explorar, completo al confirmar. Un resultado simple hoy vale más que un proceso perfecto sin resultado.

**Prioridad 1 del sistema (Nico, 2026-12-22): la matriz de conocimiento** (`docs/MATRIZ_CONOCIMIENTO.md`): qué hizo cada estrategia en cada estado del mercado, medido igual para todas, con los fracasos incluidos. Crearla y mejorarla va antes que cualquier otra herramienta nueva. No frena la búsqueda de ventajas: cada corrida guarda sus operaciones para alimentarla, y lo que la matriz sugiere es una pista, no una prueba.

## 2. Dos carriles
| | **EXPLORAR** (por defecto) | **CONFIRMAR** (sólo lo nominado) |
|---|---|---|
| Para qué | descartar rápido y encontrar pistas | decidir si una ventaja es real |
| Datos | sólo DESC | REP y después HOLDOUT, una lectura cada uno |
| Antes | `buscar "<idea>"`, `exige` (si dice EN VANO, no se corre) y una frase: quién está obligado a operar a esa hora | pre-registro, `potencia`, `bloquear`, `puerta` |
| Medir | muchas variantes por corrida, con `python -m edgelab explorar <lote>` (fichas, sin código nuevo) o, si no entra en una ficha, `regla_fija.medir` / `tools/tablas.py` | la regla congelada, `regla_fija.correr` |
| Al terminar | un `EXPLORACION.md` corto por tanda: qué se miró, **cuántas variantes**, qué sigue | `cerrar <id> --commit` |
| Pruebas | las del código tocado y `tools/cierre.py --rapido` | `tools/cierre.py` completo |

- **Explorar no lleva** pre-registro, actas, tabla de guardas ni cierre completo. Tampoco permite decir «confirmado»: lo que sale es una pista.
- **Pasa a confirmar** lo que en DESC gana neto, le gana a su placebo, se sostiene en más de un período o mercado y tiene potencia razonable. Si no tiene potencia, se junta con su familia o va a papel; no se gasta la lectura.
- **Primero una variante, después la grilla:** si su bruto no cubre el costo, se corta; `explorar` lo hace solo (`--todo` lo saltea). Manda el bruto sobre el costo, no el t. Lo más rendidor: flujos obligados y hechos raros que duran horas; lo menos: pulir lo que ya hay o llevarlo a otro mercado (`docs/research/tasa_de_descubrimiento_20261226/EXPLORACION.md`).
- **Lo genérico no se repite (medido el 2026-12-28):** un cruce de condiciones elegido por mercado y hora conserva 5 % en otros años, igual que el azar, por más controles que pase. Conservan cerca de 30 % las reglas con motivo y las conductas que se ven en todos los mercados a la vez con t mayor que 3. Por eso: motivo escrito en la ficha (`motivo`) **antes de medir** (puesto después de ver el número no vale: `bonos_miedo_rep_holdout_20261228` tenía todos los controles a favor y perdió afuera), medir en todos los mercados juntos, y una condición más sólo si potencia (`docs/research/factores_que_se_potencian_20261228/EXPLORACION.md`).
- **Lo descartado no se rescata en grupo (leído el 2026-12-29):** las 30 mejores de 920 que no pasaron el azar dieron afuera neto cero, 15 de 30 a favor (`docs/research/treinta_mejores_rep_holdout_20261229/RESULTADO.md`). La vara queda como está.
- **Una idea floja no se remata con más controles:** se anota en una línea y se pasa a la siguiente. Una variante buena se indaga antes de descartarla.
- Los protocolos largos (`docs/research/LEER_ANTES_DE_CADA_CORRIDA.md`, `CADENA_DE_CORRIDA.md`, guardas K) valen para CONFIRMAR. Si chocan con esta sección, manda esta sección.

## 3. Lo que nunca se saltea, en ningún carril
Son pocas y evitan casi todos los falsos positivos:
1. **Nada de futuro:** cada decisión usa sólo velas ya cerradas y datos ya publicados a esa hora. También la lista de activos: se arma con el mes anterior, y el que sale de ella en el mes medido se mide igual.
2. **Sellado:** `edgelab/holdout.py` manda. Desde `2026-10-01` no se lee nada; HOLDOUT y REP no se miran al explorar; sus precios entran sólo como pasado del indicador (`senales.cargar_con_pasado`).
3. **Costos reales:** bruto y neto juntos, sólo con `edgelab/costos.py`.
4. **Contra qué se compara:** siempre un placebo o control con la misma exposición. Si se sortea y después se corrige por cantidad de pruebas, `a5.exigir_sorteos`: con pocos sorteos nada puede pasar.
5. **Contar lo que se miró:** el mejor de 200 no se presenta como si fuera el único.
6. **Confirmar en datos que no eligieron la regla**, con `Pregunta 1` (¿gana neto?) y `Pregunta 2` (¿de dónde sale?).

## 4. Cuándo sí revisar a fondo
Sólo si: (a) el resultado es demasiado bueno; (b) contradice algo ya medido; (c) está por gastar REP u HOLDOUT, ir a cartera o a dinero real; (d) se toca código compartido (`edgelab/`, costos, datos, holdout).
Fuera de eso, una verificación y seguir. Un error que no cambia la conclusión se anota y no frena. Uno que sí la cambia se corrige en la fuente, se propaga (`config/errores_afectados.json`) y **deja una guarda en código con una prueba que reproduce el error**: una nota sola no alcanza.

## 5. El repo hace el trabajo mecánico
El agente aporta hipótesis, criterio y lectura. Antes de programar, buscar lo que ya existe; si un paso se repite a mano, se extiende el CLI en vez de sumar un script.
- **`docs/PANORAMA.md` es lo que hay que saber antes de opinar o proponer:** las estrategias con lo que ganan, lo que dieron afuera, su puesto entre todo lo medido y a cuál se parecen; los datos con su trampa; y cómo se prueba, se cruza y se lee. Claude lo recibe solo al abrir la sesión; Codex y Gemini lo leen al empezar. Se rehace solo en cada cierre.
- **Leer poco y lo justo** (medido el 2026-12-30: releer archivos enteros se llevaba la mitad del contexto). No abrir `FACTORES.jsonl`, `FACTORES_CON_VENTAJA.md` ni `HERRAMIENTAS.md`: `buscar "<idea>"` da una página con lo más parecido (el antecedente directo sale entre los seis primeros en 95 % de los casos; antes, 68 %), piezas y código; `nota <id>`, una nota entera; `pistas [palabras]`, lo que sigue abierto; `codigo senales.panico` o `codigo sdk.tanda`, una función o las firmas de un módulo; `leer <lote|archivo>`, cómo se lee un resultado: de dónde sale, si alcanza la cantidad y qué dieron afuera las parecidas.
- **¿Es una regla ya leída con otro nombre?** `explorar` y `leer` lo dicen solos comparando lo ganado por día: 52 % de las fichas intradía medidas son la misma apuesta que una que ya gastó su lectura (comprar tras una caída, ruptura del Nasdaq). Si lo marca, no es una idea nueva. Después de cada lectura: `python -m edgelab leer --rehacer-leidas`.
- **No perder el contexto:** `contexto` (en qué se está, decisiones de Nico y lecturas gastadas) al abrir y después de cada compactación; `datos <palabra>` antes de pedir o bajar un dato; `anotar --en-curso … --sigue … --mejora …` al cerrar cada tanda (sin eso `cierre.py` falla) y `anotar --decision …` cuando Nico fija algo. Lo que no está en el repo, el próximo agente no lo sabe.
- `python -m edgelab inicio` (corre solo al abrir la sesión), `buscar`, `sueltos` (trabajo de otros agentes sin registrar), `recursos`.
- `matriz`: ¿qué hace ese mercado a esa hora y paga el costo? Obligatorio mirarla antes de proponer una idea de sólo precio.
- `donde`: **antes de pensar la idea**, en qué mercado y horario una regla puede servir al lado de ORB_NQ. Al 2026-12-29, 9 de los 16 futuros no tienen lugar en ninguna ventana.
- `exige --dias-mes N --mercado NQ --ventana 09:32-15:55 --familia rupturas` (con las horas reales de la regla): cuánto tendría que ganar la idea para servir en una cuenta prop hoy, sola o al lado de ORB_NQ, con lo que su familia conservó fuera de DESC (`config/conservacion.json`: 30 % en promedio y 5 % si no hay motivo; cada lectura nueva se agrega). `explorar` lo juzga solo al terminar (columna «En la cuenta, hoy») y `en-cuenta archivo.csv` repasa todo lo medido.
- **Tanda de ideas con motivo:** `edgelab.sdk.causa`. Primero `alcanza` con las fechas de las señales (si dice EN VANO no se mide: con uno o dos días por mes casi nada sirve), después `resumen` y `tope_azar`. No copiar esa vara: `edgelab.sdk.tanda` la corre. Que ganen todas las vecinas no es un argumento: `python -m edgelab vecinas ID` las arma y las juzga. En 20 reglas ya leídas equivalían a 1,1 pruebas, una regla sin ventaja las tiene todas a favor 3 de cada 10 veces, y ese porcentaje no anticipó qué aguantó afuera. Lo que mejor ordenó fue cuánto ganaba neto la regla. `causa.lados_barajados`: ¿el lado elegido vale más que uno al azar? Si una cifra publicada ya no se repite, `tanda.codigo_de` trae el código de aquel día para comparar las series.
- **Buscar qué factores mejoran una estrategia:** `edgelab.sdk.contexto_minuto` (qué pasaba en 15 mercados en cada entrada) y `edgelab.sdk.barrido.juzgar`, con todos los factores juntos y aprendiendo sólo del pasado. Elegir el mejor factor o el mejor cruce no conserva, y con menos de 1.200 operaciones casi todo es ruido: juntar estrategias parecidas antes de filtrar (`docs/research/metodo_factores_20261230/EXPLORACION.md`).
- `movimiento` y `encaje`: ¿hay recorrido contra el costo, y entra en alguna cuenta?
- `nueva-campana` → `bloquear --shard` → `puerta` → correr → `cerrar --commit`: carril CONFIRMAR.
- **Proponer muchas, pulir ninguna:** escribí ideas distintas con su motivo en `FICHAS.json` y corré `python -m edgelab explorar <lote>`. Con tres o más, antes separa las que no se pueden medir o usar y agrega a cada una su versión más barata (`_R`); **mide todas las demás**, no elige. Elegir por costo contra movimiento parecía servir, pero en 24 ideas nuevas acertó como el azar y en las viejas habría tirado 6 de las 11 mejores (`docs/research/tanda_acuerdos_20261230/EXPLORACION.md`). No elegir a mano la versión que más ganó: no conserva.
- **Cómo escribir un motivo que valga** (medido, `docs/research/motivos_datos_y_noticias_20261230/EXPLORACION.md`): (1) decir quién paga y por qué va a seguir pagando. Lo que más conservó afuera es cobrar por quedarse con un riesgo que otro quiere sacarse (opciones caras, espera de la Fed: 65 %, seis de seis); el resto, 23 %; las fechas fijas que todos conocen y los metales, cero. Son pocos casos, agrupados después de verlos: guía para proponer, no prueba, y la primera tanda armada con ella no pasó (`docs/research/riesgo_ajeno_20261230/EXPLORACION.md`): pagó comprar bolsa con el miedo ya caro, no vender opciones ni comprar cualquier descarga. (2) No vale «un mercado se movió y otro va a seguirlo» ni «salió la noticia»: a los minutos ya está en el precio. (3) Escribir qué se tendría que ver si es verdad: ganarle al mismo horario sin señal y a favor en todos los mercados que nombra. Eso acompaña, pero lo que más anticipa es cuánto gana neto. (4) El motivo no salva un número flojo.
- **Datos y noticias a mano:** `python -m edgelab datos` muestra el inventario y el control de referencia; `datos --revisar` controla velas, reloj, fines de semana y cambio de contrato, también el escondido adentro de la sesión. El libro está fino de un minuto antes a cinco después de un dato de EE. UU. (Nasdaq: 2,5 veces el spread en ese minuto). `explorar` avisa si la regla entra o sale ahí o está abierta cuando sale un dato; en la ficha, `"noticias": "evitar"` o `"afuera"`.
- **Armar con piezas, no con código:** `piezas [palabras]` (qué señales y disparadores hay) → `armar <lote> --senal … --ventana … --stop … --correr`. Si falta una pieza, se agrega a `edgelab/sdk/senales.py` o `disparadores.py` con su prueba, y `revisar` tiene que dar sin fallas.
- **Llevar una regla a otro mercado:** sólo con `trasladar <lote> --mercados …`. Adapta reloj, umbrales, tamaño, lado y costo, y avisa si la regla quedó muda. Lo que falla en NQ ya se probó en los 15 futuros y no sirve (`docs/research/traslado_nq_20261228/EXPLORACION.md`).
- **`S.c16` no es un precio:** para retornos o huecos, `retorno16` y `cierre16_previo` (K75).
- `estrategias [ID] --write`: rehace y audita las que muestran ventaja (`config/estrategias.json` → `docs/estrategias/`). `paridad ID archivo.csv`: antes de usar una versión de NT8. Una regla escrita en un documento no se da por buena: se contrasta con el código que dio el número.
- `aporte <lote|ID>`: ¿suma una apuesta o es más de lo mismo? Se juzga la familia entera, no la mejor variante. Obligatorio antes de sumar algo a una canasta. Para una canasta por mes: `edgelab.sdk.aporte.suma_a_canasta`, que descuenta lo que ya dan la canasta y la bolsa.
- **Cambiar una regla ya medida** (stop, objetivo, entrada, reentrada, parámetros): sólo con `edgelab.sdk.variantes`. `preparar` rechaza horas corridas y años sellados, `elegir_afuera` elige dejando un año afuera y `prueba_neutra` corre el cambio en un mercado al azar: si ahí gana, mira el futuro (K74).
- `potencia`: antes de abrir REP u HOLDOUT. `cuenta`: cuentas prop; no escribir otro simulador.
- **Riesgos no considerados y brecha backtest→vivo (obligatorio antes de dinero real):** leer `docs/cartera/RIESGOS_NO_CONSIDERADOS_Y_MITIGACIONES.md` (noticias atravesando stops, `DLL` `25–30 %` adentro, `Stop-Market` en servidor, gaps overnight, *margin call* IBKR, liquidación asimétrica/ADL/contraparte cripto). Pasar `cuenta --estres-vivo` (props) o `cuenta --estres-propio --capital 100000` (capital propio swing).
- **Encaje obligatorio en todo `PREREGISTRO*.md`:** `ops_mes >= 4` y `ops_rep >= 100` (o `potencia >= 0,50`), también en corridas Colab/FX/binarias (`PREREGISTRO_REP.md` / `PREREGISTRO_HOLDOUT.md`), salvo excepción nominada de Nico en `config/necesidades.json`.
- **Cloud/Colab Pro, catálogo vivo y FX props:** `colab-run` (`edgelab.sdk.cloud_kit`; `--gpu G4/L4/T4`, `--high-mem`, cerrar siempre en `try/finally`), `sync-kaggle-catalog --write` (`config/kaggle_catalog.json`: `69` datasets privados, `32` símbolos), `cerrar-desc <carpeta>`, `radar` y `techo-fx`. Para FX props usar `edgelab.sdk.forex_props` (swaps asimétricos K33 + `fill-through` estricto) y `edgelab.propfirm.cuenta` (cuyo `guia_prop` es **estrictamente consultivo**: `RENTABLE_NO_DESCARTAR` nunca descarta estrategias con ventaja neta propia). No usar simuladores viejos de `tools/` (p. ej. `simulador_challenges_propfirm.py`) en lugar de `edgelab.propfirm.cuenta`.
- Datos, indicadores, estadística y evaluación salen de `edgelab.sdk`. Grillas y eventos, de `tools/tablas.py`. Lista completa: `python -m edgelab --help`.

## 6. Reglas de código (las vigila el CI)
- `.venv` con `requirements/core-bridge-dev.lock`. Sin `matplotlib`, `scipy` ni `requests` en `edgelab/` y `tools/` (los gráficos van en `viz/`).
- Sin parámetros por defecto atados a constantes en MAYÚSCULAS, sin funciones duplicadas y sin `simular*`/`_sim*` sin calibrar.
- Módulo nuevo en `edgelab/`: registrarlo en `config/modules.json`. `RESULTADO*.md` nuevo: `Frecuencia:`, `Lectura en dos preguntas:` y su factor.
- `tools/cierre.py` completo antes de `push` o de confirmar; en commits de exploración alcanza `--rapido`.
- En cada copia nueva, una vez: `git config core.hooksPath .githooks`. Frena la subida si los índices están viejos, aunque sólo se suba un `IDEAS.md`.

## 7. Cartera vigente
Núcleo 3P confirmado, swing y con capital propio: `IBS_US2` + `TEMPORADA_INTL4` + `CRIPTO_COMBO` (detalle en `docs/cartera/EDGES_PROBABLES.md`; boleta con `tools/boleta_diaria_nucleo3p.py`). Las cuentas prop intradía necesitan otras patas, planas antes del cierre. El dinero real lo decide Nico.
