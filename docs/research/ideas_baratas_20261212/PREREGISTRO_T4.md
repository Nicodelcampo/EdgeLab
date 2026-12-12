# Ideas baratas, tanda T4: reglas que pasaron la puerta × condiciones del catálogo — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 87 pruebas. Familia nueva `IDEAS_BARATAS_T4`. Etapa EF2 (DESC); REP sólo después de reportar DESC.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/ideas-baratas-relectura-20261212` (PR 224), después de las tandas 1 (40), 2 (72) y 3 (3).
Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando. Seguro hay materia prima o fuentes que si relees te sugiere que hacer». Las
decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11). El cruce sale de releer el catálogo de condiciones
del PR 216 contra la lista de reglas que ya pagan 2 × costo.
Definición congelada: `edgelab/generador_prior/ideas_baratas_t4.py` (VERSION `ideas_baratas_t4_20261212`), committeado con este
pre-registro; la lista y las cuentas en `IDEAS_T4.json` y `SHORTLIST_T4.md`. Las condiciones son las de
`edgelab/research/catalogo_condiciones.py` VERSION `catalogo_condiciones_v1_20261212` (PR 216, commit ea261cb9), sin cambios.
Declarado sin haber visto ningún resultado de las madres en DESC.

## Justificación económica
Las tandas 1 a 3 dejan ≈ 52 pruebas efectivas y la cartera débil busca ≈ 84. Lo que paga el costo ya está elegido; lo que falta son
celdas con información propia. Cada celda de esta tanda es una regla madre que ya pasó la puerta (las 29 canastas multi-día de la
enmienda de T2, agrupadas en 16 pares regla × clase, el gotobi del yen de T1 y el hueco de CME de T3) operada sólo cuando se da una
condición del catálogo v1. Dos mecanismos con fuente sostienen parte de los cruces:
- Reversión × vol_alta: la reversión de corto plazo paga más cuando sube la volatilidad porque los proveedores de liquidez piden más
  por absorber flujo (Nagel 2012, Evaporating liquidity, RFS). Bruto × 1,5, prior «mixto», origen transferencia a otra clase.
- Continuación × compresión (compresion_nr7, noche_estrecha, vol_baja): la ruptura que sale de un rango comprimido sigue (Crabel 1990,
  Day trading with short term price patterns and opening range breakout). Bruto × 1,3, prior «regla», origen plantilla de terceros.
El resto de los cruces no tiene mecanismo propio declarado: va con el bruto de la madre y prior de «regla».

## Regla (fijada en `ideas_baratas_t4.py`)
- Madre de cada par regla × clase: la tenencia más corta que pasa la puerta en ENMIENDA_T2_CLASES.md (la de más eventos); las otras
  tenencias del mismo par no se cruzan porque serían casi la misma prueba. Regla de entrada, salida, canasta, pesos y costo: los de
  `ideas_baratas_t2.py` (y T1 para el gotobi, T3 para el hueco de CME), sin cambios.
- Celda = madre × condición: se toma el evento de la madre sólo si la condición vale ese día, calculada con
  `catalogo_condiciones` sobre la serie del propio mercado. Condiciones de cierre previo (cierre_extremo, racha_3, extremo_10 = max_10 o
  min_10, lejos_media) como evento; de volatilidad (vol_alta, vol_baja, vol_sube, compresion_nr7, expansion_rango) como régimen;
  de apertura de NY (gap_grande, noche_estrecha) como evento con la entrada movida al cierre de la vela de las 09:30 NY cuando la madre
  entraba antes (marca `entrada_0930`, 12 celdas). Si un mercado no tiene las velas que pide la condición, esa celda de ese mercado no se
  mide y se reporta como «sin datos»; no se reemplaza por otra.
- Puertas fijadas antes de medir: fuera la condición que define a la madre (y su par redundante del catálogo, phi ≥ 0,4); fuera si
  ρ con la madre > 0,7 (ρ = √p, p = tasa base del catálogo o la tasa condicional declarada en `LIGADAS`); fuera si quedan < 1 evento
  por mes en la canasta; fuera si bruto < 2 × costo. Fuera del catálogo usado: abre_fuera_rango (redundante con gap_grande), vix_alto
  (raro y del lado de vol_alta), las 13 de calendario y macro (raras como evento) y vix_invertido (ver Antecedentes).
- Cuentas: 198 cruces; 44 no se declaran (definen a la madre, o no aplican a la clase o a la hora), 3 son casi la madre, 64 son raros
  y 87 se miden. Ninguno falla la puerta de costo: filtrar no cambia el costo por evento y la madre ya la pasaba.
- Frontera: sólo días DESC de `edgelab.holdout.a5_bloque`, filtrados dentro de Kaggle antes de leer, con un assert que corta si entra
  una fila de otro bloque; REP sólo después de reportar DESC. Nunca HOLDOUT, EMBARGO ni el bloque final; nada con meses reservados se
  baja a la nube de Duet.

