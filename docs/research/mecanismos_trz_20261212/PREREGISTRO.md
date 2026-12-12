# Lote 10: de qué pieza sale la ganancia de T, R, Z, SOM y Franklin, y V por mercado — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. Dos familias nuevas: `MECANISMOS_PIEZAS` (25 pruebas) y `V_CURVA_ESTABLE` (14 pruebas). Etapa EF2 (DESC).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/mecanismos-trz-20261212` (apilada sobre el PR 230, que trae `tools/lote9_intradia_desc.py`).
Pedido: Nico, 2026-12-12 — «Al ser t r y z las más fuertes, te parece que se pueden reconocer y extraer mecanismos rentables para luego
aplicar en otras estrategias y activos?» y «Dale y también hacelo con SOM y Franklin. También con V, pero para ver si en algún activo
tiene curva estable». Las decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11).
Código congelado: `tools/lote10_mecanismos_desc.py` (VERSION `lote10_mecanismos_desc_20261212`, semilla 20261213), committeado con este
pre-registro, con sus tests (`tests/test_lote10_mecanismos_desc.py`). Declarado sin haber visto ningún resultado de este lote en datos
reales (sólo corridas con datos sintéticos para probar el código).

## Justificación económica
T, R y Z son lo más fuerte que hay en intradía (F-CANASTA-T-R-ZBANDA-PROP), y SOM y Franklin son las dos señales brutas estables en 20
años (F-SENALES-ESTABLES-SOM-FRANKLIN). Pero cada una es un paquete: una ventana, un disparador con su lado, un filtro, un stop y una
salida. Si la ganancia sale de una pieza genérica (por ejemplo, el lado acierta el día; o el stop corta las colas malas), esa pieza se
puede llevar a otros mercados y otras reglas con costo por R bajo. Si sale de una pieza propia del Nasdaq, no se lleva y se deja de
gastar pruebas en transferirla (F-SOM-TRANSFER-NO, F-TR-NO-TRANSFIERE-EUROPA ya muestran que las fábricas enteras no viajan).
V (VaultBreak) remontó a t 2,87 en NQ con la traducción corregida (F-FS-IL-REMEDICION-V-CANDIDATA). Nico pregunta si tiene una curva
estable en algún otro mercado: la ruptura de un rango de ruido diario es un mecanismo genérico de volatilidad, no propio del Nasdaq.

## Diseño 1: piezas (familia MECANISMOS_PIEZAS)
Sobre las MISMAS operaciones de fábrica (misma entrada, mismo lado, mismo riesgo inicial), en R brutas del riesgo inicial:
- FAB: la fábrica sin tocar. CIERRE: misma entrada y stop, sin objetivo ni salida técnica, sale al cierre de las 16:00 NY del día.
- SINSTOP: lado × (cierre 16:00 − entrada) / riesgo. LARGO: siempre comprado, misma ventana, sin stop (exposición de la ventana).
- OTRO_DIA (placebo de fecha desplazada): mismo minuto, mismo lado, mismo riesgo en otra sesión DESC a ±1–5 sesiones (sorteo con la
  semilla fija), sin stop hasta las 16:00; nunca una sesión de empalme.
Cinco pruebas por estrategia (diferencias pareadas, error agrupado por mes, p bilateral):
1. SALIDA = FAB − CIERRE: ¿la salida de fábrica agrega sobre aguantar hasta el cierre? (En SOM: ¿aguantar de noche hasta el viernes
   agrega sobre cerrar el mismo día?)
2. STOP = CIERRE − SINSTOP: ¿el stop agrega?
3. SENAL_DIA = SINSTOP − OTRO_DIA: ¿el lado acierta ESE día, o cualquier día a esa hora rinde igual? (placebo de fechas)
4. DIRECCION = SINSTOP − LARGO: ¿el lado agrega sobre estar comprado en esa ventana?
5. FILTRO, la pieza propia de cada una: T, dirección del KNN o de la sesión previa contra ruptura sola; R, con el filtro de VWAP 2,5 ATR
   contra las operaciones que el filtro saca (misma fábrica con el filtro apagado); Z, eficiencia ≥ 45 % contra las que saca; Franklin,
   con el lado del VWAP contra romper Londres con el VWAP en contra; SOM, con trailing a la EMA120 contra la misma entrada sin
   trailing (stop inicial, cierre del viernes 15:55, pareada). En T, R, Z y Franklin la diferencia es entre grupos (no pareada).
