# V5 de componentes: potencia del oráculo primero, y selección adaptativa entre mecanismos

Estado: RESULTADO de ingeniería sintética (sin datos económicos reales, REP ni holdout). Completa la V5 de Astra, que quedó sin correr por límite de uso.

Frecuencia: no aplica (paneles artificiales de 100 bloques; no son operaciones).

Lectura en dos preguntas:
- Pregunta 1 (¿hay mejora neta sobre la base, controlando falsos?): depende del nulo.
  - Con el corte calibrado en el nulo referente (AR 0,4), el adaptativo recupera entre el 93 y el 100 % del mejor mecanismo fijo en los cuatro escenarios.
  - Con el corte operativo, calibrado en el peor de los nueve nulos V4, los falsos quedan controlados (adaptativo 4,95 %, cota 5,6 %), pero el adaptativo pierde la ventaja: el máximo sube el corte de 3,6–3,75 a 4,4.
- Pregunta 2 (placebos): los nueve nulos V4. Con el corte del referente, los nulos con persistencia alta (ρ 0,8: ar8, herencia, nivel, colas, común) dan entre 8 y 26 % de falsos en los mecanismos fijos y entre 12 y 32 % en el adaptativo. El estadístico de V5 (error por 10 grupos de 5) no aguanta ρ 0,8.

## Por qué no se corrió la V5 tal como estaba escrita

El plan V5 (`COMPONENTES_V5_PLAN.md`, worktree `astra-componentes`, sin commitear) fija como casos principales +0,05 y +0,10. Antes de comparar mecanismos calculé la potencia de un oráculo: conoce las celdas verdaderas y usa el mismo estadístico (media de la diferencia contra la base en los 50 bloques de evaluación, error por 10 grupos de 5) y el mismo fondo AR 0,4 (`nulos_v4.fondo`).

| Efecto | Una celda | Familia (4 variantes) | Las 8 celdas |
|---|---|---|---|
| +0,05 | 7 % | 8 % | 7 % |
| +0,10 | 10 % | 11 % | 11 % |
| +0,20 | 16 % | 20 % | 24 % |
| +0,30 | 25 % | 35 % | 41 % |
| +0,40 | 37 % | 50 % | 60 % |
| +0,50 | 47 % | 65 % | 75 % |

La tabla es potencia al 5 % unilateral: el corte sale de 4.000 nulos con efecto cero, así que bajo el nulo da 5 %. Ni el oráculo distingue +0,05 o +0,10 del ruido. Con esos efectos, cualquier comparación entre mecanismos mide ruido. Ésa es también la causa de las 0–2 confirmaciones de V3/V4 en 4.000 mundos. La comparación se hizo en +0,40 (oráculo de familia ≈ 50 %) y +0,60 (≈ 80 %), manteniendo +0,10 como control.

## Resultado: ningún mecanismo fijo domina

Ganancia neta verdadera por mundo, contando ceros; 4.000 mundos por fila; mismos mundos para los tres mecanismos; corte por método calibrado al 5 % en el nulo referente de la fase 0.

| Escenario, efecto +0,60 | Individual | Iguales | Contraída | Adaptativo |
|---|---|---|---|---|
| Compartida (4 variantes × 2 mercados) | 0,396 | **0,560** | 0,548 | 0,545 |
| Un mercado (4 variantes) | **0,369** | 0,132 | 0,294 | 0,366 |
| Una celda | **0,240** | 0,005 | 0,055 | 0,219 |
| Mixta (una +0,60, el resto −0,05) | **0,243** | 0,000 | 0,064 | 0,236 |

Con +0,40 el patrón es el mismo: compartida 0,149 / 0,265 / 0,257 / 0,246; un mercado 0,122 / 0,047 / 0,092 / 0,121.

**Adaptativo** = un único máximo del estadístico de los tres mecanismos. El corte se calibra sobre ese máximo en el nulo referente de la fase 0, así que elegir el mecanismo no se paga con falsos extra. Es la misma idea del detector adaptativo V2 (`detector_adaptativo.py`).

Diferencia pareada contra el individual (IC 95 %):

| Escenario | +0,40 | +0,60 |
|---|---|---|
| Compartida | +0,099 ± 0,006 | +0,154 ± 0,008 |
| Un mercado | +0,005 ± 0,003 | −0,002 ± 0,005 |
| Una celda | −0,004 ± 0,001 | −0,014 ± 0,003 |
| Mixta | −0,005 ± 0,002 | −0,017 ± 0,003 |

## Los nueve nulos V4 (corte del referente, 2,003 para el adaptativo)

Falsos en 4.000 mundos por nulo; «falso» es aceptar con nivel o incremento verdadero ≤ 0.

| Nulo | Adaptativo | Individual / iguales / contraída |
|---|---|---|
| iid | 2,0 % | 1,8 / 1,4 / 1,6 % |
| ar4 | 3,5 % | 2,8 / 2,8 / 2,9 % |
| ar8 | 12,8 % | 9,6 / 8,4 / 9,3 % |
| herencia | 32,3 % | 24,2 / 25,1 / 26,4 % |
| nivel | 31,9 % | 21,7 / 24,9 / 24,3 % |
| colas | 12,5 % | 9,8 / 8,4 / 9,3 % |
| apagada | 3,4 % | 2,7 / 2,7 / 2,7 % |
| común | 28,1 % | 19,7 / 22,7 / 22,7 % |

## Corte operativo (peor percentil 95 entre los nueve nulos, fase 0; evaluado en la fase 1)

