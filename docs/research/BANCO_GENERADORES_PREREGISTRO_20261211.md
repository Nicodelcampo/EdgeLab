# Mini-Builder y SQX sobre el banco de señales plantadas — diseño fijado antes de correr (2026-12-11)

Estado: PRE-REGISTRO (calibración del PROCESO, como PR 210). No evalúa ninguna estrategia ni produce desenlaces: no va al contador global de
pruebas. Se fija antes de ver ningún número de los protocolos nuevos.
Fecha: 2026-12-11
Familia / módulo: discovery (calibración de generadores)
North Star: sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
Procedencia: rama `claude/banco-generadores-20261211`, apilada sobre `claude/banco-plantado-20261211` (PR 210). Código
`edgelab/discovery/banco_generadores.py`, `tools/banco_generadores.py`, `tests/test_banco_generadores.py`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41 (tablas no vigentes sólo como ruido), unidades en R neto.

## Pregunta
`BANCO_PLANTADO_RESULTADOS_20261211.md` dejó NO MEDIDOS a Mini-Builder y SQX. ¿Qué potencia y qué falsos tienen sus procesos de decisión
sobre el mismo banco, y en cuál conviene gastar el presupuesto de pruebas?

## Datos y gobernanza
Las mismas 4 tablas (`reversion_extremos_mc`, `orb_v2_multiclase`, `externas_estructurales_a5`, `orb_v3_mecanica`), SÓLO sesiones DESC de
A5, signo diario sorteado (ruido). Ni REP, ni HOLDOUT, ni EMBARGO, ni TERMINAL; ningún dataset sellado. Mismos mundos que PR 210 (misma
semilla `20261211`, mismos efectos 0,03–0,25 R neto/op, misma partición 7:2 pseudo-DESC / pseudo-REP), así las comparaciones son de a pares.
Réplicas: 200 por nulo (neto_cero y realista) y 100 por efecto y familia. Se corre en Kaggle (cuenta nicolasbuttaro), nunca en la PC de Nico.

## Qué se emula
Las celdas del banco hacen de «combinaciones» (Mini-Builder) o de «estrategias del databank» (SQX). No se corre el compositor de bloques
sobre precios ni el genético de StrategyQuant X (SQX es un programa de Windows con licencia, no corre en Kaggle): se mide la ESTADÍSTICA
de selección y de confirmación de cada uno, que es lo que decide qué se promueve.

| Protocolo | Qué es | Descubre |
|---|---|---|
| `mini_builder_motor` | Fase 1 de `fase1_gpu_matricial.py` (t diario con ceros, 5 nulos internos por desplazamiento circular ≥ 20 días de los retornos brutos, semilla 20261203) → Top-30 con ops/mes ≥ 2 por (pctl, delta_t, t) → motor de `run_motor_mini_builder.py`: mediana de R/op en pseudo-REP (≥ 10 ops) contra 39 selecciones sobre días permutados en bloques de 5; pasa con p ≤ 0,05 y mediana > 0 | las 30 elegidas |
| `mini_builder_top30` | diagnóstico: sólo el Top-30 de DESC | las 30 (no es regla de decisión) |
| `mini_builder_f1` | diagnóstico: la pantalla «CANDIDATO_F1» (t ≥ 1,5, delta_t ≥ 0,5, pctl ≥ 0,9, ops/mes ≥ 2) | las que pasan |
| `sqx_contrato` | Builder = las 10 mejores por t en pseudo-DESC (ventana de construcción); contrato `sqx_calidad.REQ` con todo lo calculable: R ≥ 0,10, t > p95 del máximo nulo de la búsqueda, ≥ 200 ops, 12–400/año, ≥ 4/5 bloques, pseudo-REP > 0 (tramo sin usar, una vez), otros mercados ≥ 0,6, DD ≤ 20 R, racha ≤ 12, top-5 ≤ 0,5, peor ≥ −3 R, gaps ≤ 0,3 | las VALE |

Desvíos conocidos respecto de los programas reales (se fijan ahora y se informan con el resultado):
1. El «retorno de otro día» de una celda es N_celda(día) × media bruta de los eventos de esa ejecución ese día (análogo en tablas de «señal
   fija × retorno desplazado»).
