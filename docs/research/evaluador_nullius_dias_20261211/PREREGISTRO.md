# EVALUADOR_NULLIUS_DIAS: control de Nullius centrado en cero y sorteado por días enteros (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO — EF2 (calibración del evaluador, no de una estrategia), 3 protocolos nuevos (familia `EVALUADOR_NULLIUS`),
escrito y committeado antes de correr. North Star sha256 (`preflight.north_star_sha256`):
16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Cambio respecto a falla previa: F-EVALUADOR-CONTROL-NULLIUS (NO_REPETIR, mismo día) refutó el control que compara contra entradas
sueltas al azar: confirma celdas que sólo pierden menos que su forma de operación e ignora que las operaciones de un día van juntas.
Esta variante cambia exactamente esas dos cosas, como decía el «qué cambiaría esto» de ese factor: el pool se centra en cero (la
pregunta pasa a ser «¿gana neto?») y cada corrida sortea días enteros, con tantas operaciones por día como tiene la celda.

Pedido: nota del coordinador del proyecto, 2026-12-11 (no son palabras de Nico): seguir con la variante pendiente, con su propio
pre-registro y conteo antes de correr, misma regla (se adopta sólo si mantiene la detección sin subir los falsos). Marco de Nico,
2026-12-11: «lo resuelvas autónomamente [...] siguiendo el referente del proyecto».

## Qué se prueba
Misma base que `docs/research/evaluador_nullius_banco_20261211/` (PR 213): banco de PR 210 (`8a198622`), mismas 4 familias, mismos
mundos y semillas (20261211), misma exploración (las 10 mejores elegibles por t en pseudo-DESC), sólo filas DESC con el cargador
estricto. Tres protocolos nuevos (`control_nullius.p_control_dias`):

| Protocolo | Confirmación en pseudo-REP |
|---|---|
| Z_ctrl | p contra 10.000 corridas: por cada día de la celda se sortea un día del pool de la misma forma de operación (misma ejecución, mismo corte) y dentro de ese día tantas entradas como la celda tuvo ese día; el pool se centra en cero. BH q 0,10, R neto > 0, ≥ 30 sesiones |
| Z_rec | lo mismo con la media sin el 5 % mejor, en la celda y en las corridas |
| Z | Z_ctrl más «sin el 5 % mejor > 0» y «slippage doble > 0» |

E, E0, N, N_ctrl, N_rec y E0_np se recalculan en los mismos mundos y deben repetir exactamente los números de la corrida anterior (el
sorteo de Z usa otro generador, `semilla + 13`).

## Regla de decisión (fijada antes de correr)
Con las 4 familias juntas, pareado por mundo, IC 95 % por bootstrap de mundos:
1. **Z_ctrl reemplaza a la confirmación de E0** sólo si: detecta más a 0,10 R (IC de la diferencia sobre 0), no sube P(algún falso) en el
   nulo neto_cero ni en el realista (punto ≤ 0 y cota superior ≤ +0,01) y su FDR a 0,10 R no pasa la de E0 en más de 0,05.
2. **Z_rec** se evalúa con la misma regla contra E0. Si las dos cumplen, gana la de más potencia; si empatan, Z_rec (la ronda 2 prefiere la
   recortada). Si Z_rec pierde potencia frente a Z_ctrl en 3 o más de las 4 familias, vuelve la media.
3. **Las puertas (Z contra Z_ctrl)** se suman sólo si bajan los falsos en los dos nulos sin costar más de 0,02 de potencia.
4. Si ninguna cumple, se documenta cuánto de la potencia de N_ctrl se pierde al corregir el control (Z_ctrl contra N_ctrl) y queda E0.

## Justificación económica
Es el evaluador, no una estrategia. Si el control corregido detecta más con los mismos falsos, el proyecto confirma más ventajas reales
con la misma REP; si la corrección se come toda la ganancia, la potencia extra de N era falsos disfrazados, y conviene saberlo.

## Cómo podría refutarse
- Si Z_ctrl no supera a E0 en potencia a 0,10 R, o sube P(algún falso) en alguno de los dos nulos, la variante no mejora el evaluador.
- Riesgo anticipado: el p por días se parece al p por signo de sesión de E0 (los dos respetan el día); la ganancia de potencia puede
  desaparecer casi entera.

## Datos
- Sólo sesiones DESC de A5, con `control_nullius.cargar_tabla_desc_estricta` (no parsea ninguna otra fila).
- Tablas NO VIGENTES (K41) usadas sólo como ruido, con el signo de cada día sorteado, como en el banco.
- K68: no aplica — no lee el M1 de NT8.
- Corrida: Kaggle si hay lugar; si no, la nube de Duet (no la PC de Nico), con el código fijo en el commit de este pre-registro.

## Lecturas
Antecedentes: «control centrado en cero sorteo por dias evaluador nullius banco plantado» — familias parecidas: LUXIMB_HVN, LUXIMB_HVN2, EVALUADOR_NULLIUS; NO_REPETIR: F-EVALUADOR-CONTROL-NULLIUS; código: tools/nullius_banco.py:84, edgelab/discovery/control_nullius.py:107, edgelab/discovery/control_nullius.py:134
- EVALUADOR_NULLIUS y F-EVALUADOR-CONTROL-NULLIUS son la corrida anterior (PR 213): esta es su variante corregida, declarada arriba.
- LUXIMB_HVN y LUXIMB_HVN2 coinciden por palabras sueltas; son estrategias.

Potencia previa: no aplica a operaciones reales; la del banco: 400 mundos con efecto (4 familias × 100) dan error estándar ≈ 0,025 en
una potencia de 0,4, y 800 nulos por mundo dan ≈ 0,008 en una tasa de falsos de 0,05.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41 (tablas no vigentes sólo como ruido), K32 (pre-registro y registro
global antes de correr), §1 (reusar el banco de PR 210 y el código de PR 213 tal cual).

Diagnóstico de mecanismo: no aplica — la grilla es la del banco, igual para todos los protocolos; sólo cambia la regla de confirmación.

Frecuencia: no aplica — no es una estrategia que opere; la potencia se reporta por familia.

Pregunta 1: ¿gana? ¿Z_ctrl o Z_rec detectan más la celda plantada a 0,10 R que E0, en los mismos mundos, sin subir los falsos?

Pregunta 2: ¿de dónde? ¿Cuánto de la ventaja de N_ctrl sobre E0 sobrevive al centrar en cero y sortear por días (Z_ctrl contra
N_ctrl)? Lo que no sobrevive eran falsos.