Cortes: adaptativo 4,41; individual 3,75; iguales 3,56; contraída 3,65. El peor falso en evaluación es 4,95 % para el adaptativo (cota 5,6 %) y 5,1–5,5 % para los fijos.

| Escenario | Efecto | Adaptativo | Individual | Iguales | Contraída |
|---|---|---|---|---|---|
| Compartida | 0,60 | 0,125 | 0,063 | **0,231** | 0,203 |
| Compartida | 1,00 | 0,811 | 0,494 | **0,935** | 0,909 |
| Un mercado | 1,00 | 0,397 | 0,483 | 0,111 | **0,498** |
| Una celda | 1,00 | 0,201 | **0,359** | 0,000 | 0,103 |
| Mixta | 1,00 | 0,207 | **0,380** | 0,000 | 0,136 |

Con este corte, todo lo detectable se corre a efectos de 0,6–1,0: el control robusto se paga en potencia.

## Lectura

1. Las carteras (iguales o contraída) solo ganan cuando la ventaja está repartida. Cuando está concentrada, iguales la diluye a casi cero y la contraída pierde entre el 50 y el 80 %.
2. Con un nulo bien especificado, el adaptativo resuelve no saber dónde está la ventaja: gana mucho cuando es compartida y cede poco cuando está concentrada.
3. Con dependencia mal estimada, el corte tiene que inflarse para cubrirla. Esa inflación castiga más al máximo de tres estadísticos que a cada uno por separado, y el adaptativo deja de convenir.
4. **El cuello de botella no es el selector sino el estadístico.** Con un error estándar robusto a la persistencia (bloques más largos, HAC o bootstrap por bloques calibrado), el corte operativo volvería cerca de 2 y el adaptativo recuperaría su ventaja. Es lo primero a arreglar, antes de más arquitectura.
5. La recomendación de Astra («buscar familia antes que variante») acierta solo cuando la ventaja es compartida. Elegirla fija es apostar a ese caso.

## Limitaciones (NO MEDIDO)

- Paneles artificiales, no trayectorias de precio. Los efectos están en unidades del banco, no en R.
- Ni el oráculo llega a 50 % con +0,10 en 50 bloques. Con datos reales eso pide más bloques o menos ruido entre variantes, no otro selector. Antes de aplicar esto a RQ5 hay que calcular el oráculo con el n y la varianza reales de RQ5.
- Los scripts dependen de código de Astra sin commitear (`nulos_v4.py` 9b3c09ab…, `temporal_v4.py` 3a17168e…, `familias_v5.py` c5223dd2…, `banco_v5.py` 0b83cd04…). Mis scripts están en `runs/v5_oraculo/` (oraculo.py, v5_potente.py, v5_adaptativo.py, v5_nulos.py, v5_operativo.py) y se pasan al repo cuando Astra integre su rama.
- Antes de correr, cada lectura se probó con registros armados a mano.

## Paso 1 hecho: error estándar robusto a la persistencia

Se probaron tres reemplazos del error por 10 grupos de 5, fijados antes de mirar: grupos de 10 (5 grupos), Newey-West con rezago 4 sobre los 50 bloques, y t con corrección AR(1) (ρ estimado con corrección de sesgo de Kendall, factor √((1+ρ)/(1−ρ))). Cada uno con su propio corte operativo (peor percentil 95 de los nueve nulos en la fase 0) y evaluado en la fase 1. El `se_de` se probó antes en series iid de error conocido.

| Error estándar | Corte de los fijos | Corte del adaptativo | Peor falso del adaptativo (fase 1) |
|---|---|---|---|
| 10 grupos de 5 (original) | 3,66–3,85 | 4,51 | 4,5 % |
| 5 grupos de 10 | 3,45–3,59 | 4,53 | 4,7 % |
| Newey-West, rezago 4 | 3,93–3,98 | 4,74 | 4,4 % |
| **Corrección AR(1)** | **2,58–2,64** | **3,20** | 4,9 % |

Con la corrección AR(1), los fijos quedan en la fase 1 en su peor nulo (herencia o nivel) entre 4,9 y 5,5 %, con cota de hasta 6,1 %. En los otros siete nulos quedan por debajo de 2,4 %.

Edge neto recuperado con el corte operativo de cada error estándar:

| Escenario | Original: ind / igu / con / adapt | AR(1): ind / igu / con / adapt |
|---|---|---|
| Compartida 0,60 | 0,055 / 0,214 / 0,191 / 0,115 | 0,162 / **0,349** / 0,324 / 0,246 |
| Compartida 1,00 | 0,472 / 0,927 / 0,901 / 0,810 | 0,755 / **0,978** / 0,964 / 0,934 |
| Un mercado 1,00 | 0,468 / 0,098 / 0,471 / 0,378 | **0,758** / 0,199 / 0,650 / 0,627 |
| Una celda 1,00 | 0,338 / 0,000 / 0,100 / 0,189 | **0,596** / 0,001 / 0,179 / 0,380 |
| Mixta 1,00 | 0,337 / 0,000 / 0,123 / 0,194 | **0,609** / 0,000 / 0,214 / 0,388 |

**Lectura:**
- Corregir el error estándar sube el edge recuperado entre 6 y 194 % en todos los mecanismos, con los falsos controlados por el corte operativo. Es la mejora más grande de toda la serie V1–V5, y no cambia ningún selector.
- El criterio fijado (corte ≤ 2,5) casi se cumple (2,58–2,64): no se cumple.
- El adaptativo sigue sin convenir bajo corte operativo: su corte (3,20) queda 0,6 por encima del de los fijos.

## Paso 2 hecho: elegir el mecanismo con los bloques de entrenamiento

