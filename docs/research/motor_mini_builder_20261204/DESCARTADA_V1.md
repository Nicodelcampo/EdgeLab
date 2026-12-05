# MOTOR_MINI_BUILDER v1: corrida DESCARTADA (2026-12-05)

Estado: DESCARTADA — no se lee. Resultados movidos a `descartada_v1_cruce_huecos/` (p_Fisher 0,034 inválido).

Causa raíz: REP son meses sueltos de A5 concatenados. La evaluación (trailing 2 ATR, hasta 48 barras) dejaba operaciones abiertas
al final de un mes REP y las cerraba en el siguiente, meses después, con todo el movimiento del hueco en un índice alcista. Las reglas de
fin de mes (TOM) que eligió ES se benefician de lleno. Medido con las 30 reglas reales de ES: +1,48 R/op con cruces; **−0,07 R/op**
anulando las señales de las 49 barras previas a cada hueco (9 % de las barras). Una mediana de +1,3 R/op con trailing ya era imposible.

Corrección: `run_motor_mini_builder._mascara_cruce_huecos` (test `test_motor_no_cruza_huecos_entre_bloques_a5`). Se relanza la misma
prueba pre-registrada (motor, selección en DESC, K, nulos y estadístico sin cambios); sólo cambia la evaluación en REP.
Pendiente conocido (no cambia esta prueba): la selección en DESC tiene el mismo sesgo de huecos, igual para reales y nulos.
