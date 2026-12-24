# Inventario de aperturas y rol a futuro del banco sintético y del motor

Estado: RESULTADO (diagnóstico del repo, sin datos de mercado nuevos; no gasta pruebas)
Fecha: 2026-12-19
Herramienta: `python tools/inventario_aperturas.py` (escribe `docs/research/INVENTARIO_APERTURAS.json`).

Frecuencia: no aplica (inventario de 335 campañas, no una estrategia).

Lectura en dos preguntas:
- Pregunta 1 (¿dónde quedan lecturas limpias?): en casi todas partes, porque la lectura limpia es por familia. Solo 21 de 335 campañas abrieron HOLDOUT y 88 leyeron REP. Lo escaso no son las aperturas sino las hipótesis que valga la pena llevar a ellas.
- Pregunta 2 (¿dónde rinde buscar?): la tasa de confirmación por campaña es ≈ 10 % en total, 7,6 % en intradía y 6 % en índices de EE. UU. (la zona más explorada). Sube a 23 % en ETFs y 30 % en cripto, donde los mecanismos son compartidos entre muchos activos.

## Cómo se arma

Se clasifica cada carpeta de `docs/research` por clase de activo y mecanismo, con patrones sobre el título, la regla y la justificación del pre-registro. Se excluyen los antecedentes, que nombran otras familias, y los tickers son sensibles a mayúsculas.
- **«Leyó REP»:** el resultado reporta números de REP y no dice que no se abrió.
- **«HOLDOUT abierto»:** la familia figura en `HOLDOUT_VENTANAS.jsonl` (apertura o consumida) o el resultado dice que leyó HOLDOUT A5.
- **NO_REPETIR:** factores en `FACTORES.jsonl` que citan esa carpeta.
- **«Confirma»:** el resultado contiene CONFIRMA, REPLICA o equivalentes. Es una cota alta: incluye confirmaciones parciales.

Una campaña multi-activo cuenta en varias celdas. Es un mapa para orientar, no un veredicto: cada celda se verifica con `python -m edgelab buscar` antes de pre-registrar.

## Mapa

Celda: campañas · leyeron REP · HOLDOUT abierto · factores NO_REPETIR · confirmaron

