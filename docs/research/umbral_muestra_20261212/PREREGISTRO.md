# UMBRAL_MUESTRA: ¿más meses en la réplica detectan más si se baja el q de BH hasta dejar los falsos como hoy? (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO — EF2 (calibración del evaluador, no de una estrategia), 30 pruebas (3 alternativas × 10 valores de q, familia
`MUESTRA_CONFIRMACION`), escrito y committeado antes de correr. North Star sha256 (`preflight.north_star_sha256`):
16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Cambio respecto a falla previa: MUESTRA_NULOS_20261212 (F-MUESTRA-REPLICA-MAS-MESES-NULOS, NO_REPETIR) midió que F12, P12 y F24 con
el mismo corte (BH q 0,10) suben los falsos. Acá se cambia el corte junto con la muestra: para cada alternativa se baja el q de BH
hasta que sus falsos vuelven al nivel de su base, y recién ahí se compara la detección. Eso es lo que el factor dejó como siguiente paso.

Pedido: nota del coordinador del proyecto, 2026-12-12 (no son palabras de Nico): medir el ajuste conjunto del umbral de confirmación
con la cantidad de meses, eligiendo para cada alternativa el umbral que mantiene los falsos en el nivel actual en los dos nulos, y
comparar la detección; si alguna detecta más con falsos iguales, dejar la propuesta en el PR 225. Marco de Nico, 2026-12-11: «lo
resuelvas autónomamente [...] siguiendo el referente del proyecto».

## Qué se prueba
Las armas de MUESTRA_NULOS sin cambios (`muestra_confirmacion.armas_umbral` devuelve las 10 candidatas congeladas de cada arma con su
p por signo y sus puertas; un test verifica que con q 0,10 confirma lo mismo que `armas_nulos`). El umbral que se ajusta es sólo el q
de BH; las puertas (≥ 30 sesiones, ≥ 4/5 bloques positivos, media > 0) no cambian.

| Alternativa | Base pareada (con q 0,10) |
|---|---|
| F12 (+12 meses de forward, una mirada) | E0_sinfwd |
| P12 (1/2 de los meses DESC a la réplica) | E0 |
| F24 (+24 meses de forward, una mirada) | E0_sinfwd |

Grilla de q: 0,10, 0,08, 0,06, 0,05, 0,04, 0,03, 0,02, 0,015, 0,01, 0,005. BH es anidado en q, así que bajar q nunca agrega confirmadas.

Mundos (banco de PR 210, 4 familias, sólo filas DESC con `control_nullius.cargar_tabla_desc_estricta`):
- Calibración: nulos neto_cero y realista, 1.000 por familia y nulo, semillas [20261213, 0, r].
- Verificación: nulos neto_cero y realista, 1.500 por familia y nulo, semillas [20261214, 0, r] (no se usan para elegir q).
- Potencia: realista con efecto plantado 0,10 R (400 por familia, principal) y 0,05, 0,15 y 0,25 R (100 por familia), semillas
  [20261213, efecto × 10⁴, r]. No se usan para elegir q.

Prueba de humo antes de este pre-registro: 1 familia, 2 a 1 mundos por conjunto con semillas 777 y 778 (fuera de rango), para medir el
tiempo (unos 0,3 s por mundo) y que el código corra. Sus resultados no se usan.

## Regla de decisión (fijada antes de correr)
Con las 4 familias juntas:
1. **Calibración**: el q de cada alternativa es el más alto de la grilla con P(algún falso) ≤ la de su base con q 0,10, en los dos
   nulos, en los mundos de calibración. Si ninguno lo cumple, la alternativa queda afuera.
2. **Falsos (verificación)**: con ese q fijo, en los mundos de verificación, la cota superior del IC 95 % (bootstrap pareado de
   mundos, 4.000 réplicas) de la diferencia de P(algún falso) contra la base es ≤ +0,01 en los dos nulos.
3. **Detección**: a 0,10 R, la diferencia pareada de P(detectar alguna verdadera) contra la base tiene IC 95 % con cota inferior > 0.
4. **FDR**: en cada efecto, la FDR de la alternativa no pasa la de su base en más de 0,05.

Si F12 cumple las cuatro, se deja en el PR 225 la propuesta de confirmar con 12 meses de forward de una mirada y BH con su q. Si
cumple P12, la propuesta queda escrita pero pide una enmienda al 7:2 de A5, que es gobernanza y decide Nico. Si cumple F24, se propone
con su costo de 24 meses. Si cumplen varias, se informan todas con su ganancia y su costo, y la propuesta principal es la de mayor
ganancia de detección que no pida enmienda. Si ninguna cumple, E0 sigue y el factor pasa a NO_REPETIR también con el umbral ajustado.

## Justificación económica
Es el evaluador, no una estrategia. Si una réplica más larga con un corte más exigente detecta más ideas verdaderas sin dejar pasar más
falsas, el motor confirma más con el mismo error. Si no, queda descartado el camino "más muestra" para este evaluador.

## Cómo podría refutarse
- Para dejar los falsos como hoy hace falta un q tan bajo que la detección queda igual o menor que la base.
- Riesgo anticipado: los falsos de más pueden venir de celdas con p muy chico (la exploración elige por azar celdas con señal en toda
  la historia); entonces bajar q no los saca y la calibración no encuentra q.

## Datos
- Sólo sesiones DESC de A5, con el cargador estricto (no parsea ninguna otra fila). Ni REP real, ni HOLDOUT, ni EMBARGO, ni TERMINAL,
  ni el forward sellado. Tablas NO VIGENTES (K41) sólo como ruido, con el signo de cada día sorteado, como en el banco.
- K68: no aplica — no lee el M1 de NT8.
- Corrida: la nube de Duet (no la PC de Nico). Código fijo en el commit de este pre-registro.

## Lecturas
Antecedentes: MUESTRA_CONFIRMACION_20261212 (F-MUESTRA-REPLICA-MAS-MESES), MUESTRA_NULOS_20261212 (F-MUESTRA-REPLICA-MAS-MESES-NULOS,
NO_REPETIR con el mismo corte).

Potencia previa: con 1.600 mundos a 0,10 R, el IC de una diferencia pareada de detección mide unos ±0,03; con 6.000 mundos nulos de
verificación por nulo, el de falsos mide unos ±0,007, así que una diferencia real de 0 da cota cerca de +0,007, bajo el +0,01.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), K41, K32 (pre-registro y registro global antes de correr), §1
(reusar el banco y el código de MUESTRA_NULOS tal cual).

Diagnóstico de mecanismo: no aplica — es el evaluador; no hay grilla de estrategia nueva.

Frecuencia: no aplica — no es una estrategia que opere.

Pregunta 1: ¿gana? Con el q que deja los falsos como hoy, ¿F12, P12 o F24 detectan más que su base a 0,10 R?

Pregunta 2: ¿de dónde? ¿Cuánto q hay que resignar para cada alternativa y en qué nulo y familia aprieta la calibración?
