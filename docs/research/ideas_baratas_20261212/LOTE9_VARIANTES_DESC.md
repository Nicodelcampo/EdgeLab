# Lote 9 de la ronda 2: variantes operables de IBS y temporada de resultados, lectura DESC (2026-12-12)

Estado: PREREGISTRO, escrito y commiteado antes de correr. Familia nueva `IDEAS_BARATAS_VARIANTES_L9`, 34 pruebas, dependiente de sus
madres (`LINAJES.jsonl`). Etapa EF2 (DESC de A5). REP no se lee.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Rama `claude/generador-ronda2-20261211` (PR 211).

## Por qué este lote

Nico (2026-12-12): «probá estrategias seleccionando la mejor materia prima» y «basate en lo que ya funciona bien». La materia prima que
replicó es la regla IBS de índices (Carril 2 / ATH en NQ, transferida sin tocar a ES, YM, RTY y EMD: `RESULTADO_LOTE6_DESC.md` y
`RESULTADO_LOTE7_REP.md`) y la temporada de resultados (TEMPORADA_RESULTADOS__RTY gana en REP con 33 operaciones; en DESC las madres
son planas, +0,010 y +0,016 R/op). Este lote no busca reglas nuevas: prueba versiones de esas dos madres que se puedan operar en una
cuenta prop (sin cruzar el cierre de CME) o que cambien una sola cosa con una razón económica, y decide con una regla fijada acá.

## Celdas (34 pruebas nuevas y 7 madres recalculadas)

Cada variante cambia una sola cosa respecto de su madre. R = ATR20 conocido al entrar; costo canónico de `edgelab/costos.py` por
mercado, el mismo del lote 6 (base y adverso). Las madres se recalculan en la misma corrida sólo para la comparación pareada por mes
y no se cuentan como pruebas.

- Madre IBS (ES, NQ, YM, RTY, EMD): compra a las 15:55 NY si el IBS de 09:31 a 15:55 es menor que 0,10; vende a las 15:55 del primer día
  con IBS mayor que 0,5; tope 10 sesiones. Es la regla del lote 6 sin cambios.
  - `IBS_U20`: el umbral de entrada pasa de 0,10 a 0,20 (más operaciones, misma salida).
  - `IBS_VOLALTA` y `IBS_SIN_VOLALTA`: la madre partida por el régimen `vol_alta` del catálogo v1 (ATR20/precio sobre el percentil 80
    de las 250 sesiones previas, conocido al cierre previo). Las dos mitades suman la madre; informan el peso por régimen.
  - `IBS_GLOBEX`: misma señal a las 15:55 de d, pero entra a la apertura de CME (18:00) de la sesión siguiente y sale a las 09:30 de esa
    misma sesión. No cruza el cierre diario de CME, así que entra en una cuenta prop que no permite mantener de una sesión a otra.
  - `IBS_STOP15`: la madre con un stop a 1,5 ATR20 por debajo de la entrada (un hueco por debajo del stop sale a la apertura).
- Madre TEMPORADA_RESULTADOS (ES, RTY): compra la semana completa (apertura CME del lunes → viernes 16:00) si el lunes cae entre 10 y 45
  días después del cierre del trimestre; control: las demás semanas. Es la regla del lote 6 sin cambios.
  - `TR_GLOBEX`: cada sesión de esas semanas, 18:00 → 09:30 (compatible con prop); control: lo mismo en las demás semanas.
  - `TR_RTH`: cada sesión de esas semanas, 09:30 → 16:00 (compatible con prop); control: lo mismo en las demás semanas.
  - `TR_STOP20`: la madre con un stop a 2 ATR20 por debajo de la apertura del lunes.
  - `TR_HERMANO` en NQ, YM y EMD: la madre sin tocar en los mercados hermanos donde no se midió.
- Implementación: `tools/kaggle_ideas_baratas_variantes_desc_20261212.py` (genera el kernel `tools/kaggle_grilla/ideas_baratas_lote9_variantes_main.py`,
  test `tests/research/test_kaggle_ideas_baratas_variantes.py`). Reutiliza el cuerpo del lote 6 (lector, ATR, `oper`, `leer_celda`,
  `temporada`, `exceso`, `bh`, semilla 20261212); sólo agrega las variantes y la comparación pareada con la madre.
- Datos: `nicolasbuttaro/edgelab-nt8-m1-futuros`, filtrado dentro de Kaggle a los tramos DESC de A5 antes de pasar a pandas, con `assert`
  por sesión. Ninguna sesión desde el 2026-10-01.
- K68: excluye — las sesiones o ventanas de tenencia con empalme de contrato no se operan; el lector es el del lote 6 con `roll_nt8`.

## Regla de decisión (fijada antes de correr)

1. Familia de BH: las 34 variantes, q 0,10 sobre el p de bootstrap de la serie mensual neta. Las madres no entran.
2. Por madre y mercado se elige a lo sumo una variante, la primera de este orden que esté nominada por BH y lea GANA (IC 90 del Sharpe
   sobre 0,30): IBS → `IBS_GLOBEX`, `IBS_STOP15`, `IBS_U20`, `IBS_VOLALTA`; temporada → `TR_GLOBEX`, `TR_RTH`, `TR_STOP20`. El orden
   pone primero lo que se puede operar en prop y después lo que acota la pérdida; no sale de ningún resultado.
3. Una variante que no es compatible con prop (`IBS_STOP15`, `IBS_U20`, `IBS_VOLALTA`, `TR_STOP20`) además tiene que mejorar a su madre:
   IC 95 % de la diferencia mensual pareada (variante − madre) sobre cero. Las compatibles con prop (`IBS_GLOBEX`, `TR_GLOBEX`, `TR_RTH`)
   no necesitan mejorarla: aportan algo que la madre no da (se pueden operar en la cuenta).