## Cómo podría refutarse
- Por celda: neto medio por evento ≤ 0 en DESC, o neto de la celda no mayor que el de los eventos de la misma madre sin la condición
  (el complemento). Si la condición no separa a la madre, el cruce no agrega nada aunque la madre gane.
- Por mecanismo: si en las celdas reversión × vol_alta el neto no supera al de reversión × vol_baja en al menos 2 de 3 clases, Nagel no
  transfiere; si continuación × compresión no supera a continuación × vol_alta en al menos 2 de 3 clases, Crabel no transfiere.
- Si la mitad o más de las celdas medidas quedan con < 1 evento por mes reales en DESC, las tasas base del catálogo no sirven para
  estas madres y la tanda se reporta como mal dimensionada.

Antecedentes: `python tools/antecedentes.py "filtro régimen volatilidad reversión"`, «compresión NR7 ruptura», «VIX invertido
régimen» y «filtro volatilidad alta baja regla». Resultado: F-CRASH-VIX-INVERTIDA-REFUTADO (NO_REPETIR: VIX9D/VIX como filtro de la
reversión corta), F-FILTROS-CONTEXTO-SIN-FILTRO (NO_REPETIR: VIX, VVIX, GEX, VIX9D/VIX y COT como filtro de A20, T, R, Z-banda y RQ5),
F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES (NO_REPETIR, Franklin), F-GEX-DIA-TENDENCIA (NO_REPETIR), F-FILTRO-PICOS-NO-AGREGA (NO_REPETIR),
F-FRANKLIN-DIAS-VOLATILES (PISTA_VIVA: ATR y VIX cuentan como una sola mejora), F-NYO-RUPTURA-INFORMA-NO-PAGA (PISTA_VIVA: usar la
ruptura como filtro de una regla con más bruto), F-ORB-CONSOL-VWAP-PREV-RANGE (PALANCA_DE_DISENO: día previo estrecho como capa de
entrada) y F-NOCHE-MOVIDA-Z-Y-PREAPERTURA-ES (PISTA_VIVA: noche como contexto). Ninguna familia cruza estas madres multi-día con el
catálogo v1.
Cambio respecto a falla previa: F-CRASH-VIX-INVERTIDA-REFUTADO y F-FILTROS-CONTEXTO-SIN-FILTRO prohíben repetir la estructura de VIX
como filtro, así que vix_invertido sale de la tanda entera (13 celdas que pasaban las puertas) y el régimen de volatilidad entra una
sola vez, por ATR del propio mercado (vol_alta, vol_baja, vol_sube). Los NO_REPETIR de filtros de contexto fueron sobre reglas
intradía de índices de EE. UU. (NQ, ES, Franklin, T, RQ5); esta tanda filtra reglas multi-día de metales, energía, yen y Europa, con
la comparación contra el complemento declarada antes, que es justo lo que esos estudios mostraron que hacía falta.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, bruto, sd=1, competidoras=celdas de la misma madre, mde_max=None)` por
celda (en `IDEAS_T4.json`): β 0,007–0,087, n en DESC 64–396 eventos; ninguna confirmable → SOLO_VALOR_ESPERADO (MDE-A1). Prior sumado
3,84 ideas reales esperadas, sobreestimado porque las celdas de una misma madre no son independientes.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (fricción de la madre sin cambios), §4
(valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes), §11 (dos preguntas).
K68: excluye — las ventanas de tenencia con empalme de contrato no se operan, igual que en las madres (PREREGISTRO_T2); las
condiciones de nivel de precio usan el empalme por suma a nivel sesión de `roll_nt8`, como el catálogo.
Diagnóstico de mecanismo: no hay perillas nuevas; la condición es la única diferencia con la madre y viene congelada del catálogo v1.
Se lee con `edgelab.research.diagnostico_grilla` por madre: eventos por mes de cada celda, número efectivo de pruebas con la matriz ρ
declarada (√p con la madre, √(p_a·p_b) entre celdas de la misma madre, 0 entre condiciones excluyentes) y si el resultado depende de
uno o dos meses. Número efectivo declarado: 18 madres solas, 60,2 con las celdas, 42,2 agregadas por esta tanda.
Frecuencia: 1 a 5 eventos por mes por celda en la canasta (mediana ≈ 2); menos que la madre por construcción, a cambio de más bruto
por evento sólo donde hay mecanismo. Se compara en neto por mes contra la madre sin filtrar, que es la variante más frecuente.
Pregunta 1: ¿gana? neto por evento y por mes de cada celda en DESC contra cero y contra su complemento; familia IDEAS_BARATAS_T4 de 87
con BH q 0,10 descriptiva (la decisión es la cartera débil, con el forward como meses no usados).
Pregunta 2: ¿de dónde? placebo de dirección (signo invertido), placebo de momento (la misma condición en días sin evento de la madre,
mismo lado) y exposición equivalente (la madre sin filtrar con el mismo número de eventos sorteados). Reportado por celda; no mata.
