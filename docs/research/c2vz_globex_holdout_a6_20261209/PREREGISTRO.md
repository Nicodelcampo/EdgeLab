# C2VZ_GLOBEX_HOLDOUT_A6: lectura informativa del HOLDOUT A5 de C2VZ_GLOBEX (señal C2_VZ dentro de la sesión CME) (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO — EF4 (datos no usados: HOLDOUT A5 de `C2VZ_INTRADIA`, 48 meses 2011–2026-09; TERMINAL sin leer). Familia
`C2VZ_INTRADIA` (primera lectura; nunca abierta: `HOLDOUT_VENTANAS.jsonl`). Familia de la prueba en el contador: `C2VZ_GLOBEX_HOLDOUT_A6`
(padre `C2VZ_INTRADIA`). **Pruebas: 1.**
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `tools/c2vz_globex_holdout_a6.py` (`potencia` ya corrida sólo sobre REP: `POTENCIA.json`; `leer` registra la apertura y
recién después filtra las operaciones HOLDOUT).
Autorización: HOLDOUT-A6 §A6-2 (lectura informativa sin potencia, firmada por Nico el 2026-12-09); pedido de Nico del 2026-12-09 («más
estrategias rentables, más frecuencia… evitando tener que ir a forward»), ítem 5 de `inventario_frecuencia_20261209/INVENTARIO.md`.
Cambio respecto a falla previa: C2VZ en la sesión regular no servía (la ventaja es nocturna, `c2vz_intradia_20261130`). Esta es la forma
nocturna dentro de la sesión CME, ya replicada en REP (+0,034 R, 4/4 índices positivos). El lector se corrigió por K68 antes de leer: el
empalme de NT8 cae a las 22:00–23:00 ET, dentro del tramo. REP quedó idéntico (commit del 2026-12-09).

## Regla congelada
`tools/c2vz_globex_20261130.py::operaciones` sin cambios:
- Señal C2_VZ al cierre CBOE del día d: 0,5·(z6 de la implícita del índice + z6 de VIX9D) < −1. Implícitas: NQ VXN, ES VIX, YM VXD, RTY RVX.
- Compra al cierre de la vela 18:00 ET de la sesión CME siguiente y sale al cierre de la vela 09:30 ET.
- Stop 0,5 × ATR20 de los rangos regulares; R neto con la fricción canónica (`edgelab.costos`).
- Cuatro índices, 1 R por operación.

M1 con el roll ajustado (`c2vz_intradia_20261130.leer_m1`, modo suma).

## Qué se lee
Pregunta 1: Sharpe anual de la serie mensual de R neto de la cartera de 4 índices en los 48 meses HOLDOUT A5. Los meses sin operaciones
cuentan 0. Meses no usados para elegir (`no_usados_para_elegir=True`), contra cero, α 0,05 una cola, prueba única.
Se publican además, descriptivos: R/op neto y bruto, t por operación, IC 90 %, MDE, meses positivos, peor mes, resultado por índice y por
año.
Pregunta 2: no aplica en esta lectura. La regla es sólo compradora (prima nocturna condicionada a la caída de la implícita), y la exposición
nocturna sin señal ya se midió en DESC (P2). Por LECTURA-A1, cobrar por exposición no la mata; los placebos quedan para el forward si la
posterior la vuelve operable.

## Potencia (POTENCIA.json, antes de leer)
Potencia previa:
- REP: 563 operaciones en 32 meses (17,6 por mes); +0,034 R/op, sd 0,73; Sharpe mensual 0,53 (t 0,86).
- Con 48 meses HOLDOUT (≈ 844 operaciones previstas) el error estándar del Sharpe es 0,50. La potencia es 0,28 con el efecto completo y
  0,13 con la mitad; MDE al 80 % 1,24.
- No llega a 0,8: la lectura es **informativa (A6-2)**.

## Cómo se usa (decidido antes)
- Entra al libro de evidencia como candidata nueva `C2VZ_GLOBEX` (vía `C_PROP_INTRADIA`).
  - Prior: prima nocturna publicada (Cliff, Cooper y Gulen 2008; Lou, Polk y Skouras 2019), μ0 0,1, τ 0,3.
  - Evidencias: REP como `replica` (32 meses, h 0,1 por la contaminación declarada en `PREREGISTRO_GLOBEX.md`) y el HOLDOUT como `holdout`
    (h 0).
  - Correlaciones declaradas, no medidas: 0,3 con NQ_TR y con RQ5 (índices intradía), 0,5 con CARRIL2 (misma señal).
- Si la posterior pasa a POSIBLE o PROBABLE, el tamaño sale de la posterior en la vía de props. Si no, queda PISTA para el forward en papel.
- Nunca se eligen índices por su número en el holdout: la cartera es la de los 4.
- La apertura de `C2VZ_INTRADIA` se gasta; sólo se relee por un error de integridad registrado (A6-1).

Antecedentes: «C2_VZ / noche / Carril 2» — `c2vz_intradia_20261130/RESULTADO.md` (noche +0,067 ATR, t 3,72; sesión regular ≈ 0; Globex REP
+0,034 R, NO_CONCLUYENTE), `F-C2VZ-VENTAJA-NOCTURNA`, `revision_motor_20261130/REVISION.md` (Carril 2 confirmado).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §2 (A5), §3 (K68 roll NT8: corregido en el lector antes de leer; K34 costos canónicos;
K40 stop al nivel; K58 hora de Nueva York), §4, §11 (dos preguntas, K70).
Diagnóstico de mecanismo: no aplica — sin grilla. Una regla de una noche con parámetros fijados el 2026-11-30, sin perillas libres.
Frecuencia: ≈ 17,6 operaciones por mes entre los 4 índices (≈ 4 por índice). Es la variante más frecuente de C2_VZ compatible con el plano
diario de las props. La swing opera menos y cruza el plano. Se compara por R neto por mes y % de meses positivos.

## Justificación económica
La prima de riesgo de las acciones se cobra mayormente de noche: los inversores institucionales rebalancean en la sesión regular y los
minoristas abren posiciones en la apertura. Esa prima es mayor cuando la volatilidad implícita cae rápido: baja la demanda de cobertura y el
riesgo de cola cotiza más barato. La regla compra sólo esas noches y dentro de la sesión CME, que es lo que permiten las props.

## Cómo podría refutarse
R neto ≤ 0 por mes en los 48 meses HOLDOUT (Sharpe ≤ 0). Junto con el ≈ 0 de la sesión regular, mostraría que la noche de C2_VZ no paga
la fricción de un viaje intradía con stop de 0,5 ATR. La posterior caería por debajo de lo operable.
