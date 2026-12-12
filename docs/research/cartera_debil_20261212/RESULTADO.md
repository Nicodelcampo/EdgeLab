# Cartera de ventajas débiles sin confirmación — resultado de la ronda 1 (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 3 pruebas contadas (`CARTERA_DEBIL_20261212`, familia `CARTERA_DEBIL`). No
evalúa una estrategia de mercado. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO.md` (commit a154eaeb, contado en 75ac217a antes de medir); `python tools/cartera_debil_banco.py
medir` (5.000 rondas por escenario, semilla 20261214) → `resumen.csv` y `resultado.json`; las 240.000 filas por ronda no se versionan
(5,9 MB; quedan en la carpeta del proyecto de Claude Duet, `edgelab/cartera_debil_20261212/rondas_r1.csv.gz`, y se regeneran con el mismo
comando y semilla). Banco: `edgelab/discovery/banco_plantado.py` del PR 210 (8a198622) sin modificar. Corrido en un contenedor de Claude
Duet: sólo tablas de eventos DESC del repo; nada en la PC de Nico, nada sellado. `tools/registro_global.py` y la herramienta se corrieron
sin el `__init__` de `edgelab.funnel` (importa numba, que no está en el contenedor); los módulos usados no dependen de numba.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51.

## Resumen
1. **La cartera BAYES gana neto y le gana al azar y a confirmar.** En el escenario primario (P10: 1 de cada 10 ideas es real) rinde
   0,354 R por mes DESC del pseudo-forward (IC 95 % 0,338–0,371) contra −0,029 de AZAR con la misma exposición y 0,344 de CONFIRMA.
   T1 pasa (BAYES − AZAR = +0,383, IC +0,367 a +0,399), T2 pasa por poco (BAYES − CONFIRMA = +0,010, IC +0,005 a +0,016) y T3 pasa
   (en P04, con el prior de la regla dos veces y media optimista, BAYES rinde 0,150, IC 0,138–0,161).
2. **Veredicto pre-registrado: NO_INTEGRAR, por la cota del nulo, que planteé mal.** La cota pedía, en los dos mundos sin ventajas, que
   BAYES rindiera ≥ AZAR (en media puntual) y ≥ −0,10 R/mes. En NULO_REALISTA se cumple (−0,0022 contra −0,0056). En NULO_NETO_CERO
   BAYES da −0,0003 y AZAR +0,0001 (IC de ambos ±0,003): ahí TODA celda rinde exactamente 0 neto, así que el valor esperado de cualquier
   selección es 0 y «BAYES ≥ AZAR» era una moneda al aire por construcción. El veredicto se respeta: esta ronda no integra nada.
3. **Qué sigue:** ronda 2 con la cota corregida a no inferioridad (diferencia pareada BAYES − AZAR con límite inferior > −0,01 R/mes en
   cada nulo, fijada a priori como 3 % de la ganancia esperada) y TODO re-medido con semilla nueva, contada aparte (`PREREGISTRO_R2.md`).
   Las pruebas T1–T3 se vuelven a exigir con la semilla nueva; nada de esta ronda cuenta a favor.

## P10 (primario: el prior de la regla coincide con el mundo), 5.000 rondas de 20 ideas
| regla | R/mes | P(pierde) | P(opera) | celdas | reales entre ellas | DD mediana R | DD p95 R | Sharpe anual medio |
|---|---|---|---|---|---|---|---|---|
| BAYES | 0,354 | 0,07 | 0,83 | 1,8 | 1,51 | 1,7 | 4,9 | 1,26 |
| AZAR (mismas celdas y pesos, al azar) | −0,029 | 0,57 | 0,83 | 1,8 | 0,26 | 3,1 | 13,0 | −0,23 |
| CONFIRMA (toda la muestra, BH q 0,10) | 0,344 | 0,02 | 0,61 | 1,1 | 1,01 | 1,2 | 5,1 | 1,11 |
| CONFIRMA_REP (sólo meses pseudo-REP) | 0,197 | 0,01 | 0,25 | 0,4 | 0,32 | 0,0 | 3,9 | 0,56 |
| BAYES_SIN_FRENO | 0,368 | 0,06 | 0,83 | 1,8 | 1,51 | 1,7 | 5,1 | 1,30 |
| BAYES_IGUAL (mismas celdas, pesos iguales) | 0,331 | 0,08 | 0,83 | 1,8 | 1,51 | 1,6 | 4,7 | 1,24 |
| BAYES_PI04 (prior 0,04) | 0,349 | 0,05 | 0,78 | 1,5 | 1,35 | 1,6 | 4,9 | 1,25 |
| TODAS (las 20, peso 1/20) | −0,252 | 0,90 | 1,00 | 20 | 2,02 | 9,6 | 23,6 | −1,40 |
Hay 2,02 ideas reales por ronda; BAYES opera 1,8 celdas y 1,51 son reales (precisión 84 %); CONFIRMA opera 1,1 con 1,01 reales (91 %).

## R neto por mes DESC del pseudo-forward, todos los escenarios
| escenario | BAYES | AZAR | CONFIRMA | CONFIRMA_REP | SIN_FRENO | IGUAL | PI04 | TODAS |
|---|---|---|---|---|---|---|---|---|
| NULO_REALISTA | −0,002 | −0,006 | −0,000 | −0,000 | −0,003 | −0,002 | −0,001 | −0,379 |
| NULO_NETO_CERO | −0,000 | 0,000 | −0,000 | 0,000 | −0,001 | −0,001 | −0,000 | 0,000 |
| P04 | 0,150 | −0,020 | 0,143 | 0,086 | 0,154 | 0,140 | 0,148 | −0,328 |
| P10 | 0,354 | −0,029 | 0,344 | 0,197 | 0,368 | 0,331 | 0,349 | −0,252 |
| P10_DECAE (efecto ÷ 2 en el forward) | 0,174 | −0,046 | 0,170 | 0,104 | 0,185 | 0,162 | 0,172 | −0,290 |
| P25 | 0,774 | 0,067 | 0,806 | 0,571 | 0,802 | 0,720 | 0,788 | −0,045 |

## Pregunta 2 (descriptiva, diferencias pareadas con IC 95 %)
- **Elegir** es casi todo: BAYES − AZAR +0,383 R/mes en P10 con la misma exposición.
- **Usar toda la muestra de una idea prefijada** pesa más que saltear la confirmación: CONFIRMA (prueba en toda la muestra) queda a
  0,010 de BAYES, pero CONFIRMA_REP (la confirmación sólo en REP, como la cadena vigente) queda 0,158 abajo (IC 0,149–0,167). Lo que
  pierde la cadena vigente no es la puerta estadística sino tirar 7/9 de la muestra de una hipótesis que no necesitó búsqueda.
- **Tamaño Kelly por incertidumbre** suma +0,024 (IC +0,021 a +0,027) contra pesos iguales en las mismas celdas.
- **Freno**: cuesta −0,013 R/mes en P10 (IC −0,015 a −0,011) y −0,011 en P10_DECAE, y baja el drawdown máximo (−0,05 R en P10, −0,12 en
  P10_DECAE, −0,53 en NULO_NETO_CERO). En estos mundos el efecto real no se apaga en el forward, así que cortar casi nunca ayuda en
  media; el freno es un seguro para cuando sí se apaga, que este banco no tiene (NO MEDIDO).
- **Prior 0,04 en vez de 0,10**: −0,005 R/mes en P10, menos P(pierde) (0,05 contra 0,07) y menos exposición en los nulos.
- **Sin elegir nada** (TODAS) se pierde la fricción entera: −0,38 R/mes en el nulo realista.

Diagnóstico de grilla: no aplica — no hay grilla; prior, κ, tope, ρ, freno y escenarios fijados en el pre-registro.
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (35 meses, los meses sin operaciones
cuentan 0); TODAS es la variante más frecuente y pierde por mes en todos los escenarios con π ≤ 0,25.
Lectura en dos preguntas: no aplica `decidir` — es una calibración del proceso en un banco simulado, no una serie de mercado; la pregunta 1
son T1–T3 (contadas, familia CARTERA_DEBIL) y la pregunta 2 los contrastes de arriba. Veredicto: NO_INTEGRAR (cota del nulo).

## Error de esta ronda (para la memoria activa)
La cota del nulo comparaba dos cantidades con valor esperado exactamente igual (0) en NULO_NETO_CERO sin margen ni IC: falla la mitad de
las veces sin importar la regla. Guarda para la ronda 2 y para cualquier comparación contra un nulo exacto: no inferioridad con margen y
IC, nunca «≥» en media puntual.
