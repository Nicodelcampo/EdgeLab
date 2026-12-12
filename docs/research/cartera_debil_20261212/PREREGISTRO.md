# Cartera de ventajas débiles sin confirmación — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas. Familia nueva `CARTERA_DEBIL` (calibración del proceso de decisión: no evalúa una estrategia de mercado).
Etapa EF2. No toca REP, HOLDOUT, EMBARGO ni TERMINAL de A5: usa sólo las tablas de eventos DESC del banco plantado, con el signo de cada
fecha sorteado. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/cartera-debil-20261212`, apilada sobre `claude/triage-ideas-20261212` (PR 217, que trae el PR 211); el
banco es `edgelab/discovery/banco_plantado.py` del PR 210 (commit 8a198622), copiado idéntico.
Pedido: Nico, 2026-12-12 — «La mayoría no tendrá potencia y eso lo sabemos. Se puede ser rentable igual». Las decisiones de método son
mías según el North Star (delegado por Nico el 2026-12-11); el razonamiento va acá y en el PR.

## Justificación económica
La cadena vigente opera sólo lo confirmado, y el banco (PR 210) y el triage (PR 217) mostraron que con la muestra de confirmación que hay
casi ninguna ventaja realista (0,05–0,10 R) llega a confirmarse: potencia 0,38 a 0,10 R. Esperar la confirmación deja sin operar ventajas
que probablemente existen. La alternativa clásica es decidir por valor esperado con un prior honesto (Harvey-Liu 2015, «haircut» por
multiplicidad; Jacquier et al. 2025, muchas señales débiles; Kelly fraccional bajo incertidumbre del parámetro, MacLean-Thorp-Ziemba 2011):
operar chico lo que tiene valor esperado neto positivo después de achicar, diversificar entre ventajas poco correlacionadas para que el
ruido de cada una se promedie, y cortar en el forward lo que demuestra que no rinde. El riesgo es el de siempre: si el prior es optimista o
el nulo está mal especificado, la cartera opera ruido y pierde la fricción. Esta prueba mide las dos cosas en un mundo donde la verdad se
conoce.

## Regla (fijada en `edgelab/generador_prior/cartera_debil.py`, committeado con este pre-registro)
1. Posterior por idea prefijada: prior (1 − π)·{μ = −fricción} + π·N(0,074; 0,05²) sobre el R neto por operación μ. π = prior del
   asignador para una idea económica (`presupuesto.prior`: (21+1)/(53+2) × 0,25 = 0,10). 0,074 = efecto útil 0,10 R × (1 − 0,26)
   (McLean-Pontiff, `triage.ACHIQUE_FUERA_DE_MUESTRA`). Verosimilitud m ~ N(μ, se²) con se agrupado por día. La multiplicidad entra por π.
2. Opera si E[μ | datos] > 0 y n ≥ 30. Tamaño: Kelly fraccional absoluto w = κ·E[μ] / (s² + Var[μ]), κ = 0,25 / 0,074 (una celda con
   E = 0,074 y varianza 1 R² recibe el tope), tope 0,25 por celda y Σw ≤ 1 (`canasta.DEFECTOS`), filtro voraz |ρ| ≤ 0,5 de las sumas diarias.
3. Freno en el forward, por celda: e-proceso de futilidad de `EProceso` (H0: E[x] ≥ 0, lado «menor», cotas = 1,5 × rango de la muestra)
   corta con e ≥ 10; corta también con drawdown de la celda > 8 × |piso| o con una operación fuera de las cotas (LIMITE_VIOLADO). Lo cortado
   no vuelve y su peso no se reparte. No es un freno diario por P&L de cartera (F-FRENO-DIARIO-NO): es por celda y por evidencia.

## Banco (`tools/cartera_debil_banco.py medir`)
- Ruido: las 4 tablas DESC del banco (reversion_extremos_mc, orb_v2_multiclase, externas_estructurales_a5, orb_v3_mecanica). En cada ronda
  el signo de cada FECHA se sortea ±1 una sola vez para las 4 familias (la correlación entre familias del mismo día queda).
- Calendario: el último 25 % de los meses calendario (desde 2020-09; 35 meses con sesiones DESC) es el pseudo-forward; lo anterior es la
  muestra de la idea. Las tasas por mes son por mes DESC.
- Ronda: 20 ideas prefijadas (5 celdas plantables al azar por familia). Cada idea es real con probabilidad π_mundo; si es real su celda
  rinde δ ~ U{0,05; 0,07; 0,10; 0,15} R neto por operación en la muestra y en el forward (δ/2 en el forward en P10_DECAE).
- Escenarios (rondas por escenario: 5.000; semilla 20261214):
  NULO_REALISTA (π 0, las celdas rinden −fricción), NULO_NETO_CERO (π 0, rinden 0 neto: peor caso para la regla, cuyo nulo dice −fricción),
  P04 (π 0,04), P10 (π 0,10, PRIMARIO: el prior de la regla coincide con el mundo), P25 (π 0,25), P10_DECAE (π 0,10, efecto a la mitad
  en el forward).
- Reglas comparadas sobre las MISMAS 20 ideas de cada ronda:
  BAYES (la regla); AZAR (el mismo número de celdas y los mismos pesos de BAYES, en celdas sorteadas entre las 20, mismo freno);
  CONFIRMA (prueba única por idea prefijada en TODA la muestra —más dato que la REP vigente: generosa con la confirmación—, p unilateral
  normal, BH q 0,10 sobre las 20, ≥ 4/5 bloques positivos, media > 0, ≥ 30 sesiones; tamaño = el mismo Kelly con π = 1; mismo freno).
  Descriptivas: CONFIRMA_REP (la misma prueba sólo en los meses pseudo-REP 7:2), BAYES_SIN_FRENO, BAYES_IGUAL (mismas celdas y exposición,
  pesos iguales), BAYES_PI04 (π de la regla = 0,04, prior de «regla»), TODAS (las 20 con peso 1/20, sin freno).
- Métrica por ronda: R neto por mes del forward (exposición en unidades de presupuesto), drawdown máximo diario, P(total < 0), celdas que
  opera, reales entre las que opera, cortes del freno. Sharpe anual medio de la serie mensual (descriptivo).

## Pruebas (familia CARTERA_DEBIL, 3) — IC 95 % normal de la media sobre las 5.000 rondas (diferencia pareada por ronda)
- T1 (primaria): en P10, R/mes de BAYES − AZAR con límite inferior > 0, y R/mes de BAYES > 0. → elegir por posterior le gana a la suerte.
- T2: en P10, R/mes de BAYES − CONFIRMA con límite inferior > 0. → no esperar la confirmación paga más que esperarla.
- T3: en P04 (mundo más pobre que el prior de la regla), R/mes de BAYES con límite inferior > 0. → la regla sigue ganando si el prior es optimista.
- Cota del nulo (condición, no prueba): en NULO_REALISTA y NULO_NETO_CERO, R/mes medio de BAYES ≥ el de AZAR y ≥ −0,10 R/mes.
Veredicto: T1 + T2 + cota → INTEGRAR (la regla entra al asignador y al forward). T1 + cota sin T2 → DIAGNOSTICO (se integra como opción
documentada; la cadena vigente sigue siendo la puerta). Si falla T1 o la cota → NO_INTEGRAR y se documenta por qué. T3 se reporta y
no cambia el veredicto (dice hasta dónde aguanta un prior optimista).

## Cómo podría refutarse
T1 falla: el posterior no separa ideas reales de ruido mejor que el azar con este prior y esta muestra (la cartera débil es sólo exposición).
T2 falla: la confirmación con la muestra completa ya recoge lo que se puede ganar; no esperar no agrega (o agrega ruido).
Cota falla: en un mundo sin ventajas la regla opera ruido y pierde más que la fricción esperada de lo elegido al azar.

Antecedentes: `python tools/antecedentes.py "cartera muchas ventajas débiles valor esperado prior sin confirmación kelly fraccional freno"`
→ NO_REPETIR relacionado: F-FRENO-DIARIO-NO (freno diario por P&L de cartera; acá el freno es por celda y por evidencia, y se mide contra
BAYES_SIN_FRENO); F-FILTRO-PICOS-NO-AGREGA y F-GEX-DIA-TENDENCIA sólo por palabras. PALANCA F-CONFIRMACION-LA-FIJA-LA-SENAL (el tiempo
de confirmar lo fija la señal/ruido): es la premisa de esta prueba. Reutilizo `presupuesto.prior`, `triage.ACHIQUE_FUERA_DE_MUESTRA`,
`EProceso`/`FRACCIONES` de `edgelab/funnel/secuencial.py`, los defectos de `edgelab/funnel/canasta.py` y el banco del PR 210.
`tools/existente.py buscar "posterior bayes kelly cartera tamaño fraccional"` encontró `tools/vias_rentabilidad.py` (posterior en grilla del
Sharpe anual con muestras limpias, para candidatas ya medidas) y `tools/edges_probables.py` (niveles PROBABLE/POSIBLE por P(>0)): miden en
Sharpe anual con evidencia citada a mano, no en R por operación con una masa puntual en −fricción; la forma cerrada de acá es otra.
Potencia previa: 5.000 rondas por escenario; con el desvío de R/mes por ronda visto en la corrida de humo (≈ 0,5 R/mes en P10) el error de
la media pareada es ≈ 0,007 R/mes: T1 y T2 detectan diferencias ≥ 0,02 R/mes. Corrida de humo (semilla 20261213, 20 rondas, VISTA antes de
escribir esto, para verificar la tubería): BAYES 0,44 R/mes en P10 contra AZAR −0,07 y CONFIRMA 0,42; en P04 0,18; en los nulos ≈ 0.
Después de verlo agregué sólo CONFIRMA_REP (descriptiva) y cambié la semilla; no cambié la regla, los escenarios ni las pruebas.
Cambio respecto a falla previa: no es una estrategia ni repite ninguna; es la regla de decisión que reemplazaría «sólo lo confirmado».
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 y §2 (sólo DESC; el forward es un pseudo-forward dentro de DESC), §4 (decisión por
valor esperado vs confirmación: esto es lo que se mide), K51 (contar antes de correr), §10 (se compara por mes), unidades en R neto.
Diagnóstico de mecanismo: no aplica — no hay grilla ni perillas que se elijan con datos; prior, κ, tope, ρ, umbral del freno y escenarios se
fijan acá y en el código committeado.
Frecuencia: no aplica como estrategia — la unidad de comparación ya es R neto por mes del forward (con meses sin operaciones en 0) y TODAS
es la variante «más frecuente» (opera las 20 ideas siempre); se compara por R/mes, P(pierde) y drawdown.
K68: excluye — no lee M1 de NT8; usa las tablas de eventos ya construidas del banco del PR 210.
Pregunta 1: ¿gana? R neto por mes del pseudo-forward (meses no usados para decidir) de la cartera BAYES contra cero y contra AZAR y
CONFIRMA, familia BH propia CARTERA_DEBIL (3 pruebas).
Pregunta 2: ¿de dónde? (no mata) cuánto viene de elegir (BAYES vs AZAR con la misma exposición), del tamaño (BAYES vs BAYES_IGUAL), del freno
(BAYES vs BAYES_SIN_FRENO) y del prior (BAYES vs BAYES_PI04); el placebo de dirección es el mundo nulo (signo sorteado) y el de
exposición equivalente es AZAR.

## Qué NO se mide acá
- La búsqueda a ciegas (explorar y congelar las mejores celdas) con esta regla: acá cada idea es UNA celda prefijada, como el motor de
  hipótesis de la ronda 2. Con búsqueda el posterior debería usar π/K y sólo la muestra no usada para elegir; queda NO MEDIDO.
- Mercados reales: el banco usa ruido real con ventajas plantadas; la tasa de ideas reales del repo (π) no está medida (0 promovidas).
- Costos de ejecución distintos de la fricción de la tabla, y capacidad.
