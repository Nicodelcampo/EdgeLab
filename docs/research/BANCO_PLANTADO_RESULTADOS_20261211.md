# Banco de señales plantadas, prior del zoológico y metamodelo de replicabilidad — resultados (2026-12-11)

Estado: PROVISIONAL — calibración del PROCESO (qué detecta cada generador cuando la señal es conocida). No evalúa ninguna estrategia ni
produce desenlaces: no va al contador global de pruebas. Puntos 2 y 12 de `docs/research/HANDOFF_PLAN_NICO_20261211.md`.
Fecha: 2026-12-11
Familia / módulo: discovery (calibración de generadores)
North Star: sha256 `f8e6660fc102c1a6af95916eeddeddc1b0df6b5429cc8e3e2732888ba9cc3930`
Procedencia: rama `claude/banco-plantado-20261211` desde `586492ce`; código `edgelab/discovery/banco_plantado.py`, `banco_primas.py`,
`metamodelo.py`, `tools/banco_plantado.py`; agregados en `docs/research/banco_plantado_20261211/`. Corrido en un contenedor de Claude
(no en la máquina del autopilot, no en Kaggle: el puente bloquea bajar el M1 y no hizo falta).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41 (tablas no vigentes no se interpretan), unidades en R neto.

## Qué se midió
**Base de ruido** = 4 tablas de eventos reales del repo, sólo sesiones DESC de A5 (ni REP, ni HOLDOUT, ni EMBARGO, ni TERMINAL):
`reversion_extremos_mc` (17.382 eventos, 2.076 sesiones), `orb_v2_multiclase` (75.104 / 2.870), `externas_estructurales_a5`
(47.921 / 2.892), `orb_v3_mecanica` (85.448 / 2.866). Las tablas figuran NO VIGENTES (K41): se usan SÓLO como ruido, con el signo bruto
de cada día sorteado ±1 (todas las celdas a la vez), así que no se interpreta nada de ellas. Queda la estructura real: tamaño de las
celdas, solapamiento entre celdas, fricción y concentración por día.
**Señal plantada**: una celda elegible al azar (n ≥ 60) recibe +efecto R NETO por operación (0,03 a 0,25 R). Dos mundos nulos:
«realista» (el mercado sin ventaja: cada celda rinde −fricción) y «neto_cero» (cada celda rinde 0 neto: el peor caso para falsos).
**Partición**: los meses DESC se reparten 7:2 en pseudo-DESC / pseudo-REP. La pseudo-REP es 2/9 de la DESC; la REP real es 2/7 de la
DESC (≈ 1,3 veces más grande), así que la potencia de confirmación que da el banco es algo CONSERVADORA.
Réplicas: 200 por nulo y 100 por efecto y familia (error estándar ≈ 0,05 en una potencia de 0,5).

## 1. Qué detecta cada generador (promedio de las 4 familias, mundo realista)
| efecto R neto/op | cadena estándar (tablas) | cadena sin puerta MDE | nulo_busqueda p95 (sólo exploración) | discovery max | discovery réplica | MetaSimu V3 |
|---|---|---|---|---|---|---|
| 0,05 | 0,08 | 0,15 | 0,09 | 0,03 | 0,01 | 0,10 |
| 0,07 | 0,12 | 0,24 | 0,21 | 0,06 | 0,04 | 0,19 |
| 0,10 | **0,16** | **0,38** | 0,36 | 0,12 | 0,08 | 0,27 |
| 0,15 | 0,19 | 0,53 | 0,56 | 0,20 | 0,18 | 0,35 |
| 0,25 | 0,21 | 0,77 | 0,83 | 0,46 | 0,46 | 0,54 |
| **P(algún falso por familia), nulo neto_cero** | 0,010 | 0,061 | 0,040 | 0,020 | 0,014 | 0,051 |
| P(algún falso), nulo realista | 0 de 800 | 0,015 | 0 de 800 | 0 de 800 | 0 de 800 | 0 de 800 |

Por familia, a 0,10 R la cadena estándar va de 0,05 (reversión) a 0,28 (ORB v3). Detalle: `resumen_banco.csv`.
MetaSimu V3 «descubre» la cartera elegida (5 celdas): cuando pasa, 33 a 54 % de lo elegido no es la plantada (FDR alto por diseño, es
un selector de cartera, no un detector de celdas).

