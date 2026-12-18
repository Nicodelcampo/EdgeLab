# Pre-registro: ibs_multiplicador_prop_20261217 (`IBS_MULTIPLICADOR_PROP`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF3 (lectura de REP de A5; DESC ya explorado; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados y descartados al cargar).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `F-IBS-SESION-SIGUIENTE-PROP` y `F-LENTE-TENDENCIA-ROMPE-REVERSION` (hoy). El informe de Gemini (`profundizacion_ibs_rth_y_lentes_tecnicas_20261217.md`, recibido por Nico) midió en DESC que en sesiones tras IBS < 0,20 del NQ las estrategias de la cartera Lucid ganan más (Franklin ≈ 6×, T, R, RQ5 ≈ 1,9×) y Z se da vuelta. Idea de Nico: el IBS como multiplicador o filtro de otras lógicas en la misma dirección.
Cambio respecto a falla previa: no es una regla nueva; se lee en REP (no mirado por nadie) si el condicionamiento que Gemini vio en DESC repite.
Puerta previa (sin mirar ganancias): no aplica (operaciones de estrategias existentes con su costo ya cargado por `tools/cartera_lucid.py`).
Potencia previa: (conteo sin resultados) 8 estrategias de la cartera Lucid (corridas NT8 2019–2026, `tools/cartera_lucid.cargar`): DESC 3.545 operaciones (759 en 202 sesiones con IBS bajo), REP 1.148 (234 en 65 sesiones), 16 meses REP. R de cada estrategia en desvíos propios. Con una diferencia real de 0,15 desvíos y agrupamiento por sesión, t ≈ 1,3 en REP; con 0,25, t ≈ 2,1. Potencia baja para efectos chicos: un nulo no descarta el filtro.
Encaje: cuenta=intradia_prop; ops_mes=14; ops_rep=234; bruto_sd=0.06

## Regla (fija)
1. Operaciones de T_NQ, R_NQ, Z_NQ, V_NQ, RQ5_NQ, RQ5_ES, ES5N_ES y Franklin_NQ (`tools/cartera_lucid.ESTR`), bloque A5 por sesión con `edgelab.holdout.a5_bloque`; sólo DESC y REP.
2. IBS bajo = IBS de la sesión regular previa contigua del mismo índice (NQ o ES) < 0,20 (umbral de Gemini, fijado acá antes de mirar REP), con la tabla de `tools/ibs_dia_siguiente_rth_20261217.py`.
3. Estadístico: R medio (en desvíos de cada estrategia) en sesiones con IBS bajo menos R medio en el resto. p unilateral por permutación de la etiqueta entre sesiones (4.000).
4. Pruebas: TODAS las operaciones (definición de Gemini) y sólo LARGOS (el lado que da el IBS). Por estrategia, descriptivo.

## Decisión
- Confirma en REP si la diferencia es > 0 y pasa BH q 0,10 sobre 2. DESC se informa (ya explorado).
- Si confirma: se mide el filtro en la simulación de cuenta (más tamaño o sólo operar esos días), con pre-registro propio. Si no: el IBS sigue sólo como pata propia.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el día después de un cierre forzado en el mínimo trae flujo comprador y más rango; las estrategias de reversión y de compra de la mañana lo aprovechan.
- **Cómo podría refutarse:** diferencia ≤ 0 o no significativa en REP con ambas definiciones.

K68: excluye — sesiones con empalme fuera de la tabla de IBS
Diagnóstico de mecanismo: no aplica — condicionamiento prespecificado, dos definiciones
Pregunta 1: diferencia de R en REP (TODAS y LARGOS) con BH (q = 0,10) sobre 2.
Pregunta 2: la permutación de la etiqueta entre sesiones es el placebo (mismas operaciones, días al azar).
Frecuencia: unas 14 operaciones por mes en sesiones con IBS bajo (8 estrategias).
