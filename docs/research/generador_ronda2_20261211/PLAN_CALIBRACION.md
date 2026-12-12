# Mapa de potencia y N efectivo por clase — plan de calibración (2026-12-11, escrito antes de correr)

Estado: PLAN — calibración del PROCESO, no prueba. No evalúa ninguna regla ni mecanismo y no produce desenlaces, así que no suma al
contador global (mismo criterio que el banco de señales plantadas, PR 210). Segunda ronda del generador (pedido de Nico 2026-12-11).
North Star sha256 (`preflight.north_star_sha256`): 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

## Para qué
El asignador de presupuesto del generador (`edgelab/generador_prior/presupuesto.py`) necesita, antes de gastar una prueba, la potencia
esperada de cada hipótesis según cuántos eventos por mes tiene, en qué canasta se mide y qué efecto se espera. El generador por
transferencia (PR 205) mostró que la transferencia en la misma clase sobrevive (5 de 12) y entre clases no (0 de 6). Falta saber cuánta
información agrega una canasta de la misma clase con correlaciones reales.

## Qué se mide (sin mirar ninguna regla)
1. Retorno diario de cierre a cierre de cada uno de los 14 futuros del M1 de NT8, sólo entre sesiones DESC de A5 consecutivas (2008-01 →
   2026-09), escalado por su volatilidad de 20 días previa, recortado a ±8 desvíos. K68: se descarta toda sesión que reabre como
   posible empalme (criterio conservador de `transferir.sesiones_con_roll`).
2. Correlación entre mercados, N efectivo (razón de participación de los autovalores) y ganancia de varianza de cada canasta: cada clase
   (Equity_US, Rates, FX, Metals, Energy), las 14 juntas y una por clase.
3. Potencia de una prueba de evento (serie mensual, t unilateral 0,05) sobre ruido real con el signo de cada fecha sorteado: eventos
   comunes a la canasta con frecuencia Poisson 0,4 / 1 / 4 / 20 por mes, efecto plantado 0,05 / 0,10 / 0,20 desvíos por evento, en un
   mercado, en cada clase, en las 14 con efecto en todas y en las 14 con efecto sólo en una clase (dilución), más el nulo.

## Qué no se hace
Nada fuera de DESC; nada desde la sesión 2026-10-01; REP sin tocar. No se mira el signo real de ningún día (se sortea), así que no se
puede leer ninguna regla. Un solo dataset adjunto, notebook privado sin internet en la cuenta dueña del dataset.

## Cómo se usa
`MAPA_POTENCIA.json` alimenta las curvas de potencia del asignador; nada de esto nomina una estrategia.
