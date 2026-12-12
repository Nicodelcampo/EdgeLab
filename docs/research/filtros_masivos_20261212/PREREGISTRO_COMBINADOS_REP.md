# Réplica en REP de la combinación de filtros en RQ5, ZB-NQ y TT-NQ (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `FILTROS_MASIVOS`, campaña `FILTROS_MASIVOS_COMBINADOS_REP`, 3 pruebas. Etapa EF3 (réplica no mirada,
una lectura; HOLDOUT A5 y TERMINAL no se tocan). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pedido de Nico (2026-12-12): sí a leer REP de las tres pistas de `RESULTADO_COMBINADOS.md`.
Herramienta: `python tools/filtros_combinados_rep.py correr` → `RESULTADO_COMBINADOS_REP.csv`.

Antecedentes: FILTROS_MASIVOS_COMBINADOS (DESC, fuera de muestra por año): RQ5 Sharpe −0,06 → 0,28 (p 0,038), ZB-NQ 0,27 → 0,65
(p 0,044), TT-NQ 0,65 → 1,05 (p 0,046); 0/34 por BH. T-NQ (p 0,012) queda fuera: su REP ya se leyó en esta familia.
REP de RQ5, ZB-NQ y TT-NQ: no leído en FILTROS_MASIVOS. (RQ5 tiene lecturas REP de otras familias, de la estrategia sin estos filtros.)
Selección: las tres se eligieron por su p en DESC; REP es dato no usado para elegirlas, que es lo que corrige esa selección.
Potencia previa (operaciones contadas sin leer R): RQ5 1.892 en 40 meses REP; ZB-NQ 82 en 34; TT-NQ 94 en 40. **ZB-NQ y TT-NQ casi no
tienen potencia**: un nulo ahí no refuta. RQ5 es la única lectura informativa.
Chequeo target-free ya pasado: las condiciones REP de las tres series coinciden exactamente con `FM.condicion_por_operacion`.
Diagnóstico de mecanismo: nulo con las condiciones REP de cada mercado permutadas en bloques de 3 meses, pesos fijos (2.000 réplicas).
Frecuencia: la de cada serie; se informa la fracción tomada.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §4; regla congelada: los pesos se aprenden UNA vez en todo DESC con el mismo
procedimiento (|t| >= 1, >= 30 por lado) y se aplican sin cambios en REP; condiciones REP con historia DESC + REP, nunca HOLDOUT.
Pregunta 1: ¿gana? Sharpe mensual REP de la serie filtrada > 0.
Pregunta 2: ¿de dónde? Diferencia con la madre contra el nulo.

## Regla de decisión (fijada antes de correr)
- **CONFIRMA:** BH q 0,10 sobre las 3, diferencia de Sharpe > 0 y Sharpe filtrado > 0.
- **SIN_POTENCIA:** diferencia > 0 sin pasar BH.
- **REFUTA:** diferencia <= 0.

## Cómo podría refutarse
Diferencia de Sharpe <= 0 en REP: la combinación aprendida en DESC no mejora la estrategia en datos no vistos.

## Justificación económica
La de `PREREGISTRO_COMBINADOS.md`: varias lecturas parciales del régimen juntas identifican los días malos de una estrategia.