Estrategias y desde cuándo: T NQ desde 2021-02-10 (quiebre de `t_regimen`), R NQ desde 2008, Z NQ desde 2018 (como el lote 9), SOM NQ
«sin finde» desde 2008, Franklin NQ desde 2008. Fábricas llamadas desde el código existente sin cambiar parámetros (`t_regimen`,
`neto_pistas`, `quantlab_mt5`, `estrategias_scrapeadas`). SOM corre por tramo DESC contiguo; una posición abierta al final de un tramo
la cierra el motor (END_OF_DATA) y queda en la muestra (son pocas: SOM cierra cada viernes).
Lectura: BH q 0,10 sobre las pruebas con n ≥ 30 (las de n < 30 se reportan fuera de la familia). Una pieza «carga» si su prueba queda
nominada con signo positivo. Una pieza que no queda nominada no se declara muerta: se publica su MDE80 (≈ 2,8 × error estándar).

## Diseño 2: V por mercado (familia V_CURVA_ESTABLE)
VaultBreak de fábrica (`fundedsyncstack`, defaults del DLL: ruido 0,4, entradas 09:45–15:00 NY, hora 9 bloqueada, hasta 3 por día,
cierre 15:50) en los 14 futuros de `edgelab-nt8-m1-futuros` (ES, NQ, YM, RTY, GC, 6E, 6B, EMD, ZN, ZB, SI, HG, CL, NG). El stop y el
objetivo en dólares de NQ se escalan con las proporciones de NQ: stop 0,388 × ATR y objetivo 0,271 × ATR, con ATR = mediana del ATR20
de la sesión CME en las sesiones DESC de 2020 de cada mercado (el mismo escalado de `fundedsync_multiactivo_oro`; sin retornos). Tick
propio de cada mercado. Neto = bruto − fricción por viaje del contrato (micro donde existe) en R del stop. Una prueba por mercado: serie
mensual neta desde 2008 (meses DESC sin operaciones = 0), t unilateral de la media mensual.
«Curva estable», fijado antes de mirar (todas a la vez):
1. nominada por BH q 0,10 entre los 14;
2. puerta de costo: bruto medio por operación ≥ 2 × costo medio;
3. años positivos ≥ 65 % (años con al menos 3 meses DESC);
4. caída máxima de la curva mensual ≤ 12 meses de ganancia media (dd en R / R medio por mes).
NQ es calibración, no descubrimiento: los parámetros de V se fijaron mirando NQ con meses HOLDOUT
(F-FUNDEDSYNC-SIN-HOLDOUT-A5-PARA-VARIANTES); se reporta pero su veredicto no cuenta para «otro mercado».
Costos estimados (K33), declarados acá: EMD, ZN, ZB, SI, HG, CL y NG usan el spread estimado de `costos.py`; los otros siete son
medidos. Las fricciones van fijas en el código y el test las compara con `costos.friccion_rt_puntos` leído dentro de
`costos.estimados_permitidos`. Un mercado con costo estimado que salga estable queda «estable con costo
estimado» y no pasa de ahí sin medir su spread.

## Datos y frontera
- Sólo días DESC de `edgelab.holdout.a5_bloque`, filtrados dentro de Kaggle antes de leer (`lote9_intradia_desc.leer_desc`, filtro en
  pyarrow y assert que corta si entra una vela de otro bloque). Nunca REP, HOLDOUT, EMBARGO ni el bloque terminal; nada desde la sesión
  del 2026-10-01. Nada se baja a la nube de Duet: sólo el JSON de resultados y la tabla de operaciones DESC.
- Dos kernels en la cuenta principal de Kaggle (`piezas` y `v`), con la frontera bajada del commit y verificada por sha256.
- K68: excluye — toda operación cuya sesión es la de un empalme (`roll_nt8.detectar_rolls`) se descarta, también el otro día del
  placebo; las piezas cierran el mismo día; la fábrica de SOM, que puede quedar abierta de noche, se descarta si su salida cae en un
  empalme.

## Cómo podría refutarse
- Piezas: si ninguna de las 25 queda nominada, no hay pieza que llevar con estos datos; el paso 2 (transferencia) no se corre sobre
  esas estrategias y se publica el MDE de cada pieza. Si la única nominada es FILTRO o SALIDA de una sola estrategia, es propia de esa
  regla y tampoco se transfiere como mecanismo.
- SENAL_DIA ≤ 0 en una estrategia: su lado no acierta el día más que cualquier otro día a esa hora; lo que gana es la ventana o el
  stop, no la señal.
- V: ningún mercado distinto de NQ cumple las cuatro condiciones → V queda como regla del Nasdaq y no se lleva.

