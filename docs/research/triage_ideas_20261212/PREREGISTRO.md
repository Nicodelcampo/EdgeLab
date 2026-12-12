# Triage de ideas antes de probarlas — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 2 pruebas. Familia nueva `TRIAGE_IDEAS` (calibración del proceso: no evalúa estrategias). Etapa EF2: primera
medición de señales baratas de triage. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5: la prueba 1 usa sólo el libro FACTORES (metadatos
de ideas ya decididas) y la prueba 2 sólo las tablas de eventos DESC del banco plantado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/triage-ideas-20261212`, apilada sobre `claude/generador-ronda2-20261211` (PR 211).
Pedido: Nico, 2026-12-12 — «Seguí iterando y cruzando lo que valga la pena. Profundizá en las técnicas que te permiten reconocer fácil
que vale la pena». Las decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11); el razonamiento va acá y en el PR.
Por qué se cuenta: el coordinador pidió contarlas en el registro global; el PR 210 y el 211 no contaron calibraciones del proceso. Acá
se cuentan igual (2 pruebas): lo más estricto, y el costo es nulo porque no compiten con ninguna estrategia por el BH de una familia.

## Justificación económica
El cuello de botella de EdgeLab no es probar, es elegir qué probar: 115 de 286 ideas rotuladas terminaron NO_REPETIR y el asignador de
la ronda 2 reparte el presupuesto de pruebas con un prior que sólo distingue «mecanismo económico» de «regla». La literatura de
replicación dice que hay rasgos observables ANTES de probar que anticipan qué sobrevive: mecanismo con alguien del otro lado que cobra
una prima (Hsu-Kalesnik-Viswanathan 2015; Harvey-Liu-Zhu 2016), resultado publicado que decae (McLean-Pontiff 2016: −26 % fuera de
muestra, −58 % tras publicar; Falck-Rej-Thesmar 2021: el año de publicación explica 30 % de la caída del Sharpe y la complejidad
—operaciones, sensibilidad a extremos— otro 15 %), especificación condicional o buscada en grilla que replica menos (Novy-Marx-Velikov
2016 por costos; Jacquier et al. 2025, muchas señales débiles), y en replicación de experimentos un modelo con tamaño muestral, tamaño
del efecto y «interacción vs efecto principal» predice con AUC 0,77 (Altmejd et al. 2019). Si una señal barata separa bien, el
generador gasta menos pruebas en ideas que casi seguro mueren; si no separa, lo sabemos y no la usamos.

## Señales (fijadas en `edgelab/generador_prior/triage.py`, committeado con este pre-registro)
Se calculan SÓLO del texto `factor` de la idea (lo que declara antes de probar); `efecto`, `donde` y `evidencia` llevan resultados y no
se leen. Cada señal es 0/1; el puntaje es la suma con pesos unitarios y el signo declarado (Dawes 1979: pesos unitarios no se
sobreajustan con n chico).
| señal | signo | qué detecta | fuente |
|---|---|---|---|
| mecanismo | +1 | justificación económica (regex ECO de `tools/tasa_base_v2.py`) | HKV 2015, Harvey et al. 2016 |
| prima | +1 | alguien cobra por cargar un riesgo (carry, seguro, liquidez, roll, cobertura) | Arnott-Harvey-Markowitz 2019 |
| literatura | +1 | la idea cita un resultado publicado | McLean-Pontiff 2016 (existe, aunque achicado) |
| amplitud | +1 | canasta / multiclase / ≥ 3 instrumentos | Jensen-Kelly-Pedersen 2023 (replica más lo amplio) |
| antecedente_pos | +1 | se parece (Jaccard ≥ 0,25, `autopilot.contexto.novedad`) a una idea ANTERIOR que siguió EN_SEGUIMIENTO | tasa base de la familia |
| regla | −1 | regla técnica sin mecanismo (regex REG) | tasa_base_v2 |
| condicional | −1 | filtro / régimen / «sólo cuando» | Altmejd 2019 (interacción < efecto principal) |
| busqueda | −1 | grilla, barrido, variantes, «la mejor celda» | Harvey-Liu-Zhu 2016, Bailey-López de Prado 2014 |
| intradia | −1 | M1–M15, ORB, minutos | Novy-Marx-Velikov 2016 (costos) |
| complejo | −1 | ≥ 6 números y conectores condicionales en el texto | Falck et al. 2021 (complejidad) |
| antecedente_neg | −1 | se parece a una idea ANTERIOR NO_REPETIR | memoria activa |
Bandas: puntaje ≤ −2 «bajo», −1 a 0 «medio», ≥ 1 «alto». Filtro propuesto: no gastar pruebas en la banda baja salvo que el pre-registro
de la idea diga qué cambia (como ya pide la memoria activa).
Cobertura construida SIN mirar desenlaces (`python tools/triage_ideas.py cobertura`): 286 ideas; banda baja 83, media 158, alta 45.

## Prueba 1 — FACTORES (`tools/triage_ideas.py medir`)
Rótulo: EN_SEGUIMIENTO = 1, NO_REPETIR = 0 (70 y 115 filas). El antecedente usa sólo filas ANTERIORES en el orden del libro (es de sólo
agregar), sin la propia id ni la que reemplaza. Métrica: AUC (Mann-Whitney) del puntaje. Comparador: el prior actual del asignador,
ordinal por tipo (económico +1, regla −1, mixto/otro 0).
Regla de decisión (todas pre-declaradas):
(a) límite inferior del IC 90 % bootstrap (2.000 remuestreos, semilla 20261212) del AUC > 0,55;
(b) AUC fuera de tiempo (el 40 % más nuevo del libro) > 0,55;
(c) AUC del puntaje − AUC del tipo ≥ 0,03 con P(Δ > 0) ≥ 0,80 en el bootstrap pareado.
(a)+(b)+(c) → VINCULANTE: el asignador usa la tasa medida por banda como prior. (a)+(b) sin (c) → DIAGNÓSTICO (columna informativa).
Si falla (a) o (b) → NO_PREDICE: no se integra como prior.
Sensibilidad (no decide): sin las 21 filas con texto contaminado por resultados; PISTA_VIVA como 0; PISTA_VIVA+EN_SEGUIMIENTO vs NO_REPETIR.
Descriptivo (no son pruebas): tasa por señal y si el signo observado coincide con el declarado; logística L2 ajustada en el 60 % viejo.
Se reporta qué filtra la banda baja: NO_REPETIR evitadas y la LISTA de EN_SEGUIMIENTO que se habrían perdido.

## Prueba 2 — banco plantado (`tools/triage_banco.py medir`)
Pregunta: ¿la potencia previa con lápiz (n de la celda en pseudo-DESC y pseudo-REP, desvío histórico de su R, celdas que compiten,
puertas de la cadena) predice si la cadena detecta la señal plantada? Si sí, el asignador puede usar la potencia de CADA idea en vez de
la potencia promedio de su familia. Banco del PR 210 (`edgelab/discovery/banco_plantado.py`, commit 8a198622), mundo realista, 4
familias (reversion_extremos_mc, orb_v2_multiclase, externas_estructurales_a5, orb_v3_mecanica), efectos 0,05/0,07/0,10/0,15/0,25 R,
100 réplicas por efecto y familia, semilla nueva 20261212, protocolos cadena_tablas (vigente) y cadena_tablas_sin_mde.
Fórmula (`potencia_previa_celda`): p_sel = Φ(ef·√n_desc/sd − z_{1−K/M}); p_conf = Φ(ef·√n_rep/sd − z_{1−q/K}); puertas: ≥ 30 sesiones
en pseudo-REP y MDE80 = 2,49·sd/√n_rep ≤ 0,1 R en la cadena vigente; predicción = p_sel·p_conf·puertas.
Métrica: AUC de la predicción contra «detectó» DENTRO de cada (familia, efecto), promedio ponderado; pendiente MCO de detectó sobre la
predicción; Brier contra la tasa constante de la celda (familia, efecto).
Regla: VINCULANTE para un protocolo si AUC dentro ≥ 0,60 y pendiente entre 0,5 y 1,5. Decide la cadena vigente; sin_mde se reporta.

## Cómo podría refutarse
Prueba 1: AUC del puntaje ≤ 0,55 o que no le gane al tipo solo → las señales baratas no agregan nada a lo que ya usa el asignador.
Prueba 2: AUC dentro < 0,60 (la fórmula no ordena qué celdas se detectan) o pendiente fuera de 0,5–1,5 (ordena pero miente en nivel).
Si el signo observado de una señal es el contrario al declarado, se anota y no se da vuelta en esta prueba (sería mirar desenlaces).

Antecedentes: `python tools/antecedentes.py "triage puntaje de ideas antes de probar prior tasa base"` → NO_REPETIR: ninguno; familias
parecidas sólo por palabras (PRERANGE_BASE_*); código propio. `"potencia analitica banco plantado calibracion"` → NO_REPETIR por
palabras sueltas (F-TR-NO-TRANSFIERE-EUROPA, F-ATRAS-M1-V2V4-REFUTADA, F-GEX-DIA-TENDENCIA), no relacionados con triage. Reutilizo
`tools/tasa_base_v2.py` (ECO, REG, tipo), `edgelab.autopilot.contexto.novedad` y el banco del PR 210 tal cual.
Potencia previa: prueba 1 con 70 vs 115 rótulos → error estándar del AUC ≈ 0,04 (Hanley-McNeil); el IC 90 % mide ±0,07, así que (a)
exige un AUC observado ≳ 0,62. Fuera de tiempo hay ≈ 74 rótulos (±0,11): (b) es exigente a propósito. Prueba 2: 100 réplicas por
(familia, efecto), con potencias medias 0,05–0,77 (PR 210); hay unas 12–16 celdas con las dos clases, cada AUC con ±0,08 y el promedio
con ≈ ±0,03.
Cambio respecto a falla previa: no es una estrategia ni repite ninguna; las colisiones de memoria activa (F-ATRAS-M1-V2V4-REFUTADA,
F-GEX-DIA-TENDENCIA, F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES, F-PICOS-DEFENDIDOS-ES-REFUTADA, F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO)
son por palabras («grilla», «filtro», «M1») que acá describen las señales; esas filas NO_REPETIR son RÓTULOS de la prueba 1, no se reabren.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC en el banco), K41 (tablas no vigentes sólo como ruido), K51 (contar
antes de correr), unidades en R neto. FACTORES es metadato, no mercado.
Diagnóstico de mecanismo: no aplica — no hay grilla; las señales, signos, umbrales y bandas se fijan acá y en el código committeado.
Frecuencia: no aplica — no es una estrategia; no opera. Mide un filtro sobre ideas.
K68: excluye — no lee M1 de NT8; la prueba 2 usa las tablas de eventos ya construidas del banco del PR 210.
Pregunta 1: ¿predice? AUC del puntaje en FACTORES con la regla (a)(b)(c) de arriba; prueba 2 con AUC dentro ≥ 0,60 y pendiente 0,5–1,5.
No hay serie neta: es una calibración del proceso, familia de BH propia (TRIAGE_IDEAS, 2 pruebas).
Pregunta 2: ¿de dónde? (no mata) qué señales cargan el AUC (tasa por señal, signo observado vs declarado) y en el banco qué parte
explica cada etapa (p_sel, p_conf, puertas).

## Qué NO se mide acá (queda como NO MEDIDO en TRIAGE.md)
El decaimiento por año de publicación y el haircut de Sharpe por multiplicidad no se pueden medir en FACTORES (casi ninguna idea trae año
ni Sharpe en muestra). Se integran como corrección declarada, no medida: efecto esperado = efecto publicado × (1 − 0,58) si está publicado.
