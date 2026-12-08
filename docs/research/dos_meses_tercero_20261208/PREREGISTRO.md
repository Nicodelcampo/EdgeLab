# DOS_MESES_TERCERO: ¿lo que se ve increíble en dos meses de backtest conserva algo en el tercero? Cinco niveles de rigor (pre-registro, 2026-12-08)

Estado: PRE-REGISTRO — EF2 (exploratorio, sólo meses DESC de A5; REP, HOLDOUT, EMBARGO y TERMINAL sin leer). Familia nueva
`DOS_MESES_TERCERO`. **Pruebas:** 10 (5 niveles × 2 universos, BH q 0,10).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/dos_meses_tercero.py` (`construir` arma y guarda las operaciones; `analizar` hace la lectura).
Cambio respecto a falla previa: no se elige una regla ni una cartera para operar: se mide un PROCESO de elección (2 meses → mes 3) en
cinco niveles de rigor declarados antes, contra la regla promedio y contra la elección al azar del mismo pozo (no es una campaña de picos).

Pedido de Nico (2026-12-08): «correr backtests de múltiples estrategias en distintos puntos del pasado, sin mirar el futuro […] distintos
niveles de rigurosidad y compuertas en la validación estadística (4 o 5 niveles), de menos (0 rigurosidad, criterio: estabilidad y pendiente
de la curva) a más. Para ver si estrategias (o grupos de estrategias) que son increíbles en esos dos meses (en curva, frecuencia de
operaciones, etc.) mantienen aunque sea algo en el 3.º, o el sobreajuste impide la totalidad de un beneficio posterior. Contexto:
declaración de un trader con robots que hace backtests de los últimos 2 meses […] Abarcá la mayor cantidad de estrategias y tipos de entrada
posibles.»

## Universos (los más amplios que ya existen con el motor calibrado)
- **U1, Mini-Builder H1:** 13.860 reglas (≈ 990 combinaciones de contexto y gatillo del catálogo de bloques × 14 futuros: NQ, ES, YM, RTY,
  EMD, GC, SI, HG, CL, NG, 6E, 6B, ZN, ZB). Salida fija a 7 barras dentro de la sesión (sin cruzar roll, K68), sin solapamiento por regla,
  R = neto / ATR(20) H1, fricción canónica (`edgelab.costos`). Mismas operaciones que `METODO_HOBBIECODE`
  (`metodo_hobbiecode.operaciones_instrumento`), ≈ 13 millones.
- **U2, catálogo v5 D1:** 2.405 celdas (instrumento × mecanismo × contexto) con stop, objetivo y salida por regla, salida forzada al fin de
  bloque (`data/corridas/catalogo_mecanismos_v5/ops.parquet`, 194.565 operaciones). Es de baja frecuencia (≈ 0,4 operaciones por mes y
  celda): se espera que los niveles altos queden casi vacíos, y eso es parte del resultado (el método de 2 meses no aplica a D1).

## Orígenes (as-of, sin mirar el futuro)
Los 39 tríos de meses calendario consecutivos con los tres meses en DESC de A5 (2006–2025). Ventana W = meses 1 y 2; resultado = mes 3.
- Se elige sólo con operaciones **cerradas** dentro de W; el resultado son las operaciones **abiertas** en el mes 3 (en U2, las que abren en
  el mes 3; las que abren en W y cierran en el mes 3 no cuentan en ningún lado).
- Los meses 3 son distintos entre orígenes (los W se solapan cuando dos orígenes son vecinos).

## Medidas en W de cada regla (R neto por operación, en orden de tiempo)
n, suma S, factor de beneficio PF, acierto, R² de la curva acumulada contra el número de operación, caída máxima de la curva DD, t = media /
(sd/√n), S de cada mes (m1, m2), S con costos dobles (S2x).

## Niveles de rigor (cada uno incluye al anterior)
| Nivel | Compuerta en W | Qué representa |
|---|---|---|
| N0 «curva» | n ≥ 5, S > 0, R² ≥ 0,80 | Lo que dice el trader: pendiente y estabilidad de la curva |
| N1 «frecuencia y PF» | + n ≥ 20 (≥ 10 por mes) y PF ≥ 1,3 neto | Curva linda con muchas operaciones y costos |
| N2 «por regla» | + t ≥ 2, los dos meses positivos, S / DD ≥ 3 | Validación estadística de cada regla sola |
| N3 «familia y meseta» | + BH q 0,10 sobre todas las reglas con n ≥ 5 en W; + la misma regla positiva en W en ≥ 50 % de los otros instrumentos donde operó ≥ 5 veces (al menos uno) | Multiplicidad y robustez a la vecindad |
| N4 «máximo» | + S2x > 0; + t ≥ z de Bonferroni (α 0,05 / reglas con n ≥ 5); + suma neta > 0 en los 12 meses DESC anteriores a W con ≥ 10 operaciones | Costos dobles, deflación por pruebas y historia más larga |

**Cartera de cada nivel (prueba):** TOP = las 10 de mayor puntaje S × R² entre las que pasan, con ≤ 2 por instrumento, pesos iguales.
Descriptivo: POOL = todas las que pasan, pesos iguales. Un origen sin ninguna regla que pase queda en caja (0) y se cuenta aparte.

## Qué se mide en el mes 3
R neto por mes de cada regla (0 si no opera), promediado en la cartera; R por operación; operaciones por mes; relación «mes 3 / promedio
mensual de W» (cuánto se conserva).

Pregunta 1: serie de 39 orígenes del R neto por mes de la cartera TOP en el mes 3, contra cero, por nivel y universo; BH q 0,10 sobre las
10; los meses 3 no se usaron para elegir dentro del proceso (`no_usados_para_elegir=True`). Como DESC ya fue explorado por los catálogos
que forman el universo, un GANA no habilita operar: pasa a REP (una lectura) o al forward. Un nivel con < 30 orígenes con selección queda
SIN_POTENCIA_PREVIA y no entra a BH.
Pregunta 2: contra (a) la **regla promedio** del pozo (todas las reglas con n ≥ 5 en W; es la exposición equivalente: mismo universo, sin
elegir) y (b) la **elección al azar** de 10 reglas del mismo pozo con el mismo tope por instrumento (200 sorteos por origen; p = fracción de
sorteos cuyo promedio de 39 orígenes iguala o supera al real). ACIERTO si le gana al azar (p ≤ 0,10); EXPOSICION si no.
Además (descriptivo): IC de rango (Spearman) entre S de W y el R del mes 3 sobre todas las reglas del pozo, media y t sobre orígenes;
y la cola contraria: las 10 de peor S × R² con R² ≥ 0,8 y S < 0 (¿el peor en W sigue siendo peor?).

## Cómo se lee (decidido antes)
- **«El sobreajuste se come todo»** si ningún nivel tiene R del mes 3 > 0 con su IC 90 % arriba de 0 y la regla promedio está igual o
  mejor.
- **«Conserva algo»** si algún nivel pasa BH contra cero Y le gana al azar del pozo (ACIERTO). Se publica qué fracción del R mensual de W
  conserva.
- **Dosis-respuesta:** se publica la curva nivel → R del mes 3. Si sube con el rigor, el rigor filtra sobreajuste; si es plana o baja, no.
- Nada de esto elige una regla para operar.

## Antecedentes, lectura previa, potencia, diagnóstico y frecuencia
Antecedentes: «selección por curva / dos meses / builder» — `metodo_hobbiecode_20261208/RESULTADO.md` (13.860 reglas H1: la fricción
decide; los filtros de hobbiecode casi no dejan nada), `catalogo_mecanismos_v5_20261208/RESULTADO.md` (elección as-of anual no le gana
a placebos), `atras_m1_20261117/RESULTADO.md` (lo elegido en 14 meses se refutó atrás), `urgencia_vs_evidencia_20261117` paso 2 (lo
elegido por el embudo no conservó nada en réplica, b −0,26), CLAUDE.md «Urgencia contra evidencia» (no hay regímenes que se apaguen en meses).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v7 — §0, §2 (sólo DESC, salida dentro del bloque), §3 (R neto, costos canónicos, K68), §4
(BH, MDE), §7 (K55/K56 diagnóstico), §10 frecuencia.
Potencia previa: medida en U2 antes de correr: sd del R mensual promedio de 10 celdas al azar 0,20 → con 39 orígenes el MDE (α 0,10 una
cola, potencia 0,8) es ≈ 0,07 R/mes. En U1 se publica el sd medido y su MDE. Los niveles con < 30 orígenes con selección no entran a BH.
Diagnóstico de mecanismo: la perilla es el nivel de rigor (5 valores, anidados: el número efectivo de variantes es ≤ 5 y están muy
correlacionadas). Se publica por nivel y origen cuántas reglas pasan, cuántas operaciones tienen y de qué instrumentos y arquetipos son,
con `edgelab.research.diagnostico_grilla` (operaciones por celda) y episodios por mes 3.
Frecuencia: se publica ops por mes de cada cartera en el mes 3; el nivel N1 exige ≥ 10 operaciones por mes en W (preferencia de Nico por
operar seguido); la comparación entre niveles es en R neto por mes y % de meses positivos, no en R por operación.

## Justificación económica
Si los mercados tienen regímenes de semanas a meses (flujos, volatilidad, tendencia), una regla que anduvo en los últimos dos meses podría
seguir andando en el siguiente: persistencia de corto plazo del rendimiento de reglas (momentum de estrategias). Lo que la contradice: con
miles de reglas, las mejores de dos meses son mayormente ruido (máximo de muchas variables), y en este repo no se midieron regímenes de
meses en índices (paso 1b de urgencia contra evidencia).

## Cómo podría refutarse
Si el R del mes 3 de la cartera TOP es ≤ 0 en todos los niveles (o no distinguible de la regla promedio ni del azar del pozo), la selección
por dos meses no predice el tercero en este universo, y la declaración del trader no se sostiene para reglas de este tipo. Si en cambio N0
(sólo curva) conserva y supera al azar, el rigor estadístico no es lo que agrega.
