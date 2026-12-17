# Triage de ideas antes de probarlas — resultado (2026-12-12)

Estado: PROVISIONAL — calibración del proceso, 2 pruebas contadas (`TRIAGE_IDEAS_20261212`, familia `TRIAGE_IDEAS`). No evalúa
estrategias. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO.md` (commit 10ab9f95, contado en 5d1e93ee antes de medir); prueba 1 `tools/triage_ideas.py medir`
→ `resultado_factores.json`; prueba 2 `tools/triage_banco.py medir` → `banco/` (réplicas y `evaluacion.json`), con
`edgelab/discovery/banco_plantado.py` del PR 210 (commit 8a198622) sin modificar. Corrido en un contenedor de Claude Duet (como el banco
del PR 210): sólo metadatos de FACTORES y tablas de eventos DESC del repo; nada en la PC de Nico, nada sellado.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41, K51.
Lectura en dos preguntas: no aplica — es una calibración del proceso de triage y no evalúa ninguna estrategia, así que no hay
Pregunta 1 ni Pregunta 2 que leer; sus dos veredictos de proceso son NO_PREDICE (puntaje textual) y VINCULANTE (potencia con lápiz).
Frecuencia: no aplica — no hay operaciones propias que comparar por mes: la prueba 1 rotula ideas de FACTORES y la prueba 2 mide
detección en réplicas del banco plantado.

Lectura en dos preguntas: no hay regla de trading que leer (esto calibra un filtro sobre ideas, no opera), así que las dos preguntas se
aplican al filtro tal como las fijó el pre-registro. Pregunta 1 (¿predice?): las señales de texto `NO_PREDICE` (AUC 0,636 en FACTORES, igual
que el tipo de fuente solo, Δ con IC que cruza 0; fuera de tiempo 0,542); la potencia previa `VINCULANTE` en el banco (AUC dentro 0,943,
pendiente 0,98). Pregunta 2 (¿de dónde?): lo que predice en FACTORES es el tipo de fuente, que el asignador ya usa como prior; la potencia
previa predice porque replica las dos etapas de la cadena (selección en DESC y confirmación). Decisión: integrar sólo la potencia previa.

Frecuencia: no aplica — no es una estrategia; no opera. Mide un filtro sobre ideas.

## Resumen
1. **El puntaje de señales textuales NO PREDICE mejor que lo que ya usa el asignador.** AUC 0,636 (IC 90 % 0,564–0,702) contra
   EN_SEGUIMIENTO vs NO_REPETIR, pero el tipo solo (económico / regla) da 0,638, y fuera de tiempo el puntaje cae a 0,54 mientras el tipo
   se sostiene en 0,64. Regla pre-registrada: (a) sí, (b) no, (c) no → **NO_PREDICE**. No se integra como prior; el asignador sigue con
   TASA_TIPO.
2. **La potencia previa calculada con lápiz SÍ predice si la cadena detecta una señal.** Dentro de cada (familia, efecto), AUC 0,94 y
   pendiente de calibración 0,98 en la cadena vigente (Brier 0,04 contra 0,12 de usar la tasa de la familia); 0,85 y 0,94 sin la puerta
   MDE. Regla: AUC ≥ 0,60 y pendiente 0,5–1,5 → **VINCULANTE**. Se integra: `presupuesto.potencia_lapiz` da β por candidata.

## Prueba 1 — FACTORES (185 ideas rotuladas: 70 EN_SEGUIMIENTO, 115 NO_REPETIR)
| | AUC | detalle |
|---|---|---|
| puntaje pre-declarado | 0,636 | IC 90 % 0,564–0,702 |
| tipo solo (prior actual) | 0,638 | Δ puntaje − tipo: IC 90 % −0,056 a +0,052, P(Δ > 0) 0,49 |
| puntaje, 40 % más nuevo (74 ideas) | 0,542 | tipo solo en el mismo tramo: 0,640 |
| sin las 21 filas con texto contaminado | 0,622 | sensibilidad |
| PISTA_VIVA como 0 / PISTA+SEGUIMIENTO vs NO_REPETIR | 0,597 / 0,611 | sensibilidad |
| logística L2 en el 60 % viejo (exploratorio) | 0,483 fuera de tiempo | ajustar pesos empeora: sobreajusta |

Bandas: alta 20 de 30 siguen vivas (0,67), media 33 de 98 (0,34), baja 17 de 57 (0,30). Filtrar la banda baja habría evitado 40 de 115
NO_REPETIR pero perdido 17 de 70 EN_SEGUIMIENTO (lista en `resultado_factores.json`, entre ellas F-FLUJOS-MACRO-C1, las dos de cripto
tendencia descorrelacionada y F-U1-CRUZADO-TRASLADO-20261208): un filtro que tira una de cada cuatro ideas que siguieron no sirve.

Señal por señal (descriptivo, no son pruebas; tasa de seguir viva con la señal / sin ella):
| señal | n | con | sin | ¿signo declarado? |
|---|---|---|---|---|
| mecanismo | 30 | 0,67 | 0,32 | sí — la más fuerte, y ya está en el tipo |
| antecedente_pos | 11 | 0,91 | 0,35 | sí — muy fuerte pero rara (11 ideas) |
| regla | 72 | 0,28 | 0,44 | sí — ya está en el tipo |
| intradia | 61 | 0,28 | 0,43 | sí |
| busqueda | 43 | 0,26 | 0,42 | sí |
| condicional | 20 | 0,25 | 0,39 | sí |
| literatura | 13 | 0,54 | 0,37 | sí |
| prima | 14 | 0,36 | 0,38 | no (plano) |
| amplitud | 43 | 0,28 | 0,41 | **no: contrario** |
| complejo | 71 | 0,38 | 0,38 | no (plano) |
| antecedente_neg | 12 | 0,50 | 0,37 | **no: contrario** |
Ocho de once señales tienen el signo de la literatura, pero casi todas están correlacionadas con el tipo: sumar más señales no agrega
información nueva y las que no la tienen (amplitud, complejidad, antecedente negativo) restan. Por qué cae fuera de tiempo no
lo investigué: hacerlo con estos mismos rótulos sería elegir señales mirando desenlaces.

## Prueba 2 — banco plantado (4 familias × 5 efectos × 100 réplicas, mundo realista, semilla 20261212)
| protocolo | potencia media | predicha media | AUC dentro de (familia, efecto) | pendiente | Brier lápiz / tasa de la celda |
|---|---|---|---|---|---|
| cadena_tablas (vigente) | 0,155 | 0,129 | **0,943** (20 celdas) | 0,98 | 0,041 / 0,122 |
| cadena_tablas_sin_mde | 0,439 | 0,340 | **0,854** (20 celdas) | 0,94 | 0,137 / 0,193 |
Calibración por tramos (cadena vigente): predicha 0 → 2,6 % detecta (1.645 réplicas); 0,1–0,3 → 15 %; 0,3–0,5 → 60 %; 0,5–0,7 → 68 %;
> 0,7 → 94 % (215). Sin la puerta MDE la fórmula es conservadora en el medio (predice 0,39, se detecta 0,64): sirve para ordenar y como piso.
De dónde sale (Pregunta 2, descriptivo): en la cadena vigente casi todo lo explica la puerta MDE y el tamaño en REP (n_rep solo da AUC
0,96); sin la puerta, el producto de las dos etapas (0,85) le gana a cada etapa sola (≈ 0,85) apenas. Es decir: **lo que decide si una
idea puede confirmarse es cuántas operaciones va a tener en REP, y eso se sabe antes de probar.**

## Qué cambia en el generador
- `edgelab/generador_prior/triage.py`: señales, puntaje y bandas (sólo diagnóstico, no vinculante), `efecto_esperado` (achique por
  publicación, declarado), `potencia_previa` (vinculante).
- `edgelab/generador_prior/presupuesto.py`: `potencia_lapiz(n_desc, n_rep, efecto_fuente, sd, competidoras, publicado)` da el β de cada
  candidata con lo que declara; `bruto_esperado(bruto, publicado)` achica el bruto antes de la puerta COSTO_ALTO.
- `config/generador_prior/triage_calibracion.json`: la lectura de las dos pruebas (puntaje NO_PREDICE; potencia previa VINCULANTE).
- Aviso para la ronda 2 en el PR 211: usar `potencia_lapiz` en vez de la potencia promedio de la familia, y `bruto_esperado` con el
  efecto publicado. No se elige ni se corre ningún lote acá.

Aporte al referente: el generador ya no gasta una prueba en una idea que no puede confirmarse; la potencia de CADA idea se calcula antes
de probar con su n en REP y su desvío, y quedó medida contra señales conocidas (AUC 0,94, calibrada). Lo que no sirvió también quedó
medido: las señales textuales no le agregan nada al «¿quién paga?» que ya usa el prior.
