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

## Siguiente paso

1. Reemplazar el error estándar de 10 grupos por uno robusto a ρ 0,8 (por ejemplo, studentizar con bootstrap por bloques circular dentro de los 50 bloques, o HAC con ventana fijada antes) y recalcular el corte operativo. Éxito: corte operativo ≤ 2,5 con falsos ≤ 5 % en los nueve nulos.
2. Recién entonces repetir la comparación con el adaptativo.
3. Calcular la potencia del oráculo de RQ5 con su n real antes de diseñar el laboratorio.