Pesos en los bloques 0–19, validación interna en los 25–39, refit en los 0–39, y en los 50–99 se evalúa solo el mecanismo elegido. El error es AR(1) y el corte operativo es el peor de los nueve nulos en la fase 0. Como la elección no toca los bloques de evaluación, el corte vuelve al de un solo mecanismo: 2,65, contra 3,20 del máximo conjunto. Los falsos en la fase 1 quedan en 5,1 % como peor caso (cota 5,7 %) y por debajo de 2,1 % fuera de herencia y nivel.

- **Criterio por valor** (media − ½ EE, el de Astra para elegir eje): fijado antes de mirar.
- **Criterio por t** (el mismo estadístico de la prueba final): variante decidida después de ver que el criterio por valor elegía la variante individual la mitad de las veces en la ventaja compartida. Corte 2,70, peor falso 4,1 %.

| Política (corte operativo, EE AR(1)) | Compartida 0,6 | Compartida 1,0 | Un mercado 1,0 | Una celda 1,0 | Mixta 1,0 | Media | Arrepentimiento máximo |
|---|---|---|---|---|---|---|---|
| Individual | 0,162 | 0,755 | **0,758** | **0,596** | **0,609** | **0,576** | 0,222 |
| Iguales | **0,349** | **0,978** | 0,199 | 0,001 | 0,000 | 0,305 | 0,609 |
| Contraída | 0,324 | 0,964 | 0,650 | 0,179 | 0,214 | 0,466 | 0,417 |
| Máximo conjunto | 0,246 | 0,934 | 0,627 | 0,380 | 0,388 | 0,515 | 0,222 |
| Elección por valor | 0,230 | 0,816 | 0,707 | 0,535 | 0,538 | 0,565 | 0,162 |
| Elección por t (post hoc) | 0,261 | 0,896 | 0,619 | 0,476 | 0,492 | 0,549 | **0,139** |

El arrepentimiento es lo que pierde cada política contra la mejor en cada escenario.

**Lectura:**
- Sin información previa sobre cómo se reparte la ventaja, elegir con entrenamiento es la política más segura: arrepentimiento máximo de 0,14 a 0,16, contra 0,22 o más del resto.
- Si se cree que la ventaja suele estar concentrada, la variante individual sola rinde más en promedio.
- Si se cree que está repartida, conviene combinar (contraída).
- La decisión es de prior por familia, y se fija antes de mirar resultados: una familia de mercados con la misma hipótesis (IBS en ES/NQ/YM/RTY y sectores) es candidata a combinar; un menú de filtros (RQ5, 26 filtros) es candidato a individual o a elegir con entrenamiento.

## Paso 3 hecho: potencia del oráculo en RQ5 (sin abrir nada nuevo)

Fuente: `docs/research/filtros_masivos_20261212/RESULTADO_COMBINADOS_REP.csv`. REP tiene 1.892 operaciones en 40 meses y el filtro toma el 52 %. Las tomadas dan +0,053 R/op; las descartadas, por diferencia, −0,047 R/op. El desvío por operación, deducido del Sharpe por operación, es de 1,4 a 1,6 R.

- **Oráculo** (sabe qué operaciones toma el filtro; contraste entre tomadas y descartadas): diferencia 0,10 R, error ≈ 1,5·√(1/984 + 1/908) = 0,069, t ≈ 1,46, p ≈ 0,07. Reproduce el p publicado (0,063), así que el filtro de RQ5 ya está en el borde de lo detectable con todo el REP.
- **Hacia adelante**, con unas 47 operaciones por mes y el mismo efecto: t esperado 1,645 (potencia 50 %) a los 51 meses y 2,49 (potencia 80 %) a los 116 meses, unos 10 años. `python -m edgelab potencia --t 1.46 --meses 40 --desde 2010-01` da lo mismo: «potencia baja». Según Astra, el HOLDOUT de RQ5 ya tuvo una apertura y no cuenta.

**Consecuencia para el laboratorio:** RQ5 no puede dar evidencia confirmatoria en un plazo útil. Sirve para ingeniería (ver si el motor recupera lo que ya se vio), no para confirmar. El primer laboratorio con valor confirmatorio es la familia IBS:
- la misma hipótesis en varios mercados multiplica el n;
- y es el caso en que combinar gana (ventaja compartida).

## Paso 4 hecho: potencia del oráculo en la familia IBS (sin abrir nada nuevo)

Fuente: `docs/research/ibs_lente_direccional_20261217/RESULTADO.json`, entrada RETROCESO_025U.
- DESC: t mensual 3,06 en 141 meses (4,5 operaciones por mes, 0,23 R neto por operación).
- REP: t 1,46 en 42 meses.

El oráculo usa el t esperado = t DESC · √(meses / 141) · √(N efectivo de mercados), con prueba unilateral al 5 %. «Mitad» es la potencia si el efecto real es la mitad del medido en DESC.

| Meses | 1 mercado | N efectivo 2 | N efectivo 2,5 | N efectivo 4 |
|---|---|---|---|---|
| 42 (REP) | 51 % (mitad 21 %) | 76 % (32 %) | 84 % (37 %) | 95 % (51 %) |
| 51 | 58 % (23 %) | 83 % (37 %) | 90 % (42 %) | 98 % (58 %) |
| 85 | 77 % (32 %) | 96 % (51 %) | 98 % (59 %) | 100 % (77 %) |

