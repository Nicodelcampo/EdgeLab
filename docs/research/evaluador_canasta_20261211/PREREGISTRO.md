# EVALUADOR_CANASTA: confirmar agrupando parcialmente la canasta de mercados de cada idea (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO — EF2 (calibración del evaluador, no de una estrategia), 2 protocolos nuevos (familia `EVALUADOR_CANASTA`),
escrito y committeado antes de correr. North Star sha256 (`preflight.north_star_sha256`):
16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Cambio respecto a falla previa: F-EVALUADOR-CONTROL-NULLIUS y F-EVALUADOR-CONTROL-DIAS-CERO (NO_REPETIR, mismo día) refutaron cambiar
el p de E0 por un control de entradas al azar. Acá no hay control al azar: el p sigue siendo el sorteo del signo de cada día, como E0;
lo que cambia es el estadístico, que suma información de los otros mercados de la misma idea. F-FRECUENCIA-POR-SELECCION (NO_REPETIR)
refutó ganar frecuencia transfiriendo reglas ya elegidas a otros activos: esto no elige ni transfiere reglas, mide si el evaluador
confirma mejor una idea que se prueba en varios mercados a la vez (la forma en que el generador de PR 205 arma sus hipótesis).

Pedido: nota del coordinador del proyecto, 2026-12-11 (no son palabras de Nico): la potencia es el cuello de botella (16-38 % a 0,10 R);
medir con el banco, sólo DESC, si un evaluador que agrupa la canasta de mercados de cada idea (pooling parcial entre mercados, con la
canasta por correlación de PR 205) detecta más sin subir los falsos frente a E0; misma regla de adopción; no elegir ni correr lotes de
ideas. Marco de Nico, 2026-12-11: «lo resuelvas autónomamente [...] siguiendo el referente del proyecto».

## Qué se prueba
Misma base que `docs/research/evaluador_nullius_banco_20261211/` (PR 213): banco de PR 210 (`8a198622`), mismas 4 familias, mismos
mundos y semillas (20261211), misma partición pseudo-DESC / pseudo-REP, misma exploración (las 10 mejores elegibles por t en
pseudo-DESC), sólo filas DESC con el cargador estricto. Canasta por correlación: `canasta_que_suma` de PR 205 (`b4e0ef89`).

Diagnóstico previo (exploratorio, no es una prueba del evaluador): E0 congela la celda plantada entre sus 10 en el 87-90 % de los
mundos a 0,10 R, pero confirma el 30-46 %. La potencia se pierde en la confirmación, con la pseudo-REP chica (2/9 de la DESC). Por eso
se cambia sólo la confirmación.

Una idea es (definición, ejecución, filtro); su canasta son sus celdas de corte por mercado (5 a 9 mercados según la familia). Para una
celda congelada c de un mercado (`evaluador_canasta.coeficientes`):

| Paso | Cómo |
|---|---|
| Dispersión entre mercados | τ² = max(0, var(m_b) − media(se_b²)) entre las celdas de la canasta, en pseudo-DESC |
| Media de la canasta | μ̂ = media de la canasta en pseudo-REP ponderada por 1 / (se_b² + τ²) |
| Estimación encogida | θ̂_c = w·m_c + (1 − w)·μ̂, w = τ² / (τ² + se_c²) |
| p | sorteo del signo de cada día de pseudo-REP, el mismo para todos los mercados (2.000 sorteos), pesos fijos |
| Puertas | las de E0 sin cambios, sobre la celda propia: BH q 0,10 sobre las 10, ≥ 30 sesiones, ≥ 4/5 bloques, R neto propio > 0 |

Las celdas de corte «todos» ya agrupan todos los mercados: para ellas el p es el de E0_fecha.

| Protocolo | Canasta |
|---|---|
| J | todos los mercados de la idea |
| J_corr | `canasta_que_suma` desde el mercado de la celda (suma un mercado sólo si agrega ≥ 0,2 de N efectivo), con la correlación sin centrar de las sumas diarias de R bruto por mercado en la tabla DESC real (en el banco esa correlación es la misma en todos los mundos) |
| E0_fecha (referencia, no se cuenta) | E0 con el p hecho con los mismos sorteos por día que J: J − E0_fecha aísla el agrupamiento |

Se sabe antes de correr, sin mirar ningún resultado del evaluador: con la correlación de estas tablas (mediana entre mercados 0,00 a
0,05) casi todo mercado suma N efectivo, así que `canasta_que_suma` deja todos los mercados en 3 familias y 4 de 5 en orb_v3. J_corr
sólo puede diferir de J en orb_v3. Se cuenta igual, porque es la canasta que pidió el coordinador.

Escenarios de siembra (los nulos son los mismos para los tres):

| Escenario | Dónde va el efecto |
|---|---|
| una_celda | una celda plantable, como en PR 210 (mundos idénticos al banco) |
| parcial | la idea funciona en la mitad de sus mercados (redondeando hacia arriba), sorteados, incluido el de una celda plantable elegida al azar |
| canasta | la idea funciona en todos los mercados de su canasta por correlación (favorece a J y J_corr por construcción; se informa, no decide) |

