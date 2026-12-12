# SUBASTA_TESORO: el ciclo de subastas del Tesoro (Lou, Yan y Zhang 2013) en ZN y ZB (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO — EF3, 2 pruebas (familia `SUBASTA_TESORO`), escrito y committeado antes de leer un solo precio de ZN o ZB alrededor
de una subasta. North Star sha256 (`preflight.north_star_sha256`): 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Pedido: Nico, 2026-12-11: «aprovechá lo que ya hay [...] a la vez mejorás el motor/generador para que esté alineado a las necesidades del
proyecto. también buscá ideas de otras fuentes», y «lo resuelvas autónomamente, siguiendo el referente del proyecto». Es la primera
hipótesis de la fuente «literatura académica» del generador con mecanismo nativo de la clase (no transferido): la tasa base de
transferencia entre clases es 0 de 6 (`docs/research/transferencia_generador_20261211/TASA_BASE_TRANSFERENCIA.md`), así que el
mecanismo de un paper se mide en la clase donde nace.

## Qué se prueba
Lou, Yan y Zhang (2013, *Review of Financial Studies* 26(8), «Anticipated and Repeated Shocks in Liquid Markets»): los precios de los
Tesoros bajan antes de cada subasta y se recuperan después. El paper lo muestra para todos los plazos de cupón. Dos reglas congeladas:

| Prueba | Regla | Mercados (canasta de la clase tasas) |
|---|---|---|
| SUBASTA_PRE_CORTO | vender a las 13:00 NY de la sesión anterior a la primera subasta de cada racha y recomprar a las 13:00 NY del día de esa subasta | ZN y ZB |
| SUBASTA_POST_LARGO | comprar a las 13:00 NY del día de la última subasta de la racha y vender a las 13:00 NY de la sesión siguiente | ZN y ZB |

- Evento: cada **racha** de subastas nominales de cupón (2, 3, 5, 7, 10, 20 y 30 años, reaperturas incluidas; sin TIPS ni FRN) en días
  hábiles seguidos. Agrupar en rachas evita que la ventana previa de una subasta sea la posterior de la del día anterior (mismos datos
  con signo opuesto en las dos pruebas). 616 rachas entre 2005-06 y 2026-09, ≈ 2,4 por mes.
- Calendario: `SUBASTAS_TESORO_CUPON.csv` en esta carpeta, bajado el 2026-12-11 de la API pública de Fiscal Data del Tesoro
  (`auctions_query`, security_type Note o Bond, inflation_index_security = No, floating_rate = No, 2005-06-01 a 2026-09-30): 1.493
  subastas en 1.446 días. El calendario tentativo del Tesoro se publica por trimestre, así que cada fecha se conoce antes de la entrada.
- Precio: el cierre de la última vela M1 entre 12:30 y 12:59 NY (`literatura.panel_1300`), o sea el precio de las 13:00, la hora de
  cierre de las subastas de cupón, antes de que se publique el resultado. Misma forma de ventana de 24 h que PRE_FOMC del repo.
- Tamaño (unidad de medida, igual que la transferencia): w = clip(0,10 / vol20 de la sesión de entrada, 0,25, 2), vol20 con cierres de
  16:00 sólo entre sesiones DESC consecutivas. Neto = w · (lado · r − fricción ida y vuelta en puntos / precio de entrada).
- Canasta: ZN y ZB a pesos iguales en cada fecha de evento (mismo evento en los dos). Con ρ ≈ 0,93 entre ambos (mapa de la ronda 2:
  N efectivo 1,07) la canasta casi no suma potencia; se usa porque el mecanismo está en toda la curva y se reporta su N efectivo.
- Código: `edgelab/generador_prior/literatura.py` (`rachas`, `panel_1300`, `eventos_subasta`, `PIERNAS`), tests en
  `tests/generador_prior/test_literatura.py`; script de Kaggle armado por `tools/kaggle_subasta_tesoro_20261211.py`.

## Iteración antes de committear (ronda 2 del generador, PR 211)
El primer borrador de este pre-registro (sin commitear, sin datos mirados) usaba las ventanas diarias del paper (5 sesiones antes y 4
después) sólo con las subastas de 10 años en ZN y de 30 en ZB: ≈ 1 evento efectivo por mes. El mapa de potencia de la ronda 2
(`docs/research/generador_ronda2_20261211/RESULTADO_MAPA.md`, sólo DESC) mide que con 1 evento por mes la potencia en tasas es 0,29 y
que ZN+ZB no agrega (N efectivo 1,07); la palanca es la frecuencia. Se cambió a todas las subastas de cupón con ventanas de 24 h:
≈ 2,4 eventos por mes, sin perillas nuevas (la hora es la de la subasta, la ventana es la de PRE_FOMC del repo).