**Lectura:**
- Un solo mercado está en el borde: 51 % de potencia en REP. El t observado en REP (1,46) queda cerca del esperado (1,67), así que el REP de ES no contradice a DESC; solo no alcanza.
- La misma hipótesis en varios mercados poco correlacionados es lo que hace confirmable la familia. Con N efectivo de 2,5 (el núcleo 3P midió 2,71 entre familias distintas), la potencia pasa a 84–90 %.
- Si el efecto real es la mitad, no alcanza ni con 4 mercados en 42 meses. El laboratorio tiene que mirar los dos casos.
- Esto une el banco sintético con el dato real: en IBS la ventaja es, por hipótesis, compartida entre mercados. En el banco V5, ese es el caso en que combinar (iguales o contraída) gana, con el doble del edge recuperado frente a la variante individual (0,35 contra 0,16 con efecto 0,6).

**Contraste con datos reales ya publicados** (`docs/research/ibs_global_sectores_20261214/RESULTADO.md`; no se abrió nada nuevo). La misma regla IBS congelada, combinada con pesos iguales:
- **11 ETFs sectoriales y globales:** DESC t mensual 3,44 en 147 meses, Sharpe 0,98, 11 de 11 activos positivos. REP: Sharpe 0,90, p 0,033. Confirmó. Es el caso «compartida» del banco: el efecto está en todos los activos y combinar lo hace detectable.
- **6 índices internacionales en M1:** DESC Sharpe −0,17, 4 de 6 activos positivos. Francia y Reino Unido dan −0,10 y −0,07 R por operación, y diluyen a los positivos. Es el caso «concentrado o mixto» del banco: combinar con pesos iguales mata la señal (en el banco, iguales recupera 0,00 en «mixta»).
- **Conclusión:** el banco predijo bien el patrón real. Combinar no es una política universal: sirve cuando la ventaja es compartida y destruye cuando no. Por eso la elección con entrenamiento (o la contraída, que da peso cero a los activos sin señal) es la política segura cuando no se sabe de antemano.

**Pendiente antes del laboratorio IBS:** el N efectivo real entre mercados de IBS (YM, RTY, NQ, ES y los 11 sectores) se mide sobre DESC con la correlación de los retornos mensuales de la regla. No abre REP ni HOLDOUT. Si da N efectivo ≥ 2, el laboratorio se pre-registra con política «contraída» fijada por prior.

## Paso 5 hecho: N efectivo real de IBS en DESC y políticas del motor sobre IBS real

Scripts en `E:/EdgeLab-rev1206/runs/ibs_neff/` (fuera del repo; esa copia tiene los datos).
- `neff.py`: reutiliza las funciones de `tools/evaluar_ibs_global_sectores_20261214.py`; solo bloques DESC, sin la serie sellada de cripto.
- `politicas.py`: probado antes con series armadas a mano.

Regla: IBS ≤ 0,20. Índices de EE. UU. del cierre de hoy al de mañana; ETFs hasta IBS > 0,50; series mensuales en R neto.

| Universo | Activos | Meses DESC | Correlación media | N efectivo (varianza) | t canasta | t individuales |
|---|---|---|---|---|---|---|
| Índices EE. UU. | 4 | 139 | 0,37 | 1,89 | 2,90 | ES 2,46 · YM 2,25 · NQ 2,61 · RTY 0,93 |
| 11 ETFs | 11 | 146 | 0,34 | 2,47 | 3,44 | 1,1–3,3 |
| Los 15 juntos | 15 | 144 | 0,33 | 2,70 | 3,59 | — |

- ES con YM correlacionan 0,69 y ES con NQ 0,60; RTY queda casi independiente (0,11–0,28) pero tiene poca señal propia.
- El N efectivo real de la familia (1,9–2,7) coincide con el supuesto del paso 4. La potencia con 42 meses sería del 76–84 %.

**Pero la familia IBS ya no tiene datos sin abrir.** Los 11 ETFs se leyeron en REP (Sharpe 0,90, p 0,033) y en HOLDOUT A5 (apertura A6-2: Sharpe 1,44, 11 de 11 activos positivos). Solo queda el forward. IBS no puede ser el laboratorio confirmatorio del motor: es un caso real con respuesta conocida.

**Políticas del motor sobre IBS real, solo DESC** (entrenamiento en el primer 60 % de los meses DESC, evaluación en el último 40 %, t con corrección AR(1)):

| Universo | Meses entrenamiento / evaluación | Individual | Iguales | Contraída | Elección con entrenamiento |
|---|---|---|---|---|---|
| Índices EE. UU. | 37 / 26 | **1,56** (NQ) | 0,92 | 0,90 | iguales → 0,92 |
| 11 ETFs | 86 / 58 | 0,39 (EEM) | **0,47** | 0,43 | iguales → 0,47 |
| 6 internacionales | 43 / 30 | **−0,49** (Japón) | −1,19 | −1,40 | contraída → −1,40 |
| Los 21 juntos (desde 2017-07) | 37 / 26 | **0,51** (XLK) | −0,12 | 0,08 | contraída → 0,08 |

**Lectura:**
- Con tramos de evaluación de 26–58 meses, el error del t es ±1, y las diferencias entre políticas (≤ 1,3) quedan dentro del ruido. Este caso real **no distingue** entre políticas: el oráculo de la comparación de políticas sobre IBS real también está bajo el 50 %.
- La porción reciente de DESC de los 11 ETFs rinde mucho menos que su total (t 0,47 en 58 meses, contra 2,2 esperado). Es ruido o régimen: el HOLDOUT, intercalado y que también incluye años recientes, dio Sharpe 1,44.
- En los 6 internacionales, la contraída no protegió: con 43 meses de entrenamiento los pesos son demasiado ruidosos para dar peso cero a los mercados sin señal. Es una advertencia para el banco: en V5 la contraída se estima con 40 bloques, pero de ruido mucho más limpio que el real.

