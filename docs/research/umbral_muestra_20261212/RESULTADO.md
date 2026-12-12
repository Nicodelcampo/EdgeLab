# UMBRAL_MUESTRA: con BH q 0,08, F12, P12 y F24 detectan más que hoy sin dejar pasar más falsos (resultado, 2026-12-12)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`30` pruebas, familia `MUESTRA_CONFIRMACION`, registro
global `UMBRAL_MUESTRA_20261212`, commit `6bd34379` antes de correr, registro `e9b3dc45`). Código fijo en `6bd34379`. Corrida: 22.800
mundos del banco de PR 210 (calibración 8.000, verificación 12.000, potencia 2.800), 2.609 s de reloj en 4 núcleos de la nube de Duet.
Sólo filas DESC.

## Lo que importa
Las tres alternativas pasan las cuatro partes de la regla con el mismo q: **0,08**, el más alto de la grilla que deja sus falsos en
el nivel de su base con q 0,10 en los dos nulos (mundos de calibración). Con ese q fijo, en mundos nuevos:

| Alternativa | Base (q 0,10) | Detecta a 0,10 R: alt / base | Diferencia [IC 95 %] | Falsos neto cero: dif [IC] | Falsos realista: dif [IC] | FDR a 0,10 R: alt / base |
|---|---|---|---|---|---|---|
| F12 (+12 meses de forward) | E0_sinfwd | 0,424 / 0,340 | +0,084 [+0,068, +0,103] | −0,011 [−0,018, −0,004] | −0,003 [−0,007, +0,001] | 0,008 / 0,008 |
| P12 (1/2 de los meses a réplica) | E0 | 0,511 / 0,389 | +0,121 [+0,101, +0,142] | −0,006 [−0,014, +0,002] | −0,002 [−0,007, +0,002] | 0,010 / 0,012 |
| F24 (+24 meses de forward) | E0_sinfwd | 0,482 / 0,340 | **+0,142** [+0,122, +0,163] | −0,010 [−0,017, −0,002] | +0,001 [−0,003, +0,006] | 0,011 / 0,008 |

Falsos: P(algún falso) por mundo, 6.000 mundos de verificación por nulo, que no se usaron para elegir q. Detección: 1.600 mundos con
efecto plantado de 0,10 R. A 0,05, 0,15 y 0,25 R la ganancia también es positiva con IC sobre cero en las tres (F12 +0,035 a +0,09,
P12 +0,038 a +0,11, F24 +0,07 a +0,14), y ninguna FDR pasa la de su base en más de 0,008 (el margen era 0,05).

Decisión pre-registrada: **las tres cumplen.** La propuesta principal es la de mayor ganancia que no pide enmienda: **F24 con BH q
0,08** (+14 puntos de detección, con 24 meses de forward congelado de una sola mirada). F12 con q 0,08 queda como la opción de 12
meses (+8 puntos). P12 con q 0,08 da +12 puntos sin esperar, pero cambia el 7:2 de A5: queda escrita como propuesta de enmienda, que
decide Nico. La propuesta está en el PR 225.

## Por qué ahora sí y antes no
Con el mismo q 0,10, darle más meses a la réplica sube un poco los falsos (MUESTRA_NULOS: +0,006 a +0,011 en neto cero). Bajar q a 0,08
saca esos falsos de más y casi nada de la detección: con q 0,10, F12 detectaba 0,440 contra 0,338 en MUESTRA_CONFIRMACION, y con q
0,08 detecta 0,424 contra 0,340. Los falsos de más eran confirmaciones al borde del corte de BH; las verdaderas con más meses tienen
p mucho más chico y no dependen de ese borde.

Curva de calibración (P(algún falso) en neto cero con q 0,10 → 0,08 → 0,06; tope de la base): F12 0,069 → 0,057 → 0,045 (tope 0,067);
P12 0,087 → 0,068 → 0,053 (tope 0,071); F24 0,081 → 0,063 → 0,047 (tope 0,067). En realista aprieta menos. La curva entera está en
`RESULTADO.json` y `tasas.csv`.

Por familia, todo va en la misma dirección. Detección a 0,10 R con F24 (alt / base): externas 0,43 / 0,28, orb_v2 0,54 / 0,38, orb_v3
0,54 / 0,38, reversión 0,43 / 0,33. Falsos de verificación en neto cero con F24: 0,066 / 0,066, 0,071 / 0,073, 0,053 / 0,067, 0,067 /
0,089. Todas las familias y alternativas en `tasas.csv`.

Frecuencia: no aplica — no es una estrategia que opere. Cada mundo evalúa las 10 celdas que la exploración elige del banco; el conteo
por mundo con q 0,10 y 0,08 está en `mundos_q010_q008.csv.gz`.

Lectura en dos preguntas: no aplica a operaciones; aplicada a la confirmación → pregunta 1 (¿con los falsos de hoy detecta más?) sí,
las tres, entre +8 y +14 puntos a 0,10 R; pregunta 2 (¿de dónde?) de los meses extra en la réplica, que bajan el p de las verdaderas
mucho más que el corte de BH que hay que resignar (0,10 → 0,08); aprieta en el nulo neto cero, no en una familia.

Diagnóstico de grilla: la única perilla es q, con una grilla de 10 valores fijada antes de correr y elegida sólo con mundos nulos de
calibración. Las tres alternativas eligieron el mismo valor (0,08) y q 0,06 también cumpliría los falsos con menos detección; no hay
un pico aislado.

Episodios: no aplica — no hay serie de operaciones de una estrategia; cada mundo es una réplica del banco con el signo de cada día sorteado.

## Costos y límites
- F24 y F12 piden esperar 24 o 12 meses de forward congelado y mirar una sola vez al final. Mirar a los 12 meses y otra vez a los 24
  son dos miradas: rompe la calibración, así que el horizonte se fija antes de congelar.
- El "forward" del banco son los últimos 24 meses DESC de cada familia, no meses nuevos. En vivo, ese forward es el que acumula el PR 207.
- P12 pide enmendar el 7:2 de A5 y volver a partir los meses: es gobernanza.
- Medido en 4 familias del banco con efecto plantado constante; otros tipos de efecto (que se apaga, que cambia de régimen) no.

## Recomendación
- Proponer F24 con BH q 0,08 como confirmación para ideas que pueden esperar el forward congelado, y F12 con q 0,08 para las que no
  pueden esperar 24 meses. Fijar uno de los dos por idea antes de congelar.
- Proponer P12 con q 0,08 como enmienda a A5 sólo si Nico la quiere: da casi lo mismo que F24 sin esperar.
- No cambiar E0 por defecto en el código hasta que la propuesta se acepte.

Aporte al referente: el motor confirma hasta 14 puntos más de ideas verdaderas con el mismo nivel de falsos. Es la primera mejora del
evaluador medida que no cambia el error, y sale de combinar dos cosas que medidas solas no servían.