| Activo \ mecanismo | reversion | tendencia_momentum | ruptura_apertura | calendario_flujos | microestructura | volatilidad | carry_primas | eventos_macro | sin_clase |
|---|---|---|---|---|---|---|---|---|---|
| indices_EEUU | 87 · 27 · 2 · 92 · 11 | 106 · 24 · 2 · 137 · 5 | 109 · 28 · 3 · 123 · 7 | 76 · 25 · 2 · 71 · 8 | 76 · 9 · 2 · 82 · 2 | 88 · 25 · 1 · 111 · 5 | 46 · 13 · 1 · 58 · 6 | 11 · 3 · 0 · 18 · 1 | 19 · 2 · 1 · 7 · 0 |
| indices_intl | 16 · 5 · 4 · 26 · 3 | 9 · 1 · 0 · 32 · 1 | 10 · 2 · 0 · 31 · 3 | 13 · 5 · 4 · 20 · 3 | 4 · 2 · 1 · 13 · 0 | 11 · 4 · 2 · 24 · 2 | 11 · 5 · 2 · 18 · 3 | 4 · 1 · 0 · 12 · 1 | 1 · 0 · 0 · 1 · 0 |
| fx | 37 · 13 · 0 · 38 · 7 | 49 · 17 · 0 · 60 · 5 | 43 · 17 · 0 · 60 · 4 | 43 · 18 · 2 · 45 · 7 | 26 · 5 · 0 · 35 · 0 | 42 · 13 · 1 · 61 · 3 | 28 · 9 · 0 · 34 · 5 | 6 · 3 · 0 · 16 · 2 | 2 · 0 · 0 · 1 · 0 |
| metales | 54 · 20 · 4 · 51 · 9 | 64 · 19 · 1 · 77 · 7 | 58 · 15 · 2 · 74 · 4 | 51 · 23 · 5 · 48 · 10 | 43 · 8 · 1 · 46 · 2 | 66 · 23 · 5 · 73 · 7 | 37 · 16 · 2 · 41 · 8 | 9 · 5 · 0 · 14 · 2 | 5 · 0 · 0 · 1 · 0 |
| energia | 27 · 12 · 0 · 34 · 5 | 28 · 11 · 0 · 54 · 4 | 24 · 11 · 0 · 47 · 3 | 28 · 11 · 2 · 37 · 5 | 9 · 4 · 0 · 24 · 0 | 25 · 11 · 1 · 53 · 2 | 23 · 8 · 0 · 34 · 4 | 6 · 2 · 0 · 15 · 2 | — |
| tasas | 30 · 14 · 1 · 39 · 5 | 40 · 14 · 0 · 56 · 6 | 21 · 8 · 0 · 46 · 2 | 43 · 15 · 2 · 50 · 6 | 12 · 4 · 1 · 26 · 1 | 31 · 13 · 2 · 57 · 4 | 38 · 12 · 1 · 52 · 3 | 9 · 3 · 0 · 22 · 2 | 1 · 0 · 0 · 0 · 0 |
| etf_sectores | 19 · 9 · 3 · 13 · 7 | 21 · 11 · 0 · 11 · 4 | 8 · 5 · 0 · 5 · 2 | 24 · 15 · 2 · 14 · 4 | 6 · 3 · 0 · 2 · 2 | 17 · 9 · 1 · 17 · 2 | 22 · 9 · 0 · 13 · 5 | 2 · 2 · 0 · 0 · 1 | 1 · 0 · 0 · 0 · 0 |
| cripto | 12 · 5 · 1 · 14 · 3 | 39 · 24 · 3 · 32 · 13 | 9 · 5 · 0 · 11 · 1 | 19 · 10 · 3 · 16 · 5 | 29 · 16 · 5 · 18 · 11 | 19 · 12 · 2 · 20 · 5 | 28 · 17 · 1 · 16 · 7 | 1 · 0 · 0 · 3 · 0 | — |
| sin_clase | 7 · 2 · 1 · 5 · 2 | 4 · 2 · 1 · 1 · 1 | 4 · 2 · 0 · 2 · 1 | 3 · 3 · 1 · 3 · 2 | 4 · 1 · 0 · 4 · 0 | 5 · 1 · 0 · 1 · 0 | 2 · 1 · 1 · 2 · 1 | — | 11 · 1 · 0 · 1 · 0 |

## Tasa de confirmación

| Mecanismo | Campañas | Confirman | Tasa |
|---|---|---|---|
| Reversión (IBS, Double 7, RSI) | 118 | 19 | 0,16 |
| Carry y primas | 89 | 14 | 0,16 |
| Calendario y flujos | 118 | 18 | 0,15 |
| Tendencia y momentum | 160 | 21 | 0,13 |
| Eventos macro | 17 | 2 | 0,12 |
| Microestructura | 112 | 13 | 0,12 |
| Volatilidad | 124 | 12 | 0,10 |
| Ruptura y apertura | 131 | 11 | 0,08 |

| Clase de activo | Campañas | Leyeron REP | HOLDOUT abierto | Confirman | Tasa |
|---|---|---|---|---|---|
| Cripto | 50 | 28 | 7 | 15 | 0,30 |
| ETFs y sectores | 39 | 18 | 4 | 9 | 0,23 |
| Índices internacionales | 24 | 7 | 4 | 3 | 0,12 |
| Energía | 48 | 18 | 2 | 5 | 0,10 |
| FX | 88 | 25 | 2 | 8 | 0,09 |
| Tasas | 67 | 22 | 2 | 6 | 0,09 |
| Metales | 126 | 34 | 8 | 11 | 0,09 |
| Índices de EE. UU. | 223 | 47 | 6 | 13 | 0,06 |

## Lectura

