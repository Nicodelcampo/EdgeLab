# M1 V5: segunda comparación de buscadores · resultado

Estado: CERRADO (2026-12-18). Plan previo: [M1_V5_DETECTORES2_PLAN.md](M1_V5_DETECTORES2_PLAN.md), commit 35d56f756. Sólo mundos sintéticos; sin REP, HOLDOUT ni resultados reales.
Frecuencia: diaria (958 sesiones por mundo, ES y NQ; 900 mundos).
Lectura en dos preguntas: Pregunta 1 (¿juntar ES y NQ recupera más?): sí; `agrupado` recupera 119 de 600 contra 95 de `completo_es` (gana 39, pierde 15, p = 0,0007), y `completo_ambos` recupera 115 (gana 35, pierde 15, p = 0,003). Pregunta 2 (¿suben los falsos?): en los 300 nulos, `agrupado` confirma 2 (0,7 %), igual que `completo_es`; `completo_ambos` confirma 7 (2,3 %). Todos quedan bajo el tope de 15.

## Recuperación por escenario (100 mundos cada uno; en el nulo se cuentan las confirmaciones falsas sobre 300)

| Escenario | base_es | completo_es | completo_ambos | agrupado |
|---|---|---|---|---|
| nulo (300) | 0 | 2 | 7 | 2 |
| inventario medio | 1 | 12 | 12 | 13 |
| inventario fuerte | 9 | 39 | 41 | 39 |
| asia medio | 3 | 6 | 12 | 13 |
| asia fuerte | 4 | 26 | 36 | 40 |
| londres medio | 0 | 0 | 3 | 0 |
| londres fuerte | 4 | 12 | 11 | 14 |
| **Total plantados (600)** | **21** | **95** | **115** | **119** |

- `completo_es` contra `base_es`: gana 74 y pierde 0. Lo de la primera comparación se sostiene con tres mecanismos.
- Confirmaciones de un mecanismo equivocado en mundos plantados: 0 / 7 / 5 / 8.
- Por tipo de mundo, con `agrupado`: calmos 48/204 y amplios 71/396.

Fuente: `runs/kreg4local/recuperacion_dr2.json` y `.log`, ignorados por git; regenerar con `python -m edgelab.discovery.recuperacion_dr2 <datos> <salida> 300 100 20261219`.

## Decisión según el plan

`agrupado` y `completo_ambos` mejoran a `completo_es`. Se elige `agrupado`: recupera lo mismo o más y deja la mitad de los falsos en el nulo que `completo_ambos`.

Buscador recomendado:
1. Para cada plantilla, sumar por sesión el resultado en R de ES y NQ.
2. Tomar el máximo z con nulo familiar de signos (p ≤ 0,05) sobre todo DESC.
3. Exigir suma positiva en cada mitad.
4. Dejar la réplica de verdad en REP.

Contra el buscador actual: 119 contra 21 recuperaciones (5,7 veces más) en 600 mundos, con falsos del 0,7 %.

## Límites

- Las ventajas se plantaron en ES y NQ a la vez. Si una ventaja existe en un solo instrumento, agrupar puede diluirla, y eso no se midió.
- Londres a intensidad media casi no se recupera con ningún buscador (unas 90 operaciones y poca fuerza).
- Son mundos sintéticos: las tasas no se trasladan al mercado real.

## Siguiente paso

Antes de llevar `agrupado` al embudo real:
1. medir el caso de ventaja en un solo instrumento;
2. comprobar con controles positivos reales en DESC (deriva nocturna condicionada de ES) que el cambio no rompe lo que hoy funciona.

Llevarlo al embudo cambia cómo se nominan los candidatos: es decisión de Nico.