**Consecuencia:** la elección de política tiene que salir del banco sintético más un prior por familia. Los datos reales disponibles no alcanzan para elegirla. El laboratorio confirmatorio del motor tiene que ser otra familia, intradía para props, con REP y HOLDOUT sin abrir y potencia del oráculo ≥ 50 % calculada antes.

## Paso 6 hecho: qué tiene que lograr el motor para que lo hallado sea confirmable con los n reales

Bajo A5/A6, cada familia nueva pre-registrada tiene su propia apertura única de REP y de HOLDOUT. Lo que limita no son los datos disponibles sino la potencia. Con la partición A5 desde 2010 (116 meses DESC, 34 REP, 51 HOLDOUT), `python -m edgelab potencia`:

| t verdadero en DESC (116 meses) | Sharpe anual implícito | Potencia REP | Potencia HOLDOUT | Potencia REP+HOLDOUT |
|---|---|---|---|---|
| 2,0 | ≈ 0,64 | 42 % | 52 % | 67 % |
| 3,0 | ≈ 0,96 | 63 % | 76 % | 90 % |
| 4,0 | ≈ 1,29 | 81 % | 92 % | 98 % |

Sharpe anual mínimo detectable al 80 %: 1,26 en REP, 1,03 en HOLDOUT, 0,80 en los dos.

**Especificación del motor derivada de esto:**
1. Lo que el motor encuentre solo sirve si su **Sharpe verdadero** (no el estimado en DESC) es ≥ ≈ 1,0 anual. Por debajo, ni REP ni HOLDOUT lo confirman con potencia útil.
2. El ganador de una búsqueda llega a REP con el Sharpe inflado por la selección. El banco sintético tiene que medir, para la política de selección del motor, la relación entre el Sharpe verdadero y el estimado en sus ganadores, además de los falsos. En las lecturas únicas de reglas pre-registradas, la caída fue chica: IBS 11 ETFs DESC 0,98 → REP 0,90 → HOLDOUT 1,44; IBS retroceso t 3,06 → REP 1,46 contra 1,67 esperado. En una búsqueda del motor sobre cientos de variantes, esa caída va a ser mayor, y es justo lo que el banco puede medir y lo real no.
3. **Criterio de éxito en sintético**, a fijar antes de correr: en mundos con una ventaja verdadera de Sharpe 1,0 y 116 meses de DESC, el motor la encuentra con potencia ≥ 80 %, los falsos en los nueve nulos quedan ≤ 5 %, y el Sharpe verdadero medio de lo que el motor nomina es ≥ 0,8 del estimado. Si el motor cumple eso, una nominación suya merece gastar la apertura de REP+HOLDOUT de una familia nueva. Si no, no.
4. La familia confirmatoria tiene que ser intradía para props con ≥ 4 operaciones por mes, y nueva: un relabel de algo ya mirado no tiene REP limpio. La amenaza no es la falta de datos sino la contaminación por estudios anteriores al A5 que miraron 2020–2026 completo. Por eso la familia tiene que salir del motor y no del catálogo de pistas viejas.

## Paso 7 hecho: retención en el banco V5

Retención = incremento verdadero ÷ incremento estimado en evaluación, promediado sobre lo que la política acepta. Corte operativo y EE AR(1); 4.000 mundos por escenario. `runs/v5_oraculo/v5_retencion.py` se probó antes con mundos sin ruido (retención 1).

| Escenario | Individual | Iguales | Contraída | Elección con entrenamiento |
|---|---|---|---|---|
| Compartida 0,6 | 28 % · **0,63** | 59 % · 0,86 | 55 % · 0,83 | 39 % · **0,74** |
| Compartida 1,0 | 75 % · 0,85 | 98 % · 1,00 | 97 % · 0,98 | 83 % · 0,91 |
| Un mercado 1,0 | 75 % · 0,84 | 41 % · **0,77** | 76 % · 0,90 | 73 % · 0,85 |
| Una celda 1,0 | 60 % · 0,88 | 1 % · **0,23** | 23 % · 0,81 | 52 % · 0,87 |
| Mixta 1,0 | 61 % · 0,88 | 0,5 % · **0,15** | 26 % · 0,83 | 54 % · 0,88 |

Cada celda es «acepta · retención». En negrita, las retenciones por debajo de 0,8.

**Lectura:**
- La **contraída** es la única política con retención ≥ 0,8 en los cinco escenarios: lo que nomina vale lo que dice valer. Su costo es que acepta poco cuando la ventaja está concentrada (23–26 %).
- **Iguales** acepta casi nada cuando la ventaja está concentrada, y lo poco que acepta es ilusión (retención 0,15–0,23).
- La **variante individual** sobreestima cuando la ventaja es compartida y débil (0,63): elige la variante con más ruido a favor.
- La **elección con entrenamiento** queda en 0,74–0,91. Falla el 0,8 solo en compartida débil.
- **Recomendación:** para nominar a REP+HOLDOUT, la política es contraída (cumple el criterio del paso 6 en retención y falsos). Para explorar, la elección con entrenamiento (más potencia en ventajas concentradas). Las nominaciones que salgan por la elección y no por la contraída se descuentan a 0,75 antes de calcular la potencia.

## Paso 8 hecho: banco V5 a escala real