**Por qué la cadena estándar casi no confirma** (`puertas_cadena.csv`): congela la celda plantada en 87–100 % de los mundos (la
exploración funciona), pero en pseudo-REP la celda tiene 70–160 operaciones y su MDE80 queda en 0,13–0,23 R. La puerta «MDE80 ≤ 0,1 R»
la rechaza 70–93 % de las veces aunque el efecto sea 0,25 R. Para cumplirla hacen falta ≈ (2,49/0,1)² ≈ 600 operaciones en REP con
desvío ≈ 1 R: sólo las celdas muy frecuentes pueden confirmarse. Potencia por tamaño de la celda (efecto 0,10 R): 60–400 ops ≈ 0;
> 1.000 ops 0,54 (sin la puerta 0,74).

**El costo de sacar la puerta**: la potencia a 0,10 R sube de 0,16 a 0,38, pero el falso por familia en el peor caso sube de 0,010 a
0,061 (en el mundo realista 0,015). No es una regla nueva: es la medida que hace falta para decidirla (ver «Decisiones»).

## 2. Primas mensuales plantadas (acción 2 del plan de generadores)
Base: 8 ETF (SPY, TLT, GLD, EFA, EEM, IEF, VNQ, HYG; Twelve Data, rendimiento apertura→cierre del MISMO mes), sólo meses DESC (138
meses entre 2006 y 2025-07), signo del mes sorteado (el mismo para todos). Se planta Sharpe anual 0,3 / 0,5 / 0,8. 2.000 réplicas.
| protocolo (10 años de calendario ≈ 70 meses DESC) | Sharpe 0,3 | 0,5 | 0,8 | falso con Sharpe 0 |
|---|---|---|---|---|
| una prima prespecificada (signo declarado), t unilateral 0,05 | 0,20 | **0,34** | 0,63 | 0,048 |
| canasta de 2 primas prespecificadas | 0,36 | 0,59 | 0,84 | 0,050 |
| búsqueda entre 8, BH q 0,10 | 0,10 | 0,21 | 0,55 | 0,080 (FDR 0,39 a Sharpe 0,5) |
| búsqueda + réplica 7:2 | 0,01 | 0,03 | 0,13 | 0,008 |
Con toda la serie DESC (≈ 11,5 años efectivos) la prima prespecificada sube a 0,48 a Sharpe 0,5 y a 0,83 a Sharpe 0,8.
**El objetivo del plan (detección ≥ 0,5 a Sharpe 0,5 con 10 años y FDR ≤ 0,2) no se alcanza con una prima sola usando sólo DESC**; lo
alcanza una canasta de 2 primas prespecificadas (0,59) o la serie DESC entera con hipótesis declarada (0,48, al borde). Buscar entre
primas sin hipótesis previa no lo alcanza nunca con este largo.

## 3. Metamodelo de replicabilidad (paso 3 del documento de reuso)
Entrenado SOLO con el banco: 80.000 candidatas congeladas (2.000 mundos × 4 familias × top-10), rasgos medidos sólo en pseudo-DESC
(t, rango, celdas elegibles, brecha de t, n, sesiones, fricción, media, fracción de años positivos, t mínima de las dos mitades, corte),
objetivo = la candidata es la plantada. Validación dejando afuera una familia entera por vez (`metamodelo_validacion.csv`):
| familia afuera | AUC modelo | AUC ordenar por t (hoy) |
|---|---|---|
| externas_estructurales_a5 | 0,914 | 0,858 |
| orb_v2_multiclase | 0,924 | 0,863 |
| orb_v3_mecanica | 0,943 | 0,902 |
| reversion_extremos_mc | 0,895 | 0,861 |
Sólo la primera congelada: 0,889–0,951 contra 0,835–0,884. Mejora consistente de 0,04–0,07 de AUC fuera de familia. Lo que más pesa
además de t: muchas celdas elegibles (multiplicidad) baja la probabilidad; media por operación alta con la misma t (pocas operaciones)
la baja. La fricción entra con signo positivo: es un artefacto del mundo realista (las celdas nulas caras rinden más negativo) y no se
debe usar fuera del banco. La calibración absoluta NO se transporta (en el banco 30–43 % de las candidatas son reales; en el zoológico
real muchísimas menos): lo útil es el ORDEN.
**No se usaron los pares descubrimiento→réplica del embudo** (`urgencia_vs_evidencia_20261117/RESULTADO_PASO2.md`, b = −0,26): su
ventana de réplica (2026-04 → 09) incluye meses HOLDOUT de A5 (abril y septiembre de 2026). Como etiqueta serían una métrica de holdout.

