# Banco de señales plantadas de tenencia overnight y multi-día en futuros fuera de índices: resultado (2026-12-12)

Estado: RESULTADO DE CALIBRACIÓN (no evalúa ninguna regla; no promueve nada).
North Star: sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `docs/research/banco_tenencia_20261212/PLAN.md` (commit 9a5d45e3, publicado antes de bajar datos y de correr).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC, nada desde la sesión 2026-10-01), K68, K66, costos de `edgelab/costos.py`.
Conteo en el registro global: **0 pruebas** (el rendimiento real sólo se usa como ruido con el signo de cada sesión sorteado).
Corrida: notebook privado de Kaggle `nicolasbuttaro/edgelab-banco-tenencia-corrida-20261212` (versión 1), script generado por
`tools/kaggle_banco_tenencia_corrida_20261212.py` desde `edgelab/discovery/banco_tenencia.py` y `tools/banco_tenencia.py`, sobre la salida
del notebook `edgelab-banco-tenencia-20261212` (momentos DESC). 3.024 sesiones DESC, 144 meses DESC, 9 mercados, 4.800 réplicas, 200
placebos por E0. Los números salen del log del notebook (bloques `===RESUMEN===`, `===CONTROL_COSTO===` y `===DATOS===`), copiados sin
cambios a `resumen.csv`, `control_costo.csv` y `datos.csv`; el archivo de réplicas quedó en la salida del notebook (la descarga directa no
está disponible desde esta sesión).

## En una línea
Con los 144 meses DESC de A5, **la cadena vigente no puede confirmar ninguna tenencia overnight o multi-día**: la puerta de potencia corta
las 5 celdas congeladas en todas las réplicas (respuesta SUBIR_N). Sin esa puerta, la cadena llega a 0,23–0,41 de potencia con 0,20–0,30
desvíos por operación. **E0 (una hipótesis prespecificada contra placebo) confirma desde 0,12–0,24 desvíos**, con 0–4 % de falsos.

## Datos (control de integridad)
| mercado | sesiones DESC | rolls ajustados | falta 09:30 | falta 14:00 | falta 16:00 |
|---|---|---|---|---|---|
| ZN | 3.017 | 42 | 0,60 % | 0,40 % | 0,36 % |
| ZB | 2.286 | 33 | 0,13 % | 0,04 % | 0,04 % |
| 6E | 3.021 | 52 | 0,36 % | 0,20 % | 0,20 % |
| 6B | 2.877 | 50 | 0,42 % | 0,24 % | 0,24 % |
| GC | 2.704 | 61 | 0,26 % | 0,15 % | 0,15 % |
| SI | 2.708 | 49 | 0,18 % | 0,11 % | 0,11 % |
| HG | 2.119 | 38 | 0,14 % | 0,05 % | 0,05 % |
| CL | 2.657 | 126 | 0,11 % | 0,04 % | 0,04 % |
| NG | 2.671 | 125 | 0,22 % | 0,11 % | 0,11 % |

Costo en desvíos del retorno de la tenencia (mediana, escenario base de `costos.py`): el control pre-registrado se cumple, el día completo
de ZN da 0,125 y el de ZB 0,119 (esperado 0,12–0,13). Overnight cuesta más en desvíos (ZN 0,165, ZB 0,161, el resto 0,04–0,08) y cinco
días mucho menos (0,01–0,06). El costo de las celdas plantadas promedió 0,02–0,07 desvíos: en estas tenencias la fricción no es lo que
limita; lo que limita es el N.

## 1. Cadena: potencia y falsos por familia
Potencia (la plantada o una celda que comparte ≥ 50 % de sus días pasa la REP), mundo realista, efecto neto plantado por operación:

| familia | variante | 0,05 | 0,10 | 0,20 | 0,30 | cadena_r2 (con puertas) |
|---|---|---|---|---|---|---|
| F1 pre-evento | clase | 0,04 | 0,04 | 0,23 | 0,37 | 0 en todos |
| F1 pre-evento | mercado | 0,00 | 0,03 | 0,16 | 0,33 | 0 en todos |
| F2 reversión | clase | 0,01 | 0,02 | 0,23 | 0,41 | 0 en todos |
| F2 reversión | mercado | 0,03 | 0,03 | 0,09 | 0,33 | 0 en todos |
| F3 semanal | clase | 0,04 | 0,02 | 0,12 | 0,21 | 0 en todos |
| F3 semanal | mercado | 0,00 | 0,01 | 0,12 | 0,25 | 0 en todos |
| F4 fin de mes | clase | 0,00 | 0,02 | 0,09 | 0,15 | 0 en todos |
| F4 fin de mes | mercado | 0,02 | 0,03 | 0,05 | 0,07 | 0 en todos |

(columnas 0,05–0,30: `cadena_sin_puertas`). La búsqueda en la pseudo-DESC sí encuentra la señal: con 0,20 desvíos congela la plantada en
el 21–64 % de las réplicas y con 0,30 en el 43–82 %. Lo que falla es la réplica: 2/9 de 144 meses son ≈ 32 meses, y con 2–10 operaciones
por mes no alcanza. La puerta de potencia de la ronda 2 lo ve antes de gastar la REP y corta las 5 congeladas (4,95–5,00 de 5 en promedio
en todas las combinaciones): **cadena_r2 nunca llega a probar, así que no detecta y no da falsos**. Es el comportamiento pedido por el
PR 211: no tirar una REP sin potencia.

Falsos en los mundos nulos, P(algún falso por familia): cadena_r2 0 en todos; cadena sin puertas 0,03–0,09 (dentro del q 0,10 de BH).

## 2. E0: potencia, falsos y el costo de especificar mal un parámetro
| familia | variante | E0 exacto 0,10 | 0,20 | 0,30 | E0 corrido 0,10 | 0,20 | 0,30 |
|---|---|---|---|---|---|---|---|
| F1 pre-evento | clase | 0,22 | 0,67 | 0,95 | 0,13 | 0,60 | 0,91 |
| F1 pre-evento | mercado | 0,17 | 0,47 | 0,87 | 0,11 | 0,45 | 0,77 |
| F2 reversión | clase | 0,43 | 0,78 | 0,96 | 0,20 | 0,53 | 0,81 |
| F2 reversión | mercado | 0,29 | 0,55 | 0,90 | 0,18 | 0,40 | 0,63 |
| F3 semanal | clase | 0,25 | 0,69 | 0,89 | 0,19 | 0,58 | 0,76 |
| F3 semanal | mercado | 0,15 | 0,35 | 0,70 | 0,10 | 0,29 | 0,55 |
| F4 fin de mes | clase | 0,13 | 0,42 | 0,66 | 0,07 | 0,31 | 0,52 |
| F4 fin de mes | mercado | 0,10 | 0,33 | 0,44 | 0,08 | 0,22 | 0,28 |

Falsos de E0 en los mundos nulos (decisión pre-registrada: placebo y neto, cada uno p ≤ 0,05): 0,00–0,04 en las 16 combinaciones. La
condición del plan («si E0 da más de 5 % de falsos en el mundo nulo, el placebo está mal construido») no se cumple: el placebo se usa.
Diagnóstico: el placebo solo (sin la prueba del neto) rechaza 0,06–0,10 en F2 y 0,10 en F3 clase realista. En reversión, correr el
calendario de operaciones no reproduce del todo la dependencia del camino; **para reglas de reversión, el placebo solo no basta y la
decisión tiene que llevar también la prueba del neto**, como en el plan.

Especificar bien el mecanismo y mal un parámetro (un paso de entrada, salida o tenencia) cuesta 0,02–0,25 de potencia a 0,20 desvíos; la
mayor pérdida está en F2 (la tenencia de la reversión importa) y la menor en F1.

