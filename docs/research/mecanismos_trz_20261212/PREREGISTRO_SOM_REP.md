# SOM sin trailing en los meses REP — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. Familia nueva `SOM_SIN_TRAIL_REP` (2 pruebas, hija de `MECANISMOS_PIEZAS`). Etapa EF4 (réplica en REP de A5,
una sola lectura por familia). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/mecanismos-trz-20261212`. Código congelado: `tools/lote10_som_rep.py` (VERSION `lote10_som_rep_20261212`),
`config/lote10_som_rep_sesiones.json` (804 días hábiles REP en 36 tramos, 2008-01 a 2026-08; ninguno desde la sesión del 2026-10-01) y
`tests/test_lote10_som_rep.py`, committeados con este pre-registro. `tools/lote9_intradia_desc.sesiones_desc` gana un argumento de ruta
(mismo lector para el archivo de REP), sin cambio de cálculo.
Origen: `RESULTADO.md` de este directorio, «Qué sigue» 2 — en DESC (130 meses, 2.175 operaciones de SOM en NQ con las dos salidas) la
prueba FILTRO de SOM dio FAB − SIN_TRAIL = −0,074 R por operación (EE 0,031, t −2,40, nominada por BH entre 23). La hipótesis sale sólo de
DESC; no se eligió mirando REP.
Momento: escrito antes de leer cualquier vela de REP para esta hipótesis. Aviso honesto: los meses REP ya se leyeron con SOM de fábrica
dentro de otras familias (el filtro de gamma sobre la canasta T+Franklin+SOM, F-GEX-DIA-TENDENCIA-REV); esa lectura no mira la salida
sin trailing ni la diferencia pareada, y no participó en elegir esta hipótesis.

## Justificación económica
SOM entra en la apertura de Nueva York a favor del momentum de la primera vela de 5 minutos y sostiene hasta el viernes. El trailing a la
EMA120 de 5 minutos sale en retrocesos normales de un movimiento de varios días: corta la cola derecha de las semanas de tendencia, que
es donde está la ganancia de una regla de momentum. Sin trailing, la misma entrada con el mismo stop inicial captura esa cola. Si el
mecanismo es momentum de varios días, sostener tiene que rendir más que salir en el primer retroceso.

## Qué se mide (una sola lectura de REP)
Las operaciones de SOM de fábrica en NQ (`som_nq` del lote 10, por tramo contiguo, con las mismas exclusiones K68 de empalmes y el
mismo filtro de entrada de `piezas`), y para cada una la salida sin trailing (`som_sin_trail`: mismo stop inicial, cierre del viernes
15:55 NY). Desde 2008-01-01.
- **H1 `SOM_SIN_TRAIL_NETO`**: R neto por operación sin trailing = bruto − fricción canónica de NQ (1,9775 puntos por viaje) / riesgo
  inicial. Hipótesis > 0.
- **H2 `SIN_TRAIL_MENOS_FAB`**: diferencia pareada SIN_TRAIL − FAB por operación (la fricción se cancela). Hipótesis > 0.
- Estadística: media por operación con error agrupado por mes; p unilateral por inversión de signo por mes
  (`banco_eventos.estabilidad`, 20.000 permutaciones, 5 bloques cronológicos de meses); BH q 0,10 sobre las 2.
- Veredicto (MDE-A1, `veredicto` en el código): SIN_POTENCIA con < 30 sesiones; CONFIRMADA = nominada por BH, ≥ 4/5 bloques positivos,
  media > 0 y, en H1, puerta de costo (bruto ≥ 2 × costo); si el extremo alto del IC 90 % queda bajo el umbral útil (H1: 0,10 R; H2: 0)
  → EN_CONTRA si la media ≤ 0, NO_GANA si es positiva; el resto NO_CONCLUYENTE. El MDE80 se publica y no veta.
- LORD++: las dos p se pasan después, en local, por `LibroLord().probar("SOM_SIN_TRAIL_REP", "REP_20261212", …)`. CONFIRMADA exige
  además que LORD++ la rechace; si BH la nomina y LORD++ no, queda `NOMINADA_SIN_LORD` (se informa así).
- Descriptivo (no es prueba): R neto de fábrica en los mismos meses, R neto sin trailing por año, operaciones por mes, fracción que pasa
  la noche, y la reproducción de la cifra DESC del lote 10 (debe dar FAB − SIN_TRAIL = −0,074 con n 2.175; si no, la corrida no se lee).

## Orden dentro de la corrida
(1) DESC: efecto de desarrollo, sd por operación (EE agrupado por mes × √n) y operaciones esperadas en REP (operaciones DESC por sesión
DESC × sesiones REP, contando sesiones del calendario, sin leer velas de REP) → plan MDE-A1 con `analizar_tabla.potencia_replica` (α
0,10/2, efecto supuesto = máx(0,10, mitad del de desarrollo)). (2) Recién después lee las velas REP y prueba. El plan clasifica,
CONFIRMABLE o SOLO_VALOR_ESPERADO; no frena la lectura (MDE-A1).

Potencia previa: estimada con lo publicado del lote 10 antes de correr. SOM DESC: 2.175 operaciones en 2.765 sesiones DESC → ≈ 632
operaciones esperadas en las 804 sesiones REP. H1: efecto de desarrollo ≈ +0,097 R (FAB neto +0,023 más la diferencia 0,074), efecto
supuesto 0,10; con sd por operación 1,0 / 1,3 / 1,6 la potencia es 0,81 / 0,61 / 0,47 → CONFIRMABLE salvo con el desvío alto. H2: efecto
supuesto 0,10 (piso), sd ≈ 0,8–1,3 → 0,93–0,63. El plan definitivo es el que la corrida calcula en DESC en el paso (1).

## Regla de corte (si pasa a forward o a cartera)
La misma del régimen (`PREREGISTRO_REGIMEN.md`): monitor secuencial con futilidad a 50 % del R por operación de REP (α 0,10); corte duro
si 12 meses seguidos de forward suman R < 0. No sube de tamaño antes de EDGE_CONFIRMADO en forward. Pedido de Nico sobre edges que no
funcionaron siempre: se informa el R por año de REP y, si 2020–2026 difiere del resto, se dice; no se elige una ventana después de ver.

## Cómo podría refutarse
- H2 EN_CONTRA o con media ≤ 0: el trailing no resta fuera de DESC; lo de DESC era ruido y SOM queda como está.
- H1 NO_GANA o EN_CONTRA: sin trailing no hay ventaja neta útil aunque reste menos; no se cambia la regla.
- La cifra DESC no se reproduce: error de código; no se interpreta REP.

Antecedentes: `python tools/antecedentes.py "SOM sin trailing hasta el viernes"`: F-SOM-TRAILING-RESTA (PISTA_VIVA, el origen),
F-AJUSTE-FINO-NO-PAGA (PALANCA_DE_DISENO: mover una perilla de una regla validada no suele mejorar fuera de la muestra; por eso va a REP y
no se cambia la regla en DESC), F-SOM-QUANTLAB-NQ (PISTA_VIVA, la regla de fábrica), F-SOM-TRANSFER-NO (NO_REPETIR: no se traslada a
otras aperturas; esto es NQ), F-GEX-DIA-TENDENCIA-REV (REP de A5 ya leído para SOM de fábrica en otra familia; declarado arriba).
Cambio respecto a falla previa: la variante sale de una ablación con una sola diferencia (el trailing), no de una grilla; se prueba una
vez, en meses no usados para elegirla.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo REP y DESC de A5, el código corta si DESC y REP se pisan o si hay una sesión
posterior al 2026-09-30; nada de HOLDOUT ni EMBARGO), §3 (fricción canónica de NQ, la misma del lote 10), K49 (operaciones esperadas en
REP contadas en sesiones antes de leer, no filas), K68 (empalmes excluidos como en el lote 10).
- K68: excluye — sesiones de empalme de `roll_nt8.detectar_rolls` fuera, también la de salida de cada operación.

Diagnóstico de mecanismo: no aplica — sin grilla ni perillas; una sola variante (sin trailing) contra la fábrica, pareada por operación.
Episodios: R neto por año y por bloque van en el resultado.

Frecuencia: la de SOM de fábrica en NQ (≈ 17–18 operaciones por mes en DESC; una por día como máximo). No cambia: se compara en R neto
por mes contra la fábrica en los mismos meses.

Pregunta 1: ¿gana? R neto por operación sin trailing en REP (H1), con la puerta de costo.
Pregunta 2: ¿de dónde? Si gana por sostener la cola de la semana (H2 > 0 y más ganancia en las operaciones que pasan la noche) o sólo por
el bruto de la entrada (H2 ≈ 0).

Aporte al referente: decide con datos no usados si una sola pieza (el trailing) le resta ≈ 0,07 R por operación a una regla que ya gana
bruto, sin abrir el holdout.
