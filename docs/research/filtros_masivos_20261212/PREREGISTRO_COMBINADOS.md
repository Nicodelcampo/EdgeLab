# Filtros combinados: ¿muchos filtros débiles juntos mejoran el Sharpe? (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `FILTROS_MASIVOS`, campaña `FILTROS_MASIVOS_COMBINADOS`, 34 pruebas (una por serie). Etapa EF2 (DESC
nomina; REP sólo con pre-registro propio para los nominados; HOLDOUT A5 y TERMINAL no se tocan).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pedido de Nico (2026-12-12): los filtros se juzgaron uno por uno; varios que no pasan solos podrían sumar y mejorar el Sharpe juntos.
Herramienta: `python tools/filtros_combinados.py correr` → `RESULTADO_COMBINADOS.csv`. Chequeo target-free (`chequeo`) ya pasado:
la búsqueda vectorizada coincide exactamente con `FM.condicion_por_operacion` en las 34 series.

Antecedentes: lotes 1–3 (`RESULTADO_LOTES.md`, `RESULTADO_REP_T_NOCHE.md`): 0 confirmados de 1.804 lados. Distribución de p bajo 0,05:
lote 1 4,5 % (= ruido 4,5 % y filtros falsos 5,0 %: sin señal agregada); lote 2 10,3 %; lote 3 11,7 % (el doble del nulo).
Cambio respecto a falla previa: en vez de aceptar o rechazar cada filtro por su p individual, se prueba la COMBINACIÓN aprendida
fuera de muestra, contra un nulo que repite el aprendizaje completo (no hay selección mirando el resultado).
Potencia previa: sin cálculo cerrado (depende del aprendizaje); el nulo de 500 réplicas da p mínimo 0,002 y BH sobre 34 series exige
p ≈ 0,003 para la primera. Series con pocas operaciones (FRMS 123, IBSD-GC-X90 112) apenas pueden aprender pesos (>= 30 por lado).
Diagnóstico de mecanismo: el nulo permuta las condiciones de cada mercado en bloques de 3 meses DESC con la misma permutación para
todos los filtros (conserva su correlación y persistencia) y rehace el aprendizaje año por año.
Frecuencia: la de cada serie madre; se informa la fracción de operaciones tomada.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§9; §4 tabla completa de las 34 series; K60 sólo DESC; costos ya en el R.
Pregunta 1: ¿gana? Sharpe mensual fuera de muestra de la serie filtrada > 0 y mayor que el de la madre.
Pregunta 2: ¿de dónde? Diferencia de Sharpe contra el nulo que repite el aprendizaje con condiciones permutadas.

## Regla (fijada antes de correr)
- Filtros: todos los MEDIBLES de cada serie en los lotes 1, 2 y 3, salvo los horarios (la hora es un parámetro de la estrategia).
- Validación dejando un año afuera (DESC): en los demás años cada filtro vota con el signo de su t de Welch (con − sin) si |t| >= 1 y
  hay >= 30 operaciones por lado; si no, no vota. En el año afuera la operación se salta si el voto neto (+1 con, −1 sin, 0 sin dato,
  por peso) es negativo.
- Estadístico: Sharpe mensual anualizado de la serie filtrada fuera de muestra − el de la madre, sobre los mismos meses DESC (ceros
  incluidos). p de una cola con 500 réplicas del nulo. BH q 0,10 sobre las 34 series.
- Nominada: BH, diferencia > 0 y Sharpe filtrado > 0. Una nominada va a REP con los pesos congelados (aprendidos en todo DESC).

## Cómo podría refutarse
Ninguna serie pasa BH: los filtros débiles no suman lo suficiente para mejorar el Sharpe fuera de muestra más que el azar.

## Justificación económica
Un régimen de mercado rara vez se describe con una sola variable; varias lecturas parciales (volatilidad, tendencia, calendario,
amplitud) apuntando juntas pueden identificar los días malos de una estrategia mejor que cualquiera sola.