Diseño: un bloque es un mes.
- **Descubrimiento:** 115 bloques (análogo de DESC).
- **Confirmación:** 85 bloques independientes (análogo de REP+HOLDOUT), una sola prueba con t > 1,645.
- **Ventaja:** una celda (o varias, según el escenario) con Sharpe anual verdadero S sobre la base; incremento = S·√2/√12 en el fondo V5.
- **Scripts** en `runs/v5_oraculo/`: `v5_escala_real.py`, `v5_escala_oraculo.py`, `v5_escala_real2.py` y `v5_doble.py`. Cada uno se probó antes con registros ficticios o mundos sin ruido.

**1. El fondo V5 con ρ 0,4 no se parece a lo real a escala mensual.** Autocorrelación mensual real de las 21 series IBS en DESC: media −0,05, mediana −0,06, error ±0,13. Con ρ 0,4, «Sharpe 1,0» vale en la práctica Sharpe 0,65, y ni el oráculo pasa del 11 % de nominar y confirmar. Se recalibró con ρ 0 y nulo de estrés ρ 0,2.

**2. Techo del oráculo** (conoce la celda; ρ 0; S 1,0):

| Cómo nomina | Nomina | Confirma (85 meses) | Ambas |
|---|---|---|---|
| Solo con los últimos 45 meses de DESC | 55 % | 81 % | 44 % |
| Con todo DESC | 92 % | 81 % | 74 % |

Con S 0,5: 5 % y 12 %. Una ventaja de Sharpe 0,5 no es confirmable ni para el oráculo: el piso de Sharpe ~1,0 del paso 6 queda confirmado.

**3. Nominar con todo DESC y un corte calibrado para la búsqueda** (percentil 95 del estadístico de la política en los nulos ρ 0 y 0,2; cortes: individual 2,36, contraída 2,05, iguales 1,66) le gana a nominar con una porción limpia de validación. En una celda, «ambas» pasa de 0,39 a 0,58. La elección con entrenamiento, dentro de la muestra, coincide siempre con la individual: no aporta.

**4. Política doble:** nomina la contraída o la individual según cuál supere su corte con más margen; el corte de margen (0,151) se calibró en los nulos por haber dos intentos.

S 1,0, ρ 0 («nomina · ambas · retención»):

| Escenario | Individual | Contraída | Iguales | **Doble** | Oráculo «ambas» |
|---|---|---|---|---|---|
| Una celda | 0,72 · 0,58 · 0,87 | 0,61 · 0,30 · 0,75 | 0,11 · 0,01 · 0,24 | **0,73 · 0,57 · 0,85** | 0,74 |
| Un mercado | 0,94 · 0,77 · 0,79 | 0,96 · 0,84 · 0,87 | 0,75 · 0,48 · 0,85 | **0,96 · 0,83 · 0,85** | — |
| Compartida | 0,99 · 0,79 · 0,73 | 1,00 · 0,97 · 0,94 | 1,00 · 0,99 · 1,00 | **1,00 · 0,97 · 0,92** | — |
| Mixta | 0,72 · 0,59 · 0,88 | 0,70 · 0,42 · 0,81 | 0,03 · 0,00 · 0,02 | **0,74 · 0,56 · 0,86** | — |

- Falsos (nominar y confirmar sin ventaja verdadera): 0,05–0,13 % en los nulos ρ 0 y 0,2, para todas las políticas. Con dos etapas independientes, el 5 % de cada una se multiplica.
- Con S 0,5, la doble confirma 4–34 %: no alcanza.

**Lectura:**
- La política doble es la única que retiene ≥ 0,8 (0,85–0,92) en los cuatro escenarios y llega al 77 % del techo del oráculo en la ventaja concentrada (0,57 contra 0,74). En la compartida confirma el 97 %.
- El criterio del paso 6 («potencia ≥ 80 % de nominar y confirmar») era imposible para una ventaja concentrada de Sharpe 1,0: el oráculo tiene 74 %. **Criterio corregido:** ≥ 75 % del techo del oráculo, retención ≥ 0,8, falsos ≤ 5 %. La política doble lo cumple a S 1,0 en los cuatro escenarios.
- **Implicación práctica:** si el motor, con política doble, nomina algo en DESC, la apertura única de REP+HOLDOUT de esa familia lo confirma con 56–97 % de probabilidad cuando la ventaja verdadera es de Sharpe 1,0, y casi nunca confirma ruido.

**Límites:** fondo gaussiano V5 con ρ 0, sin colas gruesas ni cambio de régimen (el nulo «colas» de V4 no se corrió a esta escala); menú de 2 mercados × 8 variantes, más chico que una búsqueda real; Sharpe definido por celda.

## Paso 9 hecho: estrés de la política doble a escala real

Scripts: `runs/v5_oraculo/v5_estres.py` y `v5_vigencia.py`, probados antes con registros ficticios. 2.000 mundos por celda; S 1,0; el corte de margen se recalibra en el nulo de cada condición (fase aparte).
- **Colas:** escala mensual común con t de 5 grados de libertad.
- **Régimen:** la ventaja nace o muere en el mes 58 de los 115 de DESC.
- **Búsqueda grande (F 8):** 8 familias de 2×8 (128 celdas) por mundo, con la ventaja solo en una; el motor toma el máximo margen entre familias.

Cada celda dice «nomina · confirma · retención».

