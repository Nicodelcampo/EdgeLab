# Pre-registro: ruptura_previa_nq_rep_20261226 (`RUPTURA_PREVIA_NQ`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF3 (**una sola lectura de `REP`** de A5 desde 2020; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Abrí rep así vemos el comportamiento total de la regla».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `docs/research/ruptura_previa_nq_holdout_20261226/RESULTADO.md` (HOLDOUT +0,40 R, p 0,014; floja desde 2025); ORB_CONTEXTO en REP (`orb_contexto_nq_rep_20261223`, positivo sin llegar al corte).
Cambio respecto a falla previa: ninguno en la regla. Misma ficha, código y datos sellados que en la lectura de HOLDOUT.
Potencia previa: remuestreo de los 67 meses de DESC y HOLDOUT a 14 meses, p <= 0,05: 0,62 con el efecto medido, 0,27 con la mitad, 0,08 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** a las 09:30 entra el flujo grande del contado; con ayer sin avance, VIX tranquilo y noche a favor quedan posiciones por ajustar y la ruptura del rango previo sigue.
- **Cómo podría refutarse:** neto <= 0 en REP, o un neto que no supere a la misma ruptura en días sin contexto.

## Decisión declarada antes de leer

- Decide sólo REP: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto con costo adverso > 0; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0.
- **Descriptivo, no decide:** la regla entera (DESC, REP y HOLDOUT), lo que queda fuera de DESC (REP y HOLDOUT, 35 meses), 2020-2024 contra 2025-2026, y 2025-2026 sólo fuera de DESC.
- El total incluye DESC, donde se eligió la regla: está inflado. El número para planear es el de fuera de DESC.
- No se ajusta nada después de leer, ni se leen vecinos en REP. El nivel de LORD++ se publica aparte.
- Lo esperado en REP: unas 130 operaciones; entre +15 y +79 R con el efecto medido, entre −7 y +53 R con la mitad.

## Lo que hay que saber para auditarla

- **Orden invertido:** HOLDOUT se leyó antes que REP. La regla no cambió en el medio, pero la decisión de abrir REP se tomó sabiendo que HOLDOUT salió a favor.
- **REP no es del todo virgen:** ORB_CONTEXTO, pariente cercana en el mismo mercado, ya se leyó en estos meses (+0,057 R). Ésta, no.
- **Antes de registrar** no se calculó ni contó nada de REP para esta regla; el ensayo usa sólo DESC y HOLDOUT.
- De 2025-2026 hay cuatro meses de REP (2025-01, 2025-05, 2026-06, 2026-08): alcanzan para describir, no para decidir si se apagó.
- Los días de embargo entre bloques no se calculan. El deslizamiento en la apertura no está medido.

K68: excluye — sesión con empalme roll_nt8, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: la misma ruptura en días con 0 o 1 contexto.
Encaje: cuenta=intradia_prop; ops_mes=9.3; ops_rep=130; potencia_rep=0.62; bruto_sd=0.16
Frecuencia: ~9,3 operaciones por mes; ~130 en 14 meses de REP.
