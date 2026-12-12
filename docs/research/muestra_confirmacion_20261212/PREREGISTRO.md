# MUESTRA_CONFIRMACION: de dónde sacar más muestra para la confirmación, sin tocar sellados (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO — EF2 (calibración del evaluador, no de una estrategia), 10 alternativas (familia `MUESTRA_CONFIRMACION`),
escrito y committeado antes de correr. North Star sha256 (`preflight.north_star_sha256`):
16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Cambio respecto a falla previa: F-EVALUADOR-CONTROL-NULLIUS, F-EVALUADOR-CONTROL-DIAS-CERO y F-EVALUADOR-CANASTA-POOLING (NO_REPETIR,
2026-12-11) cambiaron el ESTADÍSTICO de la confirmación con la misma muestra y ninguno subió la potencia sin costo. Acá el estadístico
queda igual al de E0 (o es el e-proceso ya aprobado en el repo); lo que cambia es la MUESTRA con la que se confirma. F-GEX-DIA-TENDENCIA
coincide sólo por palabras sueltas.

Pedido: nota del coordinador del proyecto, 2026-12-12 (no son palabras de Nico): conseguir más muestra para la confirmación sin tocar
sellados; medir con el banco, sólo DESC, otra partición entre exploración y réplica, más mercados equivalentes de los datos nuevos
(PR 214), historia más larga de fuentes ya conectadas y confirmación secuencial que acumula forward (e-proceso del PR 207); decir cuál da
más detección sin subir falsos y a qué costo. Marco de Nico, 2026-12-11: «lo resuelvas autónomamente [...] siguiendo el referente del
proyecto».

## Qué se prueba
Base: el banco de PR 210 (`8a198622`), las mismas 4 familias, semillas 20261211, sólo filas DESC con
`control_nullius.cargar_tabla_desc_estricta`, y E0 (cadena estándar sin la puerta MDE, la confirmación vigente tras la ronda 2). Todas las
variantes usan la misma exploración que E0 (las 10 mejores elegibles por t) y las mismas puertas (p por signo de cada unidad mercado|fecha
con 2.000 sorteos, BH q 0,10 sobre las congeladas, ≥ 30 sesiones, ≥ 4/5 bloques, R neto > 0). Código: `edgelab/discovery/muestra_confirmacion.py`.

Diagnóstico previo (PR 213): la exploración congela la celda verdadera en el 87-90 % de los mundos a 0,10 R; la confirmación, con la
pseudo-REP de 2/9 de la DESC, confirma el 30-46 %.

