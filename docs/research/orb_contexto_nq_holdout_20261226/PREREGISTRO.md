# Pre-registro: orb_contexto_nq_holdout_20261226 (`ORB_CONTEXTO`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF4 (**una sola lectura de `HOLDOUT`** de A5 desde 2018, bajo A6-2, y relectura descriptiva de `REP`; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Abrí rep y holdout para orb».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `orb_contexto_nq_rep_20261223` (REP +0,057 R por operación, p 0,108); `docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md`; `ruptura_previa_nq_holdout_20261226` y `ruptura_previa_nq_rep_20261226`; F-ORB5-BRUTO-ESTABLE.
Cambio respecto a falla previa: la regla es la misma. Se corrige el reloj, que en la lectura de REP iba un minuto tarde; el rango va de 09:30 y no de 09:31.
Potencia previa: remuestreo de los 60 meses DESC a 27 meses, p <= 0,05: 0,98 con el efecto medido, 0,53 con la mitad, 0,04 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** a las 09:30 entra el flujo grande del contado; con ayer sin avance, VIX tranquilo y noche a favor quedan posiciones por ajustar y la ruptura del rango inicial sigue.
- **Cómo podría refutarse:** neto <= 0 en HOLDOUT, o un neto que no supere a la misma ruptura en días sin contexto.

## Regla congelada (`FICHA.json`, sha256 `6f5991c626839108…`; código y datos con los sellos de `ruptura_previa_nq_holdout_20261226`)

- NQ. Primer cierre de 5 minutos fuera del rango de los primeros 15 minutos y, aparte, del de los primeros 60, hasta 330 minutos después de las 09:30. Entra en el minuto siguiente; hasta dos operaciones por día, una por vez.
- Al menos 2 de 3 contextos: ayer de ida y vuelta, VIX sin salto, noche a favor. Stop de 0,4 del rango medio de 20 sesiones. Sale con dos cierres de 5 minutos del otro lado del VWAP, o 15:55. Desde 2018-01-01.
- **Costo que decide: MNQ**, más caro que el del mini y el que entra en una cuenta chica. El de NQ se informa aparte.
- **Unidad: el día operado** (suma de sus una o dos operaciones). En DESC son 594 días y 748 operaciones, neto +0,160 R por día.

## Decisión declarada antes de leer

- Decide sólo HOLDOUT: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto con costo adverso > 0; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0. Por A6-2 no confirma ni cambia tamaño por sí sola.
- **REP ya estaba gastado:** se recalcula con el reloj bien puesto y no agrega una prueba. Su veredicto publicado (sin potencia) no cambia.
- **Descriptivo, no decide:** la regla entera, REP y HOLDOUT juntos, 2018-2024 contra 2025-2026, y la correlación con la ruptura previa.
- No se ajusta nada después de leer, ni se leen vecinos. El nivel de LORD++ se publica aparte.
- Lo esperado en HOLDOUT: unos 267 días operados; entre +28 y +58 R con el efecto medido, entre +6 y +36 R con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** elegida en DESC entre unas 130 variantes. El efecto de DESC está inflado.
- **HOLDOUT no es del todo virgen:** hoy mismo se leyó ahí la ruptura previa, pariente cercana (correlación diaria de 0,4 a 0,5 en DESC), y salió a favor. Antes, un ORB de 5 minutos sin contexto. Esta lectura no es una prueba independiente de aquélla.
- **Antes de registrar** no se calculó ni contó nada de HOLDOUT ni de REP; el ensayo muestra sólo DESC.
- **Verificación en DESC:** el código independiente del 23-dic, con el reloj corregido, coincide a un centésimo de R en 582 de 592 días comunes.
- El deslizamiento en la apertura no está medido.

K68: excluye — sesión con empalme roll_nt8, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en HOLDOUT contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: la misma ruptura en días con 0 o 1 contexto.
Encaje: cuenta=intradia_prop; ops_mes=12.5; ops_rep=267; potencia_rep=0.98; bruto_sd=0.21
Frecuencia: ~9,9 días operados y ~12,5 operaciones por mes; ~267 días en 27 meses de HOLDOUT.