1. **El cuello no es de datos sino de rendimiento por campaña.** El HOLDOUT está casi intacto (21 aperturas en 335 campañas), y REP se leyó en un cuarto. Pero la zona más trabajada, índices de EE. UU. con 223 campañas, es la que menos confirma (6 %). Ruptura y apertura, el mecanismo más probado para props intradía, rinde 8 %.
2. **Lo que confirma es amplio y lento:** reversión, carry, calendario y momentum en canastas de muchos activos (ETFs, cripto). Es lo que predice el banco: la ventaja compartida es la única que llega a Sharpe ≥ 1 y se deja confirmar.
3. **Zonas poco exploradas:** eventos macro (17 campañas en total) y los índices internacionales fuera de la reversión (tendencia 9 campañas, ruptura 10, microestructura 4). Las pocas que hubo fallaron mayormente en DESC (muchos NO_REPETIR por campaña): poco explorado no quiere decir prometedor.
4. **Tasa base para el banco:** ≈ 10 % de confirmación es una cota alta de la tasa de ventajas verdaderas entre lo que se prueba. En intradía de índices, ≤ 6 %. Esto cierra la discrepancia con `F-CONTRACCION-EMPIRICA-EMBUDO`: con una tasa base así, lo nominado sin una segunda etapa es mayormente ruido, y el banco lo reproduce.

## Rol a futuro del banco sintético y del motor (estructura espiral)

El banco y el motor dejan de ser el objeto de trabajo y pasan a ser instrumentos que se aplican, hacia adelante y hacia atrás, a lo que ya existe.

**Hacia adelante, como puerta de cada familia nueva:**
1. **Antes de pre-registrar:** `python -m edgelab potencia` con el t esperado más el tamaño del menú. El banco da el corte y la retención para ese tamaño (`politica_motor.calibrar` con placebos del menú real). Si la probabilidad de nominar y confirmar con Sharpe 1,0 queda por debajo de 0,5, se achica el menú o se suma amplitud antes de correr.
2. **Para elegir entre celdas:** la política doble con vigencia (`edgelab/discovery/politica_motor.py`). Ya se usó una vez (`ibs_rth_intl_motor_20261219`).
3. **Antes de abrir REP+HOLDOUT:** la potencia con el t de la elegida descontado por la retención del banco (0,85 con menú chico, 0,75 con 128 celdas).

**Hacia atrás, sobre lo viejo (la espiral):**
4. **Re-leer las pistas SIN_POTENCIA y NO_CONCLUYENTE agrupadas por mecanismo compartido.** Varias familias con el mismo mecanismo y REP débil por separado pueden juntas superar el corte calibrado. Ejemplo: IBS en la sesión siguiente, el IBS de ATH en NQ y el retroceso de la lente IBS. La combinación es una familia nueva y solo puede usar lecturas que ninguna de sus partes gastó; si no quedan, la confirmación es forward.
5. **Contraer el libro de evidencia con la tasa base medida.** `EDGES_PROBABLES` usa medias contraídas. El banco puede dar la contracción correcta para cada forma de selección (una celda, canasta, menú de N) mezclando ventajas y nulos con la tasa base del inventario (≈ 6–10 %), en vez de un factor fijo. Es la «media de partida» que pide `F-CONTRACCION-EMPIRICA-EMBUDO`.
6. **Auditar campañas viejas que eligieron entre muchas variantes sin corte calibrado:** recalcular su corte con placebos del mismo menú. Lo que no lo supere baja de PISTA_VIVA a NO_CONCLUYENTE.

**Mantenimiento del banco (solo con disparador):**
7. Recalibrar ρ, colas y tamaño de menú solo cuando entra una fuente o clase de activo nueva (ticks, opciones, otro mercado), midiendo primero sus propiedades reales, como se hizo con la autocorrelación mensual de IBS.
8. Astra audita `politica_motor.py` y la política recomendada. Es la única tarea pendiente sobre el motor en sí.

## Próximo paso propuesto

1. Hacer el punto 4 de la espiral (re-lectura combinada de pistas débiles por mecanismo): es lo más barato, solo usa DESC y REP ya leídos para elegir, y puede dar candidatas con amplitud sin hipótesis nuevas.
2. En paralelo, el punto 5 (contracción del libro con la tasa base), porque cambia cuánto pesa cada pata de la cartera vigente.