| Alternativa | De dónde sale la muestra | Base pareada |
|---|---|---|
| P13 | 1/3 de los meses DESC a la réplica (E0: 2/9, la proporción 7:2 de A5) | E0 |
| P12 | 1/2 de los meses DESC a la réplica | E0 |
| M_comb | mercados nuevos equivalentes: se apartan max(2, M // 3) mercados de la familia (2, 3, 2 y 2), sorteados en cada mundo, que la exploración no ve; la congelada se confirma con su réplica más toda la historia DESC de la misma idea en los mercados nuevos | E0_exist (E0 sin esos mercados) |
| M_solo | ídem, confirmando sólo con los mercados nuevos (réplica fuera de mercado) | E0_exist |
| H_larga | 50 % más historia: la base ve sólo los 2/3 más recientes de los meses DESC; H_larga ve todos | E0_corta |
| F12, F24 | forward con una sola mirada: los últimos 24 meses DESC se apartan como forward; la congelada se confirma con su réplica más 12 o 24 meses de forward, con el p de E0 | E0_sinfwd (E0 sobre los meses anteriores) |
| S6, S12, S24 | confirmación secuencial: e-proceso mezcla de `edgelab/funnel/secuencial.py` (el que usa el PR 207) sobre la suma diaria de R neto de la congelada en su réplica y luego 6, 12 o 24 meses de forward; H0 media ≤ 0, cota declarada por celda antes de mirar (1,5 × máximo diario de \|R\| + fricción en el panel, más 0,25 R por operación del día; si se supera, no confirma); e-BH q 0,10 con el e-valor a cada horizonte; mismas puertas | E0_sinfwd |

Mundos (la verdad es la del banco: una celda descubierta es verdadera si ≥ 50 % de sus eventos están plantados):

| Diseño | Qué | Para |
|---|---|---|
| W1 | los mundos de PR 210 (efecto constante en una celda plantable) y sus nulos, mismas semillas | P, H_larga (escenario principal), F, S; en los nulos también M |
| W2 «reciente» | el efecto existe sólo en los 2/3 recientes (cambio de régimen); verdadera = ≥ 50 % de los eventos recientes de la celda | costo de H_larga |
| W3 | celda plantable de un mercado existente, con tres escenarios: «no_transfiere» (sólo esa celda), «parcial» (+ la mitad de los mercados nuevos de la idea), «transfiere» (+ todos); verdadera = ≥ 50 % de sus eventos en mercados existentes | M_comb y M_solo (principal «parcial», costo «no_transfiere») |

Nulos: 200 por mundo (neto_cero y realista) y familia. Con efecto: 0,05, 0,10, 0,15 y 0,25 R, 100 por familia, escenario y diseño.

Límites conocidos antes de correr:
- Los mercados del PR 214 (Francia, Hong Kong, Australia, cruces del yen) todavía no tienen tablas de eventos. M simula «mercados nuevos
  equivalentes» apartando mercados que ya existen: mide el valor de sumar mercados de la misma clase si la idea transfiere, no el de esos
  mercados en particular.
- El forward de F y S son meses DESC históricos, no el forward sellado: mide cuánta muestra hace falta, no qué pasará.
- P cambia la proporción 7:2 de A5, que es gobernanza (la REP real está fija). Se mide para saber cuánto vale, no se propone cambiar A5.

Prueba de humo antes de este pre-registro: 6 mundos de W1 en reversión (E0 coincide celda por celda con `cadena_tablas_sin_mde` en los
12 casos, nulos incluidos), 3 de W3 «parcial» y 3 de W2. No se usan y no cambiaron el diseño.

## Regla de decisión (fijada antes de correr)
Con las 4 familias juntas, pareado por mundo, IC 95 % por bootstrap de mundos, a 0,10 R. Una alternativa se adopta sólo si cumple las cuatro:
1. En su escenario principal, detecta más que su base (cota inferior del IC de la diferencia > 0).
2. Si tiene escenario de costo (M: «no_transfiere»; H_larga: «reciente»), ahí no pierde más de 0,02 (diferencia puntual ≥ −0,02).
3. En los dos nulos (neto_cero y realista) no sube P(algún falso) contra su base (punto ≤ 0 y cota superior ≤ +0,01).
4. Su FDR a 0,10 R no pasa la de su base en más de 0,05 en ningún escenario donde se mide.
La respuesta a «cuál da más detección sin subir falsos» es el orden, por ganancia en el escenario principal, de las que cumplen 3 y 4. Si
más de una se adopta, se informan todas con su costo (gobernanza, datos que faltan, meses de espera) y no se elige una sola: son fuentes
de muestra distintas que pueden sumarse.

## Justificación económica
Es el evaluador, no una estrategia. Si la potencia se pierde por muestra, más muestra limpia (fuera de la exploración) es la forma
directa de confirmar más ideas verdaderas sin aflojar el control de falsos. Cada fuente tiene un costo distinto: perder exploración,
depender de que la idea transfiera, usar historia vieja de otro régimen, o esperar meses de forward.

## Cómo podría refutarse
- Si ninguna alternativa detecta más que su base a 0,10 R sin subir los falsos.
- Riesgos anticipados: P quita muestra a la exploración (puede congelar peor); M pierde si la idea no transfiere; H_larga pierde si la
  ventaja es reciente; S paga la validez en todo momento con menos potencia que una sola mirada (F).

## Datos
- Sólo sesiones DESC de A5, con `control_nullius.cargar_tabla_desc_estricta` (no parsea ninguna otra fila). Ni REP real, ni HOLDOUT, ni
  EMBARGO, ni TERMINAL, ni el forward sellado.
- Tablas NO VIGENTES (K41) usadas sólo como ruido, con el signo de cada día sorteado, como en el banco.
- K68: no aplica — no lee el M1 de NT8.
- Corrida: Kaggle si hay lugar; si no, la nube de Duet (no la PC de Nico), con el código fijo en el commit de este pre-registro.

## Lecturas
Antecedentes: «muestra confirmación partición réplica mercados nuevos historia forward e-proceso secuencial» — familias parecidas: U1_6E_CONFIRMA_GBP, PROCESO_GENERADOR_VIABLE, CARRIL2_CONFIANZA; NO_REPETIR: F-EVALUADOR-CANASTA-POOLING, F-GEX-DIA-TENDENCIA; código: tools/triaje_dos_preguntas.py:20, edgelab/funnel/secuencial.py:101, edgelab/funnel/secuencial.py:59
- U1_6E_CONFIRMA_GBP, PROCESO_GENERADOR_VIABLE y CARRIL2_CONFIANZA son confirmaciones de estrategias concretas, no del evaluador.
- `edgelab/funnel/secuencial.py` se reusa tal cual (FRACCIONES y la mezcla de EProceso; un test compara el e-valor con `EProceso`).

Potencia previa: no aplica a operaciones reales; la del banco: 400 mundos con efecto por escenario (4 familias × 100) dan error estándar
≈ 0,025 en una potencia de 0,4, y 800 nulos por mundo dan ≈ 0,008 en una tasa de falsos de 0,05.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41 (tablas no vigentes sólo como ruido), K32 (pre-registro y registro
global antes de correr), §1 (reusar el banco de PR 210, el e-proceso del repo y el cargador de PR 213 tal cual).

Diagnóstico de mecanismo: no aplica — la grilla es la del banco, igual para todas las alternativas; sólo cambia la muestra de la
confirmación.

Frecuencia: no aplica — no es una estrategia que opere; la potencia se reporta por familia y diseño.

Pregunta 1: ¿gana? ¿Alguna fuente de muestra detecta más la idea plantada a 0,10 R que su base, sin subir los falsos?

Pregunta 2: ¿de dónde y a qué costo? ¿Cuánto gana cada fuente, qué pierde en su escenario de costo y qué exige (gobernanza, datos,
meses de espera)?