4. `TR_HERMANO` entra por su mercado si está nominada por BH y lee GANA.
5. `IBS_SIN_VOLALTA` nunca se elige: con `IBS_VOLALTA` es la partición del régimen y sólo informa el peso.
6. Lo elegido pasa a papel del forward como pata dependiente de su madre (no como diversificación) y entra a la cartera débil con
   DESC solamente. La confirmación es el forward; el REP de estas variantes no se lee.
7. Si nada se elige, este lote no suma ninguna estrategia y se publica igual con todas las celdas.

Justificación económica: IBS compra después de una sesión que cerró en el piso de su rango (provisión de liquidez al cierre, Connors;
replicada en NQ y transferida a cuatro índices). La reversión se cobra mayormente de noche, así que el tramo 18:00 → 09:30 debería
conservar buena parte del efecto sin cruzar el cierre de CME. La temporada de resultados concentra flujo comprador y la deriva de los
anuncios (Barber et al. 2013, «earnings announcement premium»), que se reparte entre la sesión regular y la noche.
Cómo podría refutarse: si `IBS_GLOBEX` da R neto por operación ≤ 0 en los cinco mercados, la ventaja de IBS no sobrevive a la restricción
de prop y la regla sigue sólo en futuros sin límite de sesión; si ninguna variante con stop mejora a su madre, el stop no es una
palanca (como dice F-VENTAJA-EN-PUNTOS-NO-ESCALA); si `TR_GLOBEX` y `TR_RTH` no superan a su control, la temporada no tiene ventaja
intradía y lo de RTY en REP queda como semana completa.
Antecedentes: `python tools/antecedentes.py "IBS variantes horario Globex stop regimen volatilidad temporada resultados RTY prop"` —
F-VENTAJA-EN-PUNTOS-NO-ESCALA (stop y tamaño no son palancas: prior bajo para las variantes con stop), F-MOTOR-SWING-PROP (IBS con
tendencia es la misma fuente que Carril 2), F-C2VZ-VENTAJA-NOCTURNA (en prop, la ventana compatible es 18:00 → 09:30), F-LUCID-SIN-OVERNIGHT,
F-CARRIL2-CIERRE-SIN-DIFERENCIA, F-REVERSION-CORTA-APAGADA-2018, F-MOTOR-MINI-BUILDER-INTRADIA-REFUTA (la frecuencia alta intradía en
índices no salió), F-IBS-INDICES-TRANSFIERE-DESC y F-IBS-INDICES-TRANSFIERE-REP (las madres), F-ATH-IBS-NQ-REPLICA-REV (la madre de NQ;
su DESC ya se vio en ATH, así que las celdas de NQ no son lectura ciega del mecanismo, sólo de la variante) y F-CARRIL2-EMD-VIRGEN.
Potencia previa: `python tools/potencia_previa.py --conteo` con el n de DESC planeado por celda (IBS: 42 a 371; temporada: 98 a 880):
34 pruebas en la familia de BH y 0 sin potencia previa. Sin potencia de confirmación (MDE-A1: SOLO_VALOR_ESPERADO); decide la regla de
arriba y el valor esperado en la cartera débil.
Diagnóstico de mecanismo: cada variante mueve una sola perilla de su madre (umbral, régimen, ventana horaria, stop o mercado), sin
grilla sobre ninguna: una celda por perilla y mercado. Se publican operaciones por celda, la diferencia pareada con la madre y, para
`IBS_VOLALTA`/`IBS_SIN_VOLALTA`, las dos mitades del régimen. El número efectivo de variantes es menor que 34 (las cinco variantes de IBS
de un mercado comparten la señal), por eso la decisión pide BH sobre las 34 y no sobre menos.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (costo canónico y adverso), §4 (decisión por
valor esperado sin confirmación), §7 (diagnóstico de mecanismo), §10 (frecuencia por mes), §11 (dos preguntas).
Frecuencia: madres de IBS ≈ 3 operaciones por mes y por mercado; `IBS_U20` ≈ 1,6 veces eso; temporada ≈ 1 semana por mes en la madre y
≈ 4 a 5 sesiones por semana elegida en `TR_GLOBEX` y `TR_RTH`. Se compara contra la madre en R neto por mes y en meses positivos
(diferencia pareada), no en R por operación.
Cambio respecto a falla previa: no es una grilla masiva (F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO, F-EXTERNAS28-DUAL-THRUST): 34 celdas,
una perilla cada una sobre dos madres que ya replicaron, con BH sobre las 34. El régimen `vol_alta` no reemplaza a la madre como filtro
(F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES): se elige sólo si mejora a la madre por mes en la diferencia pareada, no por R por operación. El
stop es por operación, no un freno diario de cartera (F-FRENO-DIARIO-NO), y tiene la misma exigencia de mejorar a la madre por mes.
`IBS_GLOBEX` y `TR_GLOBEX` usan sólo el tramo nocturno, que es donde F-C2VZ-VENTAJA-NOCTURNA midió la ventaja; no repiten la versión
intradía de sesión regular que ese factor refutó (`TR_RTH` sí es esa sesión, y se publica contra su control). F-ORB-EMA20-NQ-STOP-OPUESTO
y F-SELECTIVIDAD-INVERSA son otros mecanismos (ruptura de apertura y pureza de tendencia); coinciden sólo en palabras.
Pregunta 1: ¿gana? Serie mensual neta de cada variante en DESC, IC 90 del Sharpe contra 0,30 (LECTURA-A1) y BH sobre las 34.
Pregunta 2: ¿de dónde? Contra su madre en el mismo mercado y los mismos meses (diferencia pareada) y, en temporada, el exceso sobre el
control de las demás semanas con la misma ventana horaria.
