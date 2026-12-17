# Pre-registro: gas natural tras el informe de inventarios, con spread medido (`NG_EIA_CONTINUACION_20261217`, 2 pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y, sólo si pasa, `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` no se leen).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `G15__NG__sentidocont` de la fábrica SQX (DESC desde 2012 en CFD/continuo, 407 operaciones, t +0,66 en dólares por unidad, le gana a 10 de 10 placebos). La contraria (reversión) perdió, t −3,43, y no se repite. Al mirar ese archivo se imprimió un resumen que mezclaba placebos y todos los bloques: no informa el signo de la REP de esta regla.
Cambio respecto a falla previa: el spread era estimado en 2 ticks y medido es 1,07 (`docs/research/spread_no_equity_20261217/RESULTADO.json`); el resultado se mide en R de volatilidad y no en dólares, porque el gas valió entre 2 y 13; y se usa el futuro real desde 2008.
Potencia previa: unas 540 operaciones DESC. Con un efecto de 0,08 desvíos, t 1,9; con 0,12, t 2,8. La REP (unas 155) sola no confirma: refuta el signo.

## Regla (congelada de G15, sin perillas nuevas)
Jueves con sesión normal. Las velas del cargador se marcan por apertura (el salto del informe cae en la de 10:30). Movimiento = cierre de la vela 10:44 − apertura de la vela 10:30 (NY). Entra a favor en la apertura de la vela 10:45 y sale en la apertura de la vela 14:25 (o la primera hasta 14:35). Stop a 0,5·ATR20 de las sesiones previas, con hueco. 1 R = distancia al stop.
1. `NG_CONT`: cualquier movimiento distinto de cero.
2. `NG_CONT_U15`: sólo si el movimiento supera 0,15·ATR20 (umbral que ya usó F14).
Semanas con feriado: el informe sale otro día y no se sigue (declarado).

## Costos
`costos.friccion_rt_puntos("NG")` base y adverso, con el spread medido. El spread en el minuto del informe puede ser mayor; se entra 15 minutos después.

## Decisión
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 2, bruto ≥ 2 × costo, neto adverso > 0 y p de placebo ≤ 0,10.
- Placebo: la misma regla a la misma hora los demás días de la semana (400 sorteos de igual cantidad; con reposición si hay menos días sin informe que con informe, ajuste técnico hecho antes de ver resultados).
- REP: una sola lectura y sólo de las nominadas. `REPLICA` si neto > 0 y p ≤ 0,10; `SIN_POTENCIA` si neto > 0; si no, `NO_REPLICA`.
- Se informa 2022–2026 aparte: si el neto ahí es ≤ 0, no se opera aunque replique (aprendido en `gotobi_usdjpy_20261217`).

## Justificación económica y cómo podría refutarse
- **Justificación económica:** el dato cambia el balance físico del gas y parte de los participantes ajusta posiciones durante horas; el precio absorbe de a poco. No depende de los índices de acciones y cierra el mismo día.
- **Cómo podría refutarse:** neto ≤ 0, o que los demás días a la misma hora rindan igual.

K68: excluye — sesiones con empalme de contrato afuera.
Diagnóstico de mecanismo: no aplica — una regla fija y su versión con umbral ya usado.
Pregunta 1: media mensual neta contra cero en DESC, BH (q = 0,10) sobre 2 pruebas; REP aparte.
Pregunta 2: exceso sobre la misma regla en días sin informe (400 sorteos).
Frecuencia: unas 4 operaciones por mes la primera; la segunda, menos.
