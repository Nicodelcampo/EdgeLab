# MUESTRA_NULOS: ¿el forward de 12 meses y la partición 1/2 suben los falsos? Con 1.000 mundos nulos nuevos por familia (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO — EF2 (calibración del evaluador, no de una estrategia), 3 alternativas (familia `MUESTRA_CONFIRMACION`),
escrito y committeado antes de correr. North Star sha256 (`preflight.north_star_sha256`):
16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Cambio respecto a falla previa: MUESTRA_CONFIRMACION_20261212 (F-MUESTRA-REPLICA-MAS-MESES, PISTA_VIVA) midió que F12, F24 y P12
detectan más, pero con 200 nulos por familia el IC de la diferencia de falsos (±0,017) no podía quedar bajo +0,01 aunque la diferencia
real fuera cero. Acá sólo se mide esa pregunta, con 5 veces más mundos nulos y semillas que no se usaron. No se cambia ningún estadístico.

Pedido: nota del coordinador del proyecto, 2026-12-12 (no son palabras de Nico): correr ~4.000 mundos nulos con pre-registro nuevo,
priorizando el forward de 12 meses y la partición mitad a réplica; si el forward de 12 meses pasa, dejar la propuesta de cambio lista.
Marco de Nico, 2026-12-11: «lo resuelvas autónomamente [...] siguiendo el referente del proyecto».

## Qué se prueba
Base: el banco de PR 210 (en la base desde el merge del PR 205), las mismas 4 familias, sólo filas DESC con
`control_nullius.cargar_tabla_desc_estricta`, y las mismas armas de MUESTRA_CONFIRMACION sin cambios
(`muestra_confirmacion.armas_nulos`, que un test compara con `armas_w1`).

| Alternativa | Base pareada | Prioridad |
|---|---|---|
| F12 (forward de 12 meses, una sola mirada) | E0_sinfwd | 1: la única que bajó los falsos en los dos nulos |
| P12 (1/2 de los meses DESC a la réplica) | E0 | 2 |
| F24 (forward de 24 meses, una sola mirada) | E0_sinfwd | 3 |

Mundos: sólo nulos (efecto 0), «neto_cero» y «realista», 1.000 por familia y nulo (4.000 por nulo), semillas [20261212, 0, r] con r de
0 a 999 (MUESTRA_CONFIRMACION usó 20261211). Medida: P(algún falso) por mundo.

Prueba de humo antes de este pre-registro: 2 mundos neto_cero de orb_v3 y de reversión con semillas r = 900000 y 900001 (fuera del
rango), sólo para medir el tiempo (0,45 s por mundo). No se miraron sus resultados.

## Regla de decisión (fijada antes de correr)
Con las 4 familias juntas, pareado por mundo, IC 95 % por bootstrap de mundos (4.000 réplicas), sólo con estos mundos nuevos (no se
juntan con los 800 anteriores, para no elegir cuándo parar):
- Una alternativa cumple el criterio 3 de MUESTRA_CONFIRMACION si en los dos nulos la diferencia de P(algún falso) contra su base es
  ≤ 0 y la cota superior del IC es ≤ +0,01.
- F12 ya cumplió los criterios 1 (detecta más: +0,103 [+0,065, +0,143]), 2 (no tiene escenario de costo) y 4 (FDR dentro del margen).
  Si cumple el 3 acá, **se adopta**: se deja en el PR 220 la propuesta de confirmar con 12 meses de forward de una sola mirada.
- P12 y F24: si cumplen el 3, se informan como candidatas con su costo (P12 pide enmendar el 7:2 de A5, que es gobernanza; F24, 24
  meses de espera), no se adoptan acá.
- Si F12 no cumple, E0 sigue igual y F-MUESTRA-REPLICA-MAS-MESES pasa a NO_REPETIR para F12.

## Justificación económica
Es el evaluador, no una estrategia. F12 confirmaría un 10 % más de ideas verdaderas a 0,10 R a cambio de esperar 12 meses de forward
congelado, que el PR 207 ya acumula. Sólo vale si no deja pasar más falsos.

## Cómo podría refutarse
- Si F12 sube P(algún falso) en alguno de los dos nulos, o el IC no permite descartarlo.
- Riesgo anticipado: el forward suma días a la réplica sin cambiar la exploración; si los falsos de E0 vienen de celdas que la
  exploración eligió por azar, más días deberían bajarlos, no subirlos. P12 quita días a la exploración y puede subirlos.

## Datos
- Sólo sesiones DESC de A5, con `control_nullius.cargar_tabla_desc_estricta` (no parsea ninguna otra fila). Ni REP real, ni HOLDOUT,
  ni EMBARGO, ni TERMINAL, ni el forward sellado.
- Tablas NO VIGENTES (K41) usadas sólo como ruido, con el signo de cada día sorteado, como en el banco.
- K68: no aplica — no lee el M1 de NT8.
- Corrida: la nube de Duet (no la PC de Nico); las cuentas 2 y 3 de Kaggle no tienen internet hoy. Código fijo en el commit de este
  pre-registro.

## Lecturas
Antecedentes: MUESTRA_CONFIRMACION_20261212 (resultado), F-MUESTRA-REPLICA-MAS-MESES (PISTA_VIVA), F-MUESTRA-EPROCESO-CONFIRMAR
(NO_REPETIR).

Potencia previa: con 4.000 mundos nulos por nulo y tasas de falsos de 0,016 y 0,061, el IC de una diferencia pareada mide unos ±0,006
a ±0,008; una diferencia real de 0 da cota superior cerca de +0,007, bajo el +0,01 de la regla.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41, K32 (pre-registro y registro global antes de correr), §1
(reusar el banco y el código de MUESTRA_CONFIRMACION tal cual).

Diagnóstico de mecanismo: no aplica — sólo mundos nulos; no hay grilla nueva.

Frecuencia: no aplica — no es una estrategia que opere.

Pregunta 1: ¿gana? ¿F12 (y P12, F24) deja P(algún falso) igual o menor que su base en los dos nulos, con cota ≤ +0,01?

Pregunta 2: ¿de dónde? ¿En qué familia y en qué nulo aparecen los falsos de más, si aparecen?
