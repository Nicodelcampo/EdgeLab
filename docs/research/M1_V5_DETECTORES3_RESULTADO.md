# M1 V5: tercera comparación (ventaja en uno o en los dos índices) · resultado

Estado: CERRADO (2026-12-18). Plan previo: [M1_V5_DETECTORES3_PLAN.md](M1_V5_DETECTORES3_PLAN.md), commit f10bc29fd. Sólo mundos sintéticos; sin REP, HOLDOUT ni resultados reales.
Frecuencia: diaria (958 sesiones por mundo, ES y NQ; 1.200 mundos).
Lectura en dos preguntas: Pregunta 1 (¿sumar ES y NQ diluye una ventaja de un solo índice?): sí, mucho; `agrupado` recupera 19 de 300 con ventaja sólo en ES y 17 de 300 sólo en NQ, contra 68 y 69 de `completo_ambos`. Pregunta 2 (¿suben los falsos?): todos quedan bajo el tope (máximo 7 de 300).

| Plantado (300 mundos cada uno) | base_es | completo_es | completo_ambos | agrupado | mixto |
|---|---|---|---|---|---|
| en ambos índices | 16 | 88 | 85 | **99** | 90 |
| sólo en ES | 14 | **101** | 68 | 19 | 63 |
| sólo en NQ | 1 | 2 | **69** | 17 | 67 |
| **Total (900)** | 31 | 191 | **222** | 135 | 220 |
| nulo: confirmaciones falsas (300) | 0 | 2 | 6 | 4 | 7 |

- Emparejados en los 900 plantados: `completo_ambos` contra `agrupado`, gana 105 y pierde 18 (p ≈ 2e-16); `completo_ambos` contra `mixto`, gana 8 y pierde 6 (no significativo); `mixto` contra `agrupado`, gana 97 y pierde 12.
- Confirmaciones de un mecanismo equivocado en plantados: 1 / 7 / 9 / 9 / 8.

Fuente: `runs/kreg4local/recuperacion_dr3.json` y `.log`, ignorados por git; regenerar con `python -m edgelab.discovery.recuperacion_dr2 <datos> <salida> 300 100 20261220 un_indice`.

## Decisión según el plan

El mayor total es el de `completo_ambos` (222). Le gana a `agrupado`, pero no a `mixto` (220): quedan empatados. El desempate es por menos falsos en el nulo: 6 contra 7. **Se elige `completo_ambos`: cada regla en cada índice como una columna de la familia, todo DESC para nominar y consistencia de signo entre mitades.**

Esto corrige la recomendación de la segunda comparación. `agrupado` ganaba sólo porque allí todas las ventajas se habían plantado en los dos índices a la vez, y esconde las de un solo índice.

## Lectura

- Agrupar suma potencia sólo si la ventaja es común. Como no sabemos de antemano si lo es, conviene dejar cada índice por separado.
- Buscar en más índices tiene un costo: con ventaja sólo en ES, `completo_es` (familia de 10) recupera 101 contra 68 de `completo_ambos` (familia de 20). Ampliar la familia cobra potencia.
- Contra el buscador actual: 222 contra 31 ventajas recuperadas (7 veces más), con 2 % de falsos en el nulo.

## Control con datos reales

No se corrió. Las 10 reglas del banco son las de `gen_indices1`, una campaña descartada sin leer (ver `docs/research/gen_indices1/DESCARTADA.md`); no hay ninguna ventaja real confirmada entre ellas que sirva de control positivo. Leerlas en DESC sería una prueba nueva, no un control. Elegir el control real queda para Nico.
