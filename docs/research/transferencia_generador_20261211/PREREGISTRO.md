# TRANSFERENCIA_GENERADOR: dos mecanismos del libro, congelados, en los futuros donde nunca se midieron (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO — EF3, 2 pruebas (familia `TRANSFERENCIA_GENERADOR`), escrito y committeado antes de leer un solo precio de los mercados
de transferencia. North Star sha256 (`preflight.north_star_sha256`): 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Pedido: handoff `docs/research/HANDOFF_PLAN_NICO_20261211.md` §3 (generador de transferencia), acción 3 del plan del generador
(hipótesis con prior en vez de búsqueda ciega; «Observación de Nico» acierta 63 % contra 25 % de la búsqueda ciega,
`docs/research/tasa_base_fuentes_20261211/RESULTADO.md`).

## Qué se prueba
El generador (`edgelab/generador_prior/transferir.py`) toma los mecanismos de `config/cartera/edges_probables.json` con razón económica y
regla ya congelada y los aplica sin tocar nada a los mercados donde no se midieron. Cada par (mecanismo, mercado no mirado) es una hipótesis;
la prueba de cada mecanismo es su **canasta de transferencia** (promedio a pesos iguales por fecha de evento), no cada mercado.

| Prueba | Regla congelada (origen) | Mercados de transferencia | Ya mirados (fuera) |
|---|---|---|---|
| TESOROS_FIN_MES_LARGO | comprar al cierre del antepenúltimo día hábil del mes y vender al cierre del último (`EDGES_PROBABLES.md`, `tools/mecanismos_v5.py::tesoros_fin_de_mes`) | ES NQ YM RTY EMD 6E 6B GC SI HG CL NG | ZN ZB (y TLT/IEF/SHY) |
| PRE_FOMC | comprar 14:00 NY de la sesión previa al comunicado programado, vender 13:55 (12:25 con conferencia 12:30; 14:10 antes de 2013); calendario ex ante de `tools/pre_fomc_limpio_20261127.py` | ZN ZB 6E 6B SI HG CL NG | ES NQ YM EMD RTY GC |

Tamaño (unidad de medida, igual que el origen PRE_FOMC): w = clip(0,10 / vol20 de la sesión de entrada, 0,25, 2), vol20 con retornos
cierre a cierre sólo entre sesiones DESC consecutivas. Retorno neto = w · (r − fricción ida y vuelta en puntos / precio de entrada).
Siempre comprado (el lado es parte de la regla).

## Justificación económica
- TESOROS_FIN_MES_LARGO: a fin de mes los índices de bonos alargan su duración y los fondos indexados y de pensión rebalancean y reinvierten
  cupones el último día; ese flujo previsible empuja precios. Transferencia: el mismo rebalanceo de fin de mes compra renta variable cuando
  quedó atrás y mueve divisas (cobertura de carteras); en metales y energía el prior es débil (se mide igual: es el control de la canasta).
- PRE_FOMC: prima por cargar riesgo antes de que se resuelva la incertidumbre del anuncio (Lucca y Moench 2015). Transferencia: los
  bonos, las divisas y las materias primas cotizan la misma tasa y la misma demanda de riesgo.

## Cómo podría refutarse
- Pregunta 1 de cada canasta: media neta ≤ 0 o no pasa BH (q 0,10, familia de 2) sobre la serie mensual en meses DESC.
- Pregunta 2: si la canasta no le gana al placebo de momento con el mismo lado (misma tenencia en otros días: para fin de mes, 2 sesiones
  que empiezan ≥ 6 sesiones antes del fin; para PRE_FOMC, 14:00 → 13:55 en días sin FOMC), la ganancia es exposición, no fin de mes ni FOMC.
- Si el N efectivo de la canasta (razón de participación de la correlación) es ≈ 1, la transferencia no agregó información: se reporta.

## Datos, holdout y costos
- M1 de NT8 `edgelab-nt8-m1-futuros` (continuo sin ajustar, índice UTC de apertura). Lectura: cada vela se filtra a su sesión
  (NY + 6 h) en el conjunto **DESC** de A5 apenas se lee (sin REP, sin HOLDOUT, sin EMBARGO, nada desde la sesión 2026-10-01). REP queda
  sin tocar como réplica futura de esta familia. Entrada y salida de cada tenencia, y todo el vol20, salen de sesiones DESC.
- K68: lee el M1 sin ajuste de roll y no lo ajusta porque **descarta** toda tenencia cuya sesión de salida reabre en la ventana de
  calendario del producto con pausa anómala o salto de fin de semana ≥ 4 × mediana (`transferir.sesiones_con_roll`, criterio de
  `edgelab/metasimu/roll_nt8.py` tomado de forma conservadora). Los retornos de una tenencia aceptada quedan dentro de un contrato.
- Costos: sólo `edgelab/costos.py`, fricción ida y vuelta base. **Spreads estimados (K33)** en EMD, ZN, ZB, SI, HG, CL y NG: se usan
  dentro de `costos.estimados_permitidos("docs/research/transferencia_generador_20261211/PREREGISTRO.md")`, que es este pre-registro.
- Comienzo: TESOROS desde 2006-01, PRE_FOMC desde 2008-01 (el del origen).

