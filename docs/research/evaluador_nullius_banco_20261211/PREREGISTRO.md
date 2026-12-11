# EVALUADOR_NULLIUS: ¿el protocolo de control de Nullius mejora la confirmación de la cadena estándar? (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO — EF2 (calibración del evaluador, no de una estrategia), 6 protocolos comparados (familia `EVALUADOR_NULLIUS`),
escrito y committeado antes de correr el banco con los protocolos nuevos. North Star sha256 (`preflight.north_star_sha256`):
16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Cambio respecto a falla previa: no es una estrategia ni una regla de NO_REPETIR: la memoria activa la cruza por palabras sueltas
(«control», «banda», «selección»). F-VWAP-BANDA3-REVERSION, F-ENTRADA-RETROCESO-SELECCION-ADVERSA y F-MOTOR-BUILDER-REP-FX son
mecanismos de entrada o un constructor de REP; acá se mide sólo la regla de confirmación del evaluador sobre mundos con la ventaja
plantada, sin elegir ninguna estrategia.

Pedido: nota del coordinador del proyecto, 2026-12-11 (no son palabras de Nico): medir con el banco de señales plantadas (PR 210, sólo
DESC) si el protocolo de control de Nullius mejora el evaluador; adoptarlo sólo si detecta más sin subir los falsos; si no, dejar
documentado por qué. Marco de Nico, 2026-12-11: «lo resuelvas autónomamente [...] siguiendo el referente del proyecto» y «mejorás el
motor/generador para que esté alineado a las necesidades del proyecto».

## Qué se prueba
El banco de PR 210 (`edgelab/discovery/banco_plantado.py`, commit `8a198622`) planta una ventaja conocida en una celda de una tabla de
eventos real y mide qué confirma cada cadena. Acá se toma la MISMA exploración (las 10 mejores elegibles por t en pseudo-DESC) y se
cambia sólo la confirmación en pseudo-REP. Seis protocolos (`edgelab/discovery/control_nullius.py`):

| Protocolo | Confirmación en pseudo-REP |
|---|---|
| E | cadena estándar vigente: p por signo de sesión, BH q 0,10, ≥ 4/5 bloques, R neto > 0, MDE80 ≤ 0,1 R, ≥ 30 sesiones |
| E0 | E sin la puerta MDE80 (la ronda 2, PR 211, la reemplaza por potencia antes de gastar la REP) |
| N | Nullius completo: p contra 10.000 corridas al azar con la misma forma de operación, BH q 0,10, R neto > 0, sin el 5 % mejor de las operaciones sigue > 0, con slippage doble sigue > 0, ≥ 30 sesiones |
| N_ctrl | sólo el control al azar de N (BH, R neto > 0, ≥ 30 sesiones) |
| N_rec | media recortada al 5 % contra el control recortado igual (la elección de la ronda 2 en `EVALUADOR_NULLIUS.md`) |
| E0_np | E0 más las dos puertas de Nullius (sin el 5 % mejor > 0 y slippage doble > 0) |

- **Control al azar con la misma forma**: la misma ejecución (los mismos stops y objetivos) y el mismo corte (el mismo mercado, o
  todos); las 10.000 corridas sortean, con reposición, tantas entradas como operaciones tiene la celda en pseudo-REP entre TODOS los
  eventos pseudo-REP de esa forma (cualquier definición y filtro). p = (1 + corridas con media ≥ la de la celda) / 10.001. Con tablas de
  eventos no hay velas para entrar a cualquier hora: el universo de entradas es el de la tabla. Se documenta como límite.
- **Slippage doble**: a cada operación se le resta una fricción más (la de la tabla, en R).
- **Mundos, efectos y réplicas**: los del banco, con la misma semilla (20261211) y el mismo orden, así que E y E0 reproducen sus
  números: nulo «neto_cero» (cada celda rinde 0 neto, peor caso de falsos) y nulo «realista» (cada celda rinde −fricción), 200 mundos
  cada uno; efectos plantados 0,05 / 0,07 / 0,10 / 0,15 / 0,25 R neto por operación, 100 mundos cada uno, en el mundo realista.
- **Familias base**: las 4 del banco: `reversion_extremos_mc`, `orb_v2_multiclase`, `externas_estructurales_a5`, `orb_v3_mecanica`.

## Regla de decisión (fijada antes de correr)
Medidas, con las 4 familias juntas y pareadas por mundo (cada mundo lo evalúan los seis protocolos; IC 95 % por bootstrap de mundos):
- **Detecta más**: potencia (detecta la celda plantada) a 0,10 R mayor, con el IC de la diferencia por encima de 0.
- **Sin subir los falsos**: P(algún falso por familia) en el nulo neto_cero y en el realista no mayor (punto) y con la cota superior del
  IC de la diferencia ≤ +0,01; y FDR a 0,10 R no más de 0,05 por encima.

Decisiones:
1. **N reemplaza la confirmación de E** sólo si cumple las dos contra E **y** contra E0. Si le gana a E pero no a E0, la mejora viene
   de sacar la puerta MDE (ya decidido por la ronda 2) y el control de Nullius no aporta: no se adopta.
2. **Cada puerta de Nullius (concentración y slippage doble) se suma como filtro** a la cadena que quede (E0_np contra E0) sólo si baja
   los falsos (punto) sin bajar la potencia a 0,10 R más de 0,02.