| Condición | Una celda | Compartida | Una celda que nace | Una celda que muere | Compartida que muere |
|---|---|---|---|---|---|
| Gaussiano, F 1 | 0,75 · 0,56 · 0,86 | 1,00 · 0,97 · 0,91 | 0,19 · 0,12 · 0,82 | 0,18 · 0,006 · — | 0,65 · 0,018 · — |
| Colas, F 1 | 0,74 · 0,57 · 0,86 | 1,00 · 0,97 · 0,92 | 0,17 · 0,09 · 0,81 | 0,17 · 0,003 · — | 0,65 · 0,018 · — |
| Gaussiano, F 8 | 0,45 · 0,34 · **0,75** | 0,98 · 0,95 · 0,91 | 0,08 · 0,02 · 0,39 | 0,08 · 0,002 · — | 0,31 · 0,006 · — |
| Colas, F 8 | 0,48 · 0,35 · **0,77** | 0,98 · 0,93 · 0,91 | 0,07 · 0,03 · 0,50 | 0,08 · 0,004 · — | 0,33 · 0,009 · — |

- Falsos (nominar y confirmar sin ventaja vigente): ≤ 0,1 % en los nulos y ≤ 1,8 % en las ventajas que mueren.
- Con F 8 y el corte calibrado para una sola familia, el 32 % de los nulos se nominaría (contra 5 %). Recalibrado, el corte pasa de 0,15 a 0,80–0,84.

**Lectura:**
1. **Las colas gruesas no cambian nada** a escala mensual: el corte calibrado y el t con EE AR(1) las absorben.
2. **El corte tiene que calibrarse para el tamaño real de la búsqueda.** Es obligatorio: sin eso, los nominados son un tercio ruido. La confirmación igual los frena (falsos 0,9 %), pero se gastan aperturas.
3. **Una búsqueda grande cuesta potencia en la ventaja concentrada:** con 128 celdas confirma 0,34–0,35 (61 % del caso de una familia) y la retención cae a 0,75–0,77, debajo del 0,8 del criterio. La compartida casi no lo sufre (0,93–0,95). Cuanto más chico y mejor motivado el menú, más se encuentra.
4. **Régimen:**
   - Una ventaja que nace a mitad de DESC rara vez se encuentra (9–12 % con F 1).
   - Una ventaja que muere se nomina seguido (compartida 65 %), pero casi nunca se confirma (≤ 1,8 %). La plata queda protegida; lo que se pierde es la apertura única de la familia.
5. **Filtro de vigencia** (nominar solo si los últimos 40 meses de DESC dan t > 0): baja la nominación de la compartida muerta de 63 % a 52 % sin costo en las ventajas vivas (una celda 0,569 → 0,562). Ayuda poco: bajo un efecto muerto, t > 0 ocurre la mitad de las veces por azar.

## Paso 10 hecho: vigencia estricta y canal reciente

Script: `runs/v5_oraculo/v5_reciente.py`, probado antes con registros ficticios. F 1, gaussiano, S 1,0, 2.000 mundos; cortes calibrados en un nulo de fase aparte.
- **Completo:** la política doble del paso 8.
- **Vigencia t > 1:** además del corte, t > 1 en los últimos 40 meses de DESC; el corte se recalibra con el filtro.
- **Solo reciente:** la política doble con pesos y estadístico en DESC[60:115]. Su corte quedó mal calibrado (nulo 7,7 %): es solo referencia.
- **Dos canales:** el máximo margen entre el canal completo y el reciente, con el corte conjunto recalibrado.

Cada celda dice «nomina · confirma · retención».

| Escenario | Completo | Vigencia t > 1 | Dos canales |
|---|---|---|---|
| Nulo | 0,047 · 0,002 | 0,048 · 0,002 | 0,058 · 0,003 |
| Una celda estable | 0,72 · **0,55** · 0,85 | 0,66 · 0,51 · 0,85 | 0,65 · 0,49 · 0,77 |
| Compartida estable | 1,00 · **0,97** · 0,92 | 0,97 · 0,94 · 0,91 | 1,00 · 0,96 · 0,89 |
| Una celda que nace | 0,15 · 0,09 | 0,18 · 0,11 | 0,34 · **0,23** |
| Compartida que nace | 0,61 · 0,56 | 0,66 · 0,60 | 0,92 · **0,88** |
| Una celda que muere | 0,15 · 0,006 | 0,10 · 0,003 | 0,11 · 0,004 |
| Compartida que muere | 0,63 · 0,017 | **0,25** · 0,007 | 0,49 · 0,012 |

**Lectura:**
- **Vigencia t > 1** cuesta poco en ventajas estables (−5 a −8 % relativo de confirmación) y baja a menos de la mitad las nominaciones de ventajas muertas (63 → 25 % en la compartida). Protege la apertura única de la familia: **es la opción por defecto recomendada.**
- **Dos canales** multiplica la confirmación de ventajas que nacen (una celda 0,09 → 0,23; compartida 0,56 → 0,88). A cambio, pierde 11 % en la concentrada estable, con retención 0,77, y sigue nominando ventajas muertas. Conviene solo cuando la familia declara de antemano un motivo de cambio reciente (la regla «canal reciente declarado»), no como política general.
- No se probó combinar dos canales con vigencia t > 1: queda para la próxima tanda.

## Política recomendada para el motor (resumen de los pasos 1–10)

1. Fondo sintético con ρ mensual ≈ 0 (medido en IBS real) y estrés ρ 0,2; las colas no importan a escala mensual.
2. Error estándar con corrección AR(1).
3. Nominar con todo DESC; el corte se calibra en los nulos para el tamaño real de la búsqueda.
4. Política doble: la contraída o la mejor individual, según el margen sobre su corte.
5. Filtro de vigencia: t > 1 en los últimos 40 meses de DESC.
6. Canal reciente solo si la familia lo declara antes.
7. Menú chico y motivado: con 128 celdas, la ventaja concentrada pasa de 0,55 a 0,34 de confirmación.
8. Solo se busca lo que puede tener Sharpe verdadero ≥ 1,0. Criterio del banco: ≥ 75 % del techo del oráculo, retención ≥ 0,8, falsos ≤ 5 %.