## Justificación económica
Los intermediarios (dealers primarios) tienen capital y balance limitados y saben de antemano que van a tener que absorber una oferta
grande en una fecha fija. Antes de la subasta venden o se cubren y el precio baja para pagarles por cargar ese inventario; después de la
subasta el papel se coloca de a poco en clientes finales y el descuento se cierra. Es una prima por proveer liquidez a un shock
anticipado y repetido; no se arbitra del todo porque el capital que podría hacerlo también es limitado. El paper lo muestra en datos de
1980 a 2008 en Tesoros al contado; acá se mide en el futuro (ZN, ZB) en 2006 a 2026.

## Cómo podría refutarse
- Pregunta 1 de cada pierna: media neta mensual ≤ 0 o no pasa BH (q 0,10, familia de 2) sobre la serie mensual de meses DESC.
- Pregunta 2: si la pierna no le gana al placebo de momento (la misma ventana de 24 h y el mismo lado en sesiones a más de 2 días
  hábiles de cualquier subasta, mismo mercado y año), la ganancia no es la subasta; si no le gana a la exposición equivalente (el mismo lado todos
  los días DESC con el mismo tamaño), es la tendencia de los bonos en 2006 a 2026 (la pierna vendida pierde por la baja de tasas hasta
  2020 y gana desde 2022, y eso no es el mecanismo).
- Si el efecto aparece bruto pero no neto (fricción estimada de ZN ≈ 4,4 pb y de ZB ≈ 8 pb ida y vuelta, contra un efecto de pocos pb
  por evento en el paper), el mecanismo existe pero no se cobra con futuros en esta escala: se reporta como tal.
- Choque con el fin de mes: las rachas de 2, 5 y 7 años caen en la última semana del mes y la ventana posterior puede tocar los últimos
  3 días hábiles, donde los Tesoros suben por rebalanceo (F-TESOROS-FIN-DE-MES-PREMUESTRA). Se reporta la media neta de las ventanas
  que salen en esos días y la del resto; si SUBASTA_POST_LARGO sólo gana en las de fin de mes, es el fin de mes y no la subasta.

## Datos y costos
- M1 de NT8 `edgelab-nt8-m1-futuros` (continuo sin ajustar, índice UTC de apertura). Cada vela se filtra a su sesión (NY + 6 h) en el
  conjunto **DESC** de A5 apenas se lee (en pyarrow, antes de pandas): sin REP, sin las ventanas reservadas, nada desde la sesión
  2026-10-01. REP queda sin tocar como réplica futura de esta familia. Entrada, salida y vol20 salen sólo de sesiones DESC.
- K68: lee el M1 sin ajuste de roll y no lo ajusta porque **descarta** (excluye) toda ventana cuya sesión de salida tiene posible
  empalme (`transferir.sesiones_con_roll`, criterio de `edgelab/metasimu/roll_nt8.py` tomado de forma conservadora). La ventana de 24 h
  cruza a lo sumo una sesión, así que se pierden pocos eventos; se reporta cuántos.
- Costos: sólo `edgelab/costos.py`, fricción ida y vuelta base. **Spreads estimados (K33)** en ZN y ZB: se usan dentro de
  `costos.estimados_permitidos("docs/research/literatura_subasta_tesoro_20261211/PREREGISTRO.md")`, que es este pre-registro.
- Comienzo: 2006-01 (la subasta de 30 años vuelve en febrero de 2006).

## Lecturas
Antecedentes: «subastas del Tesoro ciclo de subasta ZN ZB bonos oferta intermediarios» — familias parecidas: RATIOS_BONOS_AR, TESOROS_FIN_DE_MES, MEDIODIA_SUBASTA_ES; NO_REPETIR: F-BONOS-ROTACION-SWING-SPREAD, F-MOTOR-MINI-BUILDER-NO-TRANSFIERE; código: edgelab/generador_prior/literatura.py:1, edgelab/generador_prior/literatura.py:39, edgelab/generador_prior/literatura.py:25
- F-BONOS-ROTACION-SWING-SPREAD (NO_REPETIR) es la rotación entre bonos argentinos por ratio de Lucioni: otro mercado y otro mecanismo.
- F-MOTOR-MINI-BUILDER-NO-TRANSFIERE (NO_REPETIR) es el Mini-Builder (motor de reglas técnicas) llevado a ZB: acá no hay motor ni regla
  técnica; es un evento de calendario con mecanismo nativo de la clase.