## Qué sigue según el resultado (paso 2, con su propio pre-registro)
La pieza nominada con mayor efecto que no sea propia de una sola regla se lleva a mercados con costo por R bajo (ES e YM con stop más
ancho o tenencia más larga, y los de este lote con fricción medida), con un pre-registro nuevo y sólo DESC. Un V estable fuera de NQ
pasa a REP con pre-registro propio. Nada de este lote va directo a papel ni a dinero.

Antecedentes: `python tools/antecedentes.py` con «ablación piezas mecanismo T R Z placebo de fechas» y «V vault curva estable por
activo multiactivo». Resultado: F-MULTIACTIVO-MECANISMOS-AL-NIVEL-DEL-AZAR (NO_REPETIR: elegir sobrevivientes de una grilla de
mecanismos genéricos; acá no hay grilla, son 5 pruebas fijas por estrategia), F-CATALOGO-MECANISMOS-V5-D1-SIN-COMBINACION y
F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO (NO_REPETIR, búsqueda masiva), F-SOM-TRANSFER-NO y F-TR-NO-TRANSFIERE-EUROPA (NO_REPETIR:
las fábricas enteras no viajan; por eso acá se desarma antes de transferir), F-MULTIACTIVO-INDICES-ORO-NO-DIVERSIFICA (NO_REPETIR),
F-FUNDEDSYNC-SIN-VENTAJA (NO_REPETIR, V de fábrica en NQ ≈ 0 con la traducción vieja) y F-FS-IL-REMEDICION-V-CANDIDATA (PISTA_VIVA, V
t 2,87 con la traducción corregida), F-SENALES-ESTABLES-SOM-FRANKLIN, F-FUNDEDSYNC-T-KNN, F-R-ATRPHASE-EN-R, F-Z-SEVERIDAD-DOSIS-RESPUESTA
y F-CANASTA-T-R-ZBANDA-PROP (PISTA_VIVA), F-FUNDEDSYNC-SIN-HOLDOUT-A5-PARA-VARIANTES (PALANCA_DE_DISENO). Ramas abiertas revisadas
(PR 216–231): ninguna mide piezas de estas reglas ni V fuera de NQ.
Cambio respecto a falla previa: no se eligen sobrevivientes de una grilla (cada prueba está fija antes de mirar y es una sola por pieza y
estrategia) y no se transfiere una fábrica entera: primero se identifica la pieza que carga y sólo esa viaja, en otro pre-registro.
Potencia previa: cálculo de lápiz con desvío ≈ 1 R por operación en la diferencia (conservador: las diferencias pareadas tienen menos)
y el agrupamiento por mes: operaciones esperadas en DESC T ≈ 750, R ≈ 400, Z ≈ 120, SOM ≈ 1.500, Franklin ≈ 1.000 → MDE80 ≈ 0,10 R
(T), 0,14 R (R), 0,26 R (Z), 0,07 R (SOM), 0,09 R (Franklin). Las piezas de Z y el FILTRO de R (pocas excluidas) casi no tienen
potencia: SOLO_VALOR_ESPERADO (MDE-A1); T, SOM y Franklin son CONFIRMABLE para efectos ≥ 0,1 R. V: ≈ 130 meses DESC por mercado; MDE80
de la media mensual ≈ 2,5 × desvío mensual / √130 ≈ 0,22 desvíos mensuales.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (fricción propia de cada mercado, costos
estimados declarados), §4 (valor esperado sin confirmación), §7 (perillas y episodios), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no hay perillas ni grilla; cada pieza es una sola modificación de la fábrica sobre las mismas operaciones.
Se reporta con `edgelab.research.diagnostico_grilla`: operaciones por mes de cada estrategia y de cada mercado de V, número efectivo de
pruebas (las cinco piezas de una estrategia están correlacionadas: comparten operaciones), y si la diferencia depende de uno o dos
meses (episodios).
Frecuencia: T ≈ 19 operaciones por mes, R ≈ 3, Z ≈ 2, SOM ≈ 11, Franklin ≈ 8 en NQ; V hasta 3 por día y mercado. Las piezas no cambian
la frecuencia (miden la misma operación de otra manera); V se compara en R neto por mes y consistencia mensual.
Pregunta 1: ¿gana? En piezas, ¿qué pieza carga la ganancia bruta? (diferencias contra cero, BH q 0,10 entre 25). En V, ¿qué mercado
tiene curva estable? (las cuatro condiciones, BH q 0,10 entre 14).
Pregunta 2: ¿de dónde? Las piezas SON la pregunta 2 de estas cinco reglas: placebo de fechas (SENAL_DIA), exposición equivalente
(DIRECCION), stop y salida. Para V se reporta la curva de compras y la de ventas por separado y el reparto por año; no mata.