## 4. Prior del zoológico (paso 2): cuánto vale una confirmación
FDR de lo confirmado = α(1−π) / (α(1−π) + βπ), con α = falso por familia del banco (peor caso neto_cero) y β = potencia a 0,10 R
(`prior_zoo.csv`). π = fracción de familias probadas que tienen una ventaja real de ese tamaño.
| π | cadena estándar | cadena sin MDE | discovery max | MetaSimu V3 |
|---|---|---|---|---|
| 0,02 | 0,76 | 0,89 | 0,89 | 0,90 |
| 0,05 | 0,55 | 0,76 | 0,76 | 0,78 |
| 0,10 | 0,36 | 0,59 | 0,60 | 0,63 |
| 0,24 (tasa «en seguimiento» de `tasa_base_fuentes_20261211`) | 0,17 | 0,34 | 0,34 | 0,37 |
En el mundo realista no hubo ningún falso en 800 nulos para la cadena estándar (cota 95 % ≈ 0,004): ahí su FDR queda en ≈ 0,32 con
π = 0,05 y ≈ 0,19 con π = 0,10.
La tasa 24 % es una cota alta de π (cuenta «en seguimiento», con 0 promovidos), así que el FDR real de cualquier generador es más alto
que la última fila. Con 0 edges promovidos y π probablemente ≤ 0,05, **una confirmación aislada vale poco: hace falta hipótesis
previa (sube π) o más muestra (sube β)**, que es la conclusión del plan de generadores («hipótesis con prior sobre búsqueda ciega»).

## Decisiones que esto deja para Nico (ninguna se aplicó)
1. Puerta MDE80 ≤ 0,1 R de la cadena estándar: mantenerla (FP 1 %, potencia 16 % a 0,10 R) o reemplazarla por un mínimo de operaciones
   REP según el efecto que interesa detectar (sin ella: FP 1,5–6 %, potencia 38 %). Hoy la cadena sólo puede confirmar celdas con
   > 600 operaciones en REP.
2. Usar el metamodelo como orden de congelamiento (en lugar de t sola) en exploraciones nuevas: +0,04–0,07 de AUC fuera de familia.
   Requiere pre-registro y comprobar que no cambie el conteo de pruebas.
3. Primas: declarar canastas de 2+ primas prespecificadas en lugar de primas sueltas.

## MEDIDO / NO MEDIDO
MEDIDO: potencia y falsos de cadena_tablas, nulo_busqueda_p95, discovery max y réplica, MetaSimu V3 sobre 4 familias reales (DESC);
qué puerta frena la confirmación; primas mensuales en 8 ETF; metamodelo con validación por familia; FDR según π.
NO MEDIDO: Mini-Builder y SQX (SQX es externo; Mini-Builder ≈ discovery max, no corrido tal cual); `externas_escala_a5` (74 sesiones
DESC, muy corta); familias de cripto; señales plantadas con forma (decaimiento, régimen) en lugar de efecto constante; la REP real
(se usó pseudo-REP); el catálogo v5 y FACTORES como fuente de π (no tienen efectos comparables).

## Justificación económica / cómo podría refutarse
Un generador que no detecta una ventaja conocida de 0,10 R por operación no puede encontrar las reales; uno que la detecta con muchos
falsos llena el zoológico. Se refuta si, con la REP real (2/7) o con más réplicas, la cadena estándar llega a ≥ 0,5 de potencia a 0,10 R
manteniendo el falso por familia ≤ 0,05.

Aporte al referente: la cadena estándar sólo puede confirmar celdas de > 600 operaciones en REP; eso explica parte de «0 promovidos» y
deja medida la decisión de la puerta MDE.