## Lecturas
Antecedentes: «transferencia fin de mes Tesoros pre-FOMC otros futuros» — familias parecidas: TESOROS_FIN_DE_MES, PRE_FOMC_LIMPIO_20Y, FUNDEDSYNC_TRANSFER; NO_REPETIR: F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES, F-FLUJOS-INST-20Y; código: tools/tesoros_fin_de_mes_20261130.py:80, tools/tesoros_fin_de_mes_20261130.py:90, edgelab/fabrica_primas_prop.py:138
- F-FLUJOS-INST-20Y (NO_REPETIR) descartó «Pensión 60/40 fin de mes», OpEx, oro overnight y eVRP: no se repite ninguno; esto es la regla
  de Tesoros de 2 días en otros mercados, no el rebalanceo 60/40.
- F-FIN-DE-MES-TESOROS-TRES-SENALES y F-TESOROS-FIN-DE-MES-PREMUESTRA (PISTA_VIVA) piden pre-registrar la regla congelada en futuros de
  tasas: su forward en ZN/ZF y TLT/IEF ya está pre-registrado; acá NO se miran ZN ni ZB para fin de mes.
- F-PRE-FOMC-LIMPIO-20Y (EN_SEGUIMIENTO): su transferencia previa (EMD 0,8, RTY 0,56, GC 0,51 de Sharpe) usó DESC+REP de mercados que
  ahora quedan fuera.

Cambio respecto a falla previa: las colisiones de memoria activa (F-REGIMEN-OFFLINE, F-FLUJOS-INST-20Y, F-MINI-BUILDER-*, F-EOD-MOM-M1-FRICCION) son por palabras: acá no se rota por régimen, no hay grilla ni elección entre variantes, no es el rebalanceo 60/40 ni OpEx, y no es momentum intradía; son 2 reglas de evento ya congeladas, sin parámetros, en mercados nunca mirados, con la tenencia que cruza un empalme descartada.

Potencia previa: ops_prefomc_transfer_origen.csv: 0.9 ops/mes, R/op +0.016, sd 0.56, n para decidir 7704, 8530.0 meses → NO: tarda 8530.0 meses en decidir (> 60): opera demasiado poco para su efecto (información por mes 0.0007); subir frecuencia (canasta, más instrumentos, otra temporalidad) antes de abrir (K27) | lectura de N 500 con la mitad del efecto: potencia 0.092 (NO se abre)
- Esa línea usa los eventos DESC de la transferencia del origen (EMD, RTY, GC en `pre_fomc_limpio_20261127/EVENTOS_DESC_REP.csv.gz`):
  ahí el efecto por mercado es casi nulo. La canasta de 8 mercados mejora la información por fecha, no el efecto: **PRE_FOMC llega con
  potencia baja y se lee como triaje para ordenar el forward, no para promover.**
- TESOROS (sin operaciones de origen en futuros): `holdout_ventanas.plan_potencia("fijo", 0,22, 1, n=118)` → potencia 0,77 si la
  canasta conserva la mitad del efecto de la pre-muestra de IEF (0,43 desvíos por evento) con N efectivo ≈ 4; con un cuarto, 0,33.
- DESC no es una apertura única: la potencia baja no impide leer, impide concluir NO_GANA (K65).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §1 (reutilizar: `roll_nt8`, calendario del origen, `lectura_dos_preguntas`,
`diagnostico_grilla`), §2 (holdout A5, M1 de NT8 y Kaggle), §3 (bruto y neto, costos sólo de `costos.py`, K33), §4 (BH, potencia),
§10 (frecuencia por mes) y §11 (dos preguntas).

Diagnóstico de mecanismo: no aplica — no hay grilla ni perillas: 2 reglas congeladas, sin parámetros nuevos; lo único libre es qué
mercados entran, fijado arriba por «nunca mirados». Episodios por mes con `diagnostico_grilla.episodios` en el RESULTADO.

Frecuencia: TESOROS ≈ 1 evento por mes y mercado (12 mercados → una fecha de canasta por mes DESC con fin de mes completo); PRE_FOMC ≈ 8
por año (≈ 0,4 fechas de canasta por mes DESC). No más porque el evento es el mecanismo (fin de mes, comunicado FOMC): una versión más
frecuente sería otro mecanismo. Se compara por mes contra la exposición equivalente más simple (largo todos los días DESC con el mismo
tamaño): R neto por mes, t mensual y % de meses positivos (`diagnostico_grilla.frecuencia`).

Pregunta 1: ¿gana? Serie mensual neta de cada canasta (suma de los eventos del mes, meses DESC sin evento = 0) contra cero; los meses DESC
de estos mercados no se usaron para elegir ninguna de las dos reglas; familia BH de 2 (q 0,10) con `lectura_dos_preguntas.leer_familia`.

Pregunta 2: ¿de dónde? Placebo de dirección (signo al azar por fecha), placebo de momento con el mismo lado y la misma tenencia (días sin
evento del mismo mercado y año) y la exposición equivalente (largo todos los días DESC, mismo tamaño); `pregunta_fuente` y `decidir`
con prior económico.

## Además (descriptivo, no prueba)
- N efectivo de cada canasta y ganancia de varianza contra un mercado solo (`transferir.ganancia_n`).
- Contracción bayes empírica mercado → clase → mecanismo (`transferir.contraer`): sólo ordena qué mercado iría primero al forward.
- Cada mercado por separado: media, t y placebo; no se nomina ninguno por su máximo.

## Cómo se corre
`python tools/transferencia_generador_20261211.py` donde esté el M1 (`tools/datos.py traer M1NT8`), o `--datos <carpeta>`. Escribe
`EVENTOS.csv.gz` y `RESULTADO.json` en esta carpeta.

Aporte al referente: convierte el libro de mecanismos en hipótesis nuevas sin datos nuevos y mide cuánta información agrega la
transferencia (N efectivo), que es lo que el plan del generador necesita para decidir si esta fuente vale más que la búsqueda ciega.