La verdad es la del banco: una celda descubierta es verdadera si ≥ 50 % de sus eventos están plantados.

Prueba de humo antes de este pre-registro: 8 mundos de reversión a 0,10 R y 8 nulos, y una corrida de 3 mundos en 2 familias para ver que
el programa termina. No se usan y no cambiaron nada del diseño salvo agregar el escenario «parcial», al ver que la canasta por
correlación incluye casi todos los mercados (lo que convierte «canasta» en sembrar la celda «todos», ya cubierto por «una_celda»).

## Regla de decisión (fijada antes de correr)
Con las 4 familias juntas, pareado por mundo, IC 95 % por bootstrap de mundos. J (y J_corr, por separado) reemplaza la confirmación de
E0 sólo si cumple las cuatro:
1. En «parcial», detecta más que E0 a 0,10 R (cota inferior del IC de la diferencia > 0).
2. En «una_celda», no pierde más de 0,02 de potencia a 0,10 R contra E0 (diferencia puntual ≥ −0,02).
3. En los dos nulos (neto_cero y realista) no sube P(algún falso) contra E0 (punto ≤ 0 y cota superior ≤ +0,01).
4. Su FDR a 0,10 R no pasa la de E0 en más de 0,05 en ningún escenario.
Si las dos cumplen, gana la de más potencia en «parcial»; si empatan, J (más simple). Si ninguna cumple, queda E0 y se documenta en qué
escenario gana o pierde el agrupamiento y cuánto (J contra E0_fecha).

## Justificación económica
Es el evaluador, no una estrategia. El generador de PR 205 propone ideas con motivo económico que se prueban en una canasta de mercados.
Si la ventaja es real en varios mercados, cada mercado solo tiene poca muestra en la REP y el corte «todos» la diluye con los mercados
donde no funciona. Encoger cada mercado hacia su canasta es la forma estándar de sumar esa información (Bayes empírico). Si funciona, el
proyecto confirma más ideas verdaderas con la misma REP.

## Cómo podría refutarse
- Si J no detecta más que E0 en «parcial» a 0,10 R, o pierde en «una_celda», o sube los falsos en alguno de los nulos.
- Riesgo anticipado: en «una_celda» el efecto vive en un solo mercado y encoger hacia la canasta lo diluye; en los nulos, encoger hacia
  una canasta que por azar salió positiva puede confirmar celdas sin ventaja.

## Datos
- Sólo sesiones DESC de A5, con `control_nullius.cargar_tabla_desc_estricta` (no parsea ninguna otra fila).
- Tablas NO VIGENTES (K41) usadas sólo como ruido, con el signo de cada día sorteado, como en el banco.
- K68: no aplica — no lee el M1 de NT8.
- Corrida: Kaggle si hay lugar; si no, la nube de Duet (no la PC de Nico), con el código fijo en el commit de este pre-registro.

## Lecturas
Antecedentes: «evaluador agrupa canasta mercados pooling parcial jerarquico banco plantado» — familias parecidas: CANASTA_AMPLIA, CANASTA_CORRELACION, CANASTA_GLOBAL_FRECUENTE; NO_REPETIR: F-GEX-DIA-TENDENCIA, F-GAUSSIAN-H4-NO-PAGA-FUERA-DE-INDICES, F-EVALUADOR-CONTROL-NULLIUS, F-FRECUENCIA-POR-SELECCION; código: edgelab/discovery/evaluador_canasta.py:1, tools/canasta_banco.py:1, edgelab/discovery/evaluador_canasta.py:89
- CANASTA_AMPLIA, CANASTA_CORRELACION y CANASTA_GLOBAL_FRECUENTE son carteras de estrategias, no evaluadores; coinciden por la palabra canasta.
- F-EVALUADOR-CONTROL-NULLIUS y F-FRECUENCIA-POR-SELECCION: respondidos arriba. F-GEX-DIA-TENDENCIA y F-GAUSSIAN-H4 coinciden por palabras sueltas.

Potencia previa: no aplica a operaciones reales; la del banco: 400 mundos con efecto por escenario (4 familias × 100) dan error estándar
≈ 0,025 en una potencia de 0,4, y 800 nulos por mundo dan ≈ 0,008 en una tasa de falsos de 0,05.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41 (tablas no vigentes sólo como ruido), K32 (pre-registro y registro
global antes de correr), §1 (reusar el banco de PR 210, la canasta de PR 205 y el código de PR 213 tal cual).

Diagnóstico de mecanismo: no aplica — la grilla es la del banco, igual para todos los protocolos; sólo cambia el estadístico de la
confirmación.

Frecuencia: no aplica — no es una estrategia que opere; la potencia se reporta por familia y escenario.

Pregunta 1: ¿gana? ¿J o J_corr detectan más la idea plantada a 0,10 R que E0 en «parcial», sin perder en «una_celda» y sin subir los falsos?

Pregunta 2: ¿de dónde? ¿Cuánto viene del agrupamiento (J contra E0_fecha) y cuánto del sorteo por día (E0_fecha contra E0)?