3. **N_rec contra N_ctrl** contesta la condición que dejó la ronda 2: si la recortada pierde potencia frente a la media en 3 o más de
   las 4 familias (a 0,10 R), vuelve la media por defecto.

## Justificación económica
No es una estrategia: es el evaluador. Una confirmación vale lo que vale su par potencia/falso (prior del zoológico del banco: con
π ≤ 0,05 una confirmación aislada de la cadena estándar tiene FDR ≥ 0,55). Nullius propone controles que no tiene la cadena (corridas al
azar con la misma salida, concentración, slippage doble). Si detectan más con los mismos falsos, el proyecto confirma más ventajas
reales con la misma REP; si no, son costo sin beneficio y conviene saberlo antes de adoptarlos.

## Cómo podría refutarse
- Si N no supera a E0 en potencia a 0,10 R o sube P(algún falso) en el nulo neto_cero, el control de Nullius no mejora el evaluador.
- Riesgo anticipado: el control sortea entradas de días distintos y no respeta que todas las operaciones de un mismo día comparten el
  signo del mercado; la celda concentra sus operaciones en menos días que el control, su media es más variable que la del control y el
  p queda chico de más (más falsos). El p por signo de sesión de la cadena estándar sí respeta esa dependencia. Si eso pasa, se ve en el
  nulo neto_cero.
- La puerta «sin el 5 % mejor > 0» castiga las celdas de objetivo amplio, donde el 5 % mejor es la ventaja (lo midió la ronda 2 en
  sintético); acá se mide en tablas reales.

## Datos
- Sólo sesiones DESC de A5. `control_nullius.cargar_tabla_desc_estricta` lee primero la columna de sesión, marca DESC con
  `edgelab.holdout.a5_bloque` y después parsea sólo esas filas (`skiprows`): ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL se parsea
  (más estricto que el cargador del banco). Verificado: `reversion_extremos_mc` da 17.382 eventos y 2.076 sesiones, como el banco.
- Las tablas figuran NO VIGENTES (K41): se usan sólo como ruido, con el signo de cada día sorteado, como en el banco. Nada se interpreta
  de ellas.
- K68: no aplica — no lee el M1 de NT8: lee tablas de eventos ya construidas y sólo como ruido.
- Corrida: Kaggle (notebook privado, CPU), código del repo en commits fijos (banco: `8a198622` de PR 210; esta rama: el commit de este
  pre-registro o el siguiente que sólo agregue el armador del notebook).

## Lecturas
Antecedentes: «control nullius corridas al azar concentracion slippage doble evaluador banco plantado» — familias parecidas: CRIPTO_BINANCE, LUXIMB_HVN, LUXIMB_HVN2; NO_REPETIR: F-VWAP-BANDA3-REVERSION; código: edgelab/discovery/control_nullius.py:86, edgelab/discovery/control_nullius.py:1, edgelab/discovery/banco_plantado.py:199; ramas abiertas: subastas_tesoro_20261211 (PR 211), forward_reversion_indices_20261211 (PR 207), transferencia_generador_20261211 (PR 205), cot_liquidez_20261211 (PR 211)
- Las familias parecidas y F-VWAP-BANDA3-REVERSION coinciden por palabras sueltas («control», «banda»): son estrategias, no evaluadores.
- Las ramas abiertas que lista no miden el evaluador. Lo que sí es antecedente directo (no es pre-registro, por eso la ficha no lo ve):
  `docs/research/generador_ronda2_20261211/EVALUADOR_NULLIUS.md` de PR 211, que midió la concentración en datos sintéticos y eligió la
  media recortada contra el control recortado. Este pre-registro la incluye como N_rec y aplica la condición que esa nota dejó.
- `docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md` (PR 210): base y números de E y E0 que esta corrida debe reproducir.

Potencia previa: no aplica a operaciones reales (no hay estrategia); la del banco: 100 mundos por efecto y familia (400 juntando
familias) dan error estándar ≈ 0,025 en una potencia de 0,3; 200 mundos nulos por mundo y familia (800 juntos) dan ≈ 0,008 en una tasa
de falsos de 0,05. Alcanza para ver diferencias de 0,05 en potencia y de 0,02 en falsos.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC; acá ni siquiera se parsean las otras filas), K41 (tablas no vigentes
sólo como ruido), K32 (pre-registro y registro global antes de correr), §1 (reutilizar el banco de PR 210 tal cual).

Diagnóstico de mecanismo: no aplica — no hay grilla de una estrategia: la grilla es la del banco (celdas corte × definición × ejecución
× filtro) y se usa igual para los seis protocolos; lo que cambia es sólo la regla de confirmación.

Frecuencia: no aplica — no es una estrategia que opere; el banco cubre celdas de 60 a miles de operaciones y se reporta la potencia por
familia (cada familia tiene otra frecuencia).

Pregunta 1: ¿gana? Para cada protocolo nuevo, ¿detecta más la celda plantada (potencia a 0,10 R) que E y que E0 en los mismos mundos?
Familia de comparación: los 4 protocolos nuevos contra E y E0 (las diferencias se leen con su IC pareado, sin BH: es una calibración).

Pregunta 2: ¿de dónde? Si un protocolo detecta más: ¿es por el control al azar (N_ctrl contra E0), por las puertas (E0_np contra E0) o
por haber sacado la puerta MDE (E0 contra E)? Y ¿a costa de qué? P(algún falso) en los dos nulos y FDR con efecto.