2. Las 39 corridas nulas del motor eligen sobre el mismo mundo SIN el efecto plantado. En precios reales una parte del efecto quedaría como
   deriva en la serie permutada; quitarlo FAVORECE al motor: su potencia medida es una cota superior.
3. SQX: el t del contrato y el del nulo se miden con sumas diarias (como `nulo_busqueda_p95`), no por operación. Correlación con la cartera
   y diversificación no aplican (no hay cartera). El genético explora más que las celdas del banco: la búsqueda real es MÁS intensa y su
   umbral nulo más alto, así que la potencia medida también es cota superior.
4. «Verdadera» = ≥ 50 % de los eventos plantados (como PR 210).

## Métricas (las de PR 210)
Potencia = P(detecta la plantada) por efecto; P(algún falso por familia) en neto_cero (peor caso) y realista; FDR agrupada; FDR de lo
confirmado según π con la fórmula de `prior_zoo.csv`: α(1−π) / (α(1−π) + βπ), α = falso neto_cero, β = potencia a 0,10 R.

## Cómo se decide (fijado antes)
- Un proceso «merece presupuesto de pruebas» si a 0,10 R neto/op tiene potencia ≥ la de la cadena estándar (0,16) con P(algún falso,
  neto_cero) ≤ 0,05. Entre los que cumplen, se prefiere el de menor FDR con π = 0,05.
- Si ninguno de los dos cumple, la recomendación es no gastar pruebas en ellos como detectores y gastarlas donde PR 210 ya midió más
  potencia por prueba (hipótesis prespecificada / canasta de primas).
- Los diagnósticos (`top30`, `f1`) sólo explican por qué el proceso detecta o no; no deciden.

## Cómo podría refutarse
Si con la REP real (2/7) o con precios reales el motor o el contrato detectan ≥ 0,5 a 0,10 R con falso ≤ 0,05, la recomendación cambia.

## Anexo (antes de correr): metamodelo sin `fric_r` (pedido de RONDA2.md, decisión 7, PR 211)
RONDA2 adopta el metamodelo como orden de congelamiento sólo si, reentrenado sin `fric_r`, mantiene ≥ 0,02 de AUC fuera de familia
sobre ordenar por t. Lo mido con la misma medición del PR 210: `banco_plantado.candidatas` sin cambios (semilla 20261212, 2.000 mundos
realistas por familia, top-10 congeladas, rasgos sólo de pseudo-DESC), más 1.000 mundos neto_cero por familia sólo para probar.
Herramienta: `tools/banco_metamodelo_sin_friccion.py`. Control: el modelo completo debe reproducir `metamodelo_validacion.csv` del PR 210.

Regla fijada ahora: **se adopta** el orden sin `fric_r` si la ganancia media de AUC fuera de familia sobre t es ≥ 0,02 en el mundo
realista **y** no es negativa en el mundo neto_cero (donde no hay artefacto de fricción). Si la ganancia queda entre 0 y 0,02, sigue t.
Falsos: por mundo se congelan 1 y 3 candidatas según cada orden y se informa la fracción de congeladas falsas y si la plantada entra;
es descriptivo (no decide), porque el conteo de pruebas no cambia con el orden.

## Anexo 2 (antes de correr, exploratorio): metamodelo entrenado con los dos mundos
Resultado del anexo 1: sin `fric_r` gana +0,038 en realista y pierde −0,017 en neto_cero → no se adopta. Pregunta siguiente, fijada
antes de mirarla: ¿un metamodelo entrenado con realista + neto_cero de las otras familias gana en los dos mundos? Mismas candidatas
(salida del notebook del anexo 1, sin regenerar), misma validación por familia. Regla: se propone para RONDA2 sólo si la ganancia media
de AUC sobre t es ≥ 0,02 en cada mundo y no es negativa en más de 1 de 4 familias. Es exploratorio: los mundos de prueba son los mismos
que los de entrenamiento (de otras familias), así que un resultado favorable pide confirmación con un tercer mundo antes de usarse.