## 3. Efecto neto mínimo que cada protocolo confirma (potencia 0,5, interpolación lineal entre los efectos plantados)
| familia | variante | E0 exacto | E0 corrido | cadena sin puertas | cadena_r2 |
|---|---|---|---|---|---|
| F1 pre-evento | clase | 0,16 | 0,18 | > 0,30 | no confirma (SUBIR_N) |
| F1 pre-evento | mercado | 0,21 | 0,22 | > 0,30 | no confirma (SUBIR_N) |
| F2 reversión | clase | 0,12 | 0,19 | > 0,30 | no confirma (SUBIR_N) |
| F2 reversión | mercado | 0,18 | 0,24 | > 0,30 | no confirma (SUBIR_N) |
| F3 semanal | clase | 0,16 | 0,18 | > 0,30 | no confirma (SUBIR_N) |
| F3 semanal | mercado | 0,24 | 0,28 | > 0,30 | no confirma (SUBIR_N) |
| F4 fin de mes | clase | 0,23 | 0,29 | > 0,30 | no confirma (SUBIR_N) |
| F4 fin de mes | mercado | > 0,30 | > 0,30 | > 0,30 | no confirma (SUBIR_N) |

La canasta de clase (la misma regla en los 2–3 mercados de una clase) baja el mínimo de E0 en 0,05–0,08 desvíos frente a un solo
mercado. Fin de mes es la familia con menos operaciones (≈ 66 por celda en 11 años) y la más difícil: un solo mercado no se confirma con
0,30.

## Condición de refutación del plan
«Si con ≥ 0,20 desvíos la cadena detecta con potencia ≥ 0,5 y E0 no la supera, la recomendación prespecificar en vez de buscar queda
refutada para tenencias.» Con 0,20 la cadena sin puertas llega a 0,05–0,23 y la cadena vigente a 0; E0 exacto llega a 0,33–0,78. **La
recomendación no queda refutada: para tenencias overnight y multi-día, prespecificar (E0) es el único protocolo con potencia.**

## Qué implica para las candidatas vivas
- Pre-FOMC, Connors, COT y fin de mes de Tesoros: no gastar REP en una búsqueda sobre ellas; la cadena no tiene N. El camino con potencia
  es una hipótesis prespecificada por mecanismo, con todos los meses DESC, contra placebo y neto, preferentemente como canasta de clase.
- Fin de mes de Tesoros en un solo contrato (ZN o ZB) necesita más de 0,30 desvíos por operación para confirmarse en DESC: como canasta
  ZN + ZB baja a ≈ 0,23. Si la literatura da menos, sólo el forward o más años (la pre-muestra) lo deciden.
- Para reversión (Connors), la decisión necesita placebo y neto juntos; el placebo solo da hasta 10 % de falsos.

## Líneas obligatorias de un RESULTADO
Frecuencia: no aplica — es una calibración con ventajas plantadas sobre ruido (el signo de cada sesión sorteado), no evalúa ninguna regla ni tiene operaciones propias que comparar por mes; la frecuencia de cada familia plantada está en el PLAN (pre-evento: 8 fechas por año, ≈ 0,67 por mes; fin de mes: 1 por mes).
Lectura en dos preguntas: no aplica — ninguna regla real se lee acá (0 pruebas en el contador); lo que este banco aporta es la potencia y los falsos que usa la pregunta 1 de otras corridas (por ejemplo `docs/research/e0_canastas_t2_20261212/RESULTADO_LOTE_A.md`).

## Advertencias
- La pseudo-REP es 2/9 del panel; la REP real de A5 es 2/7 de la DESC, así que la potencia de la cadena está algo subestimada. No cambia
  la conclusión: la cadena sin puertas no pasa de 0,41 con 0,30 desvíos.
- En F2 la señal plantada cambia el camino y con él qué días disparan: el efecto medido sobre la celda queda en 0,17 para 0,20 plantado.
- σ es la vol causal de cada tramo (60 tramos previos del mismo tipo); los costos de ZN, ZB, SI, HG, CL y NG usan spread estimado,
  declarado en el plan.
- E0 usa como placebo el corrimiento circular de las fechas de las operaciones (`Ops.desplazar`), que el plan describe como corrimiento del
  calendario de eventos o de la serie que dispara la regla; para F2 y F3 son equivalentes salvo el borde de la dependencia del camino que
  se ve en el diagnóstico de arriba.
- 100 réplicas por celda: error estándar ≈ 0,05 en una potencia de 0,5.