- MEDIODIA_SUBASTA_* son subastas de apertura y cierre de la bolsa (mecanismo de microestructura de índices), no la oferta del Tesoro.
- TESOROS_FIN_DE_MES (F-TESOROS-FIN-DE-MES-PREMUESTRA, PISTA_VIVA) es el rebalanceo de fin de mes: se solapa con la racha de 2, 5 y 7
  años; se separa como dice «Cómo podría refutarse».
- PRE_FOMC (PR 205, FORWARD_REGLA) usa la misma forma de ventana de 24 h hacia un evento a hora fija; no comparte eventos.

Cambio respecto a falla previa: no repite ningún NO_REPETIR por mecanismo (las colisiones son por palabras: «bonos», «ZB», «subasta»);
es un mecanismo de oferta de un paper revisado, sin grilla ni elección entre variantes, en la clase donde nace.

Potencia previa: sin operaciones de origen en futuros (no se midió nunca en el repo), así que no hay CSV para `tools/potencia_previa.py`.
Con el mapa de la ronda 2 (Rates, efecto por evento de 0,10 desvíos diarios): 1 evento/mes → 0,29, 4 eventos/mes → 0,68; con ≈ 2,4
rachas por mes queda ≈ 0,5. El efecto que reporta el paper para un día de subasta en un 10 años (unos 2 pb de tasa, ≈ 15 pb de precio
contra un desvío diario de ≈ 40 pb) es ≈ 0,3 desvíos bruto; neto de la fricción estimada de ZN (≈ 4,4 pb) queda ≈ 0,25, y el promedio
sobre todos los plazos que mueven a ZN y ZB es menor. **Potencia media: si no gana, se lee NO_CONCLUYENTE y no NO_GANA salvo que la
media salga negativa (K65).** Es triaje de DESC: no se gasta REP con esto.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §1 (reutilizar: `transferir.panel_diario`, `roll_nt8`, `lectura_dos_preguntas`,
`diagnostico_grilla`, el armador de Kaggle de la transferencia), §2 (A5 sólo DESC, M1 de NT8 y Kaggle), §3 (bruto y neto, costos sólo de
`costos.py`, K33), §4 (BH, potencia), §10 (frecuencia por mes) y §11 (dos preguntas).

Diagnóstico de mecanismo: no aplica — no hay grilla ni perillas: 2 reglas congeladas (hora de la subasta, ventana de 24 h, todas las
subastas de cupón); el cambio de diseño de arriba se hizo antes de leer un precio y por potencia, no por resultado. Episodios por mes con `diagnostico_grilla.episodios` en el
RESULTADO.

Frecuencia: ≈ 2,4 eventos por mes en cada pierna (rachas de subastas de cupón; ≈ 1,4 por mes DESC después del filtro A5). No más
porque el evento es el mecanismo: separar cada subasta de una racha pondría las mismas horas en las dos pruebas con signo opuesto. Se
compara por mes contra la exposición equivalente más simple (el mismo lado todos los días DESC con el mismo tamaño): R neto por mes, t
mensual y % de meses positivos (`diagnostico_grilla.frecuencia`).

Pregunta 1: ¿gana? Serie mensual neta de cada pierna (suma de los eventos del mes de ZN y ZB, meses DESC sin evento = 0) contra cero;
los meses DESC no se usaron para elegir ninguna regla (las ventanas son las del paper); familia BH de 2 (q 0,10) con
`lectura_dos_preguntas.leer_familia`.

Pregunta 2: ¿de dónde? Placebo de dirección (signo al azar por fecha), placebo de momento con el mismo lado y la misma ventana (sesiones
a más de 2 días hábiles de toda subasta, mismo mercado y año) y la exposición equivalente; `pregunta_fuente` y `decidir` con prior económico.

## Además (descriptivo, no prueba)
- Cada mercado por separado: media bruta y neta, t, placebo, % positivos y la separación fin de mes / resto; no se nomina ninguno por
  su máximo. N efectivo de la canasta.
- Cuántas rachas se perdieron por roll, por no ser DESC o por no tener precio de las 13:00.

## Cómo se corre
`python tools/kaggle_subasta_tesoro_20261211.py > nb.py` y se sube como script privado de Kaggle, sin internet, con
`nicolasbuttaro/edgelab-nt8-m1-futuros` como única fuente. Escribe `EVENTOS.csv.gz` y `RESULTADO.json` en la salida del notebook.

Aporte al referente: agrega al generador la fuente «literatura con mecanismo nativo de clase», que hasta hoy tenía un solo factor medido,
y deja su tasa de supervivencia medida para ordenar la próxima tanda por fuente.