## Paso 11 hecho: primera aplicación real del motor

**Elección de la familia.** El inventario (`python -m edgelab buscar`) mostró que lo intradía de índices de EE. UU. está explorado:
- momentum de la última media hora, impulso del dato de las 08:30, inventarios de gas y builder intradía: NO_REPETIR;
- banda de ruido (RQ5), SOM y Franklin: con REP gastado.

La única señal intradía apta para props con DESC y REP del mismo signo es el IBS cobrado en la sesión regular siguiente, sin potencia por falta de amplitud. Se eligió llevarla a 6 índices internacionales (CFD de Dukascopy, sesión local), con REP limpio, y que la política doble resolviera el menú (6 mercados × 2 umbrales).

**Resultado** (`docs/research/ibs_rth_intl_motor_20261219/RESULTADO.md`): NO_NOMINA.
- La mejor celda (Australia, IBS < 0,20) da t 1,72 contra un corte calibrado en 200 placebos de 2,07.
- 9 de 12 celdas tienen neto negativo, y la contraída queda sin pesos positivos.
- No se armó ni se leyó REP: la apertura de la familia queda intacta.

El código de la política quedó en `edgelab/discovery/politica_motor.py` (con tests) para las próximas familias.

**Lectura:** el motor hizo lo que debía: decidir en DESC sin gastar la única lectura de REP. La amplitud solo da potencia cuando el mecanismo es compartido, y acá no lo es. El IBS de sesión siguiente es propio de EE. UU.

## Paso 12: ¿seguir con el banco sintético y el motor? No.

**Qué rinde mejorar el motor.** Con una ventaja verdadera de Sharpe 1,0, la política doble ya llega a 0,57 de nominar y confirmar en la ventaja concentrada (techo del oráculo 0,74) y a 0,97 en la compartida. El máximo que puede sumar un motor perfecto es +0,17 en el caso concentrado y ≈ 0 en el compartido, y solo cuando la ventaja existe. Con una tasa base de ventajas verdaderas baja, la ganancia esperada por familia es de un par de puntos.

**Qué rinde mejorar el banco.** Los estreses que podían cambiar la política (persistencia, colas, régimen, tamaño de menú) ya se corrieron. Las colas no cambian nada. La persistencia se resolvió midiendo la real. El régimen y el tamaño de menú cambiaron reglas concretas (vigencia, corte por tamaño), que ya están en `politica_motor`. No queda un estrés pendiente con capacidad de dar vuelta la recomendación.

**Qué limita de verdad: la oferta de hipótesis.**
- `F-CONTRACCION-EMPIRICA-EMBUDO` (1.704 pistas de 135 campañas): lo elegido en una criba no conserva nada en su réplica (pendiente −0,26). No contradice al banco: el banco también da retención 0 cuando no hay ventaja. Lo que dice es que la tasa base de ventajas verdaderas entre lo que se prueba es muy baja.
- Lecturas únicas de REP en formato `regla_fija`: 2 REPLICA, 4 NO_REPLICA, 5 SIN_POTENCIA. Las confirmaciones reales del repo (IBS en 11 ETFs, TEMPORADA, CRIPTO_COMBO, canasta de primas) son todas de mecanismos compartidos entre muchos activos, a escala diaria o swing.
- Lo intradía de índices de EE. UU. está agotado (paso 11), y su traslado a índices internacionales no nominó.

**Conclusión:** el banco y el motor quedan como herramienta terminada, salvo la auditoría de Astra y el mantenimiento. El esfuerzo pasa a conseguir hipótesis con **mecanismo compartido entre muchos activos** y datos sin abrir.

## Siguiente paso: oferta de hipótesis con amplitud

**Corrección (2026-12-19, misma sesión):** las candidatas 1 y 2 ya estaban medidas y no lo verifiqué antes de proponerlas.
- **Funding:** carry y reversión por shock son NO_REPETIR (`F-CRIPTO-FUNDING-CARRY-PIT`), y el funding por hora intradía también (`F-CRIPTO-INTRADIA-SIN-BRUTO`).
- **Tendencia cripto:** la familia CRIPTO_BINANCE ya tiene una apertura de HOLDOUT registrada.

La descarga de funding que Nico autorizó se detuvo a medias: el repo ya obtiene esos datos con `tools/cripto_pit_v2.py`. Queda en `E:/EdgeLab-rev1206/data/crypto_binance_funding` (fuera del repo, sin registrar). La lista original queda abajo solo como registro.

Candidatas (desactualizadas), en orden:
1. **Cripto con universo punto en el tiempo** (221 perpetuos USDT en `data/crypto_binance_pit_4h`, cuenta `cripto_prop`). La pista `F-CRIPTO-TENDENCIA-DECORRELACIONADA` pide un pre-registro con universo PIT de 20–30 perpetuos, costos ×2 y plan de potencia. La amplitud es la mayor del repo, y el menú se resuelve con `politica_motor`. Antes de abrir nada hay que medir la correlación con CRIPTO_COMBO, para no contar dos veces la misma apuesta.
2. **Efecto de la hora de funding en perpetuos** (00/08/16 UTC): mecanismo compartido entre todas las monedas, pero las tasas de funding no están en los datos locales. Requiere una descarga: decisión de Nico.
3. **Carril 2 en 8 índices extranjeros 1990–2026** (`F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO`): ya medido, con tamaño en baja. Solo como pata de canasta, no como laboratorio.
