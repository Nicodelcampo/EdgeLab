# Resultado — U1-CRUZADO trasladado a US500 → ES y USA30 → YM (TERMINAL sellado, lectura intermedia)

Estado: VIGENTE — lectura intermedia pre-registrada (`PREREGISTRO.md`, commit 017ce2bc; registro global U1-CRUZADO-TRASLADO-20261208,
2 pruebas; aperturas `U1-CRUZADO-TRASLADO-ES/YM` con plan e-proceso). Datos: holdout sellado 2026-10-01 → 2026-12-06.

Fecha: 2026-12-08 · Herramienta: `tools/evaluar_u1_cruzado_traslado.py` · Datos: `RESULTADOS.json`, `OPERAR_ES/YM/NQ.json`

## Veredicto

**El traslado no muestra ventaja, con N chico; el diagnóstico deja dudas sobre la regla escalada, pero no prueba que U1-CRUZADO sea frágil.**

> Corrección del 2026-12-08 (revisión de sesgo, `docs/research/REVISION_SESGO_20261208.md`): la primera versión afirmaba que la escala
> «borra» el resultado de U1-CRUZADO y que es «frágil». Con 32 operaciones (error estándar ≈ 0,09 R), −0,018 está a ≈ 1,2 errores del
> +0,089 original: es compatible con fragilidad y también con ruido. ES y YM (30 y 19 operaciones) tampoco excluyen el efecto de NQ:
> el IC 90 % de ES llega a +0,10.

| Par | Operaciones (sesiones) | R/op | IC 90 % | p bootstrap | p sign-flip | e a favor / futilidad | q BH |
|---|---:|---:|---|---:|---:|---|---:|
| P1 US500 → ES | 30 (16) | −0,109 | [−0,35; +0,10] | 0,77 | 0,78 | 0,56 / 1,31 | 0,77 |
| P2 USA30 → YM | 19 (12) | −0,133 | [−0,42; +0,12] | 0,77 | 0,79 | 0,62 / 1,21 | 0,77 |
| Diagnóstico: USATECH → NQ escalado | 32 (16) | −0,018 | [−0,18; +0,11] | 0,58 | 0,57 | — | — |
| Referencia: U1-CRUZADO original (mismo terminal) | 79 | +0,089 | | 0,028 | 0,040 | 1,93 | — |

- Formalmente **SIN_DECIDIR**: ningún e-proceso cruzó (confirmación e ≥ 20, futilidad e ≥ 10) y la futilidad por N (198 operaciones
  por par) no se alcanzó. Los dos pares juntos: 49 operaciones, −0,118 R/op, 1,9 errores estándar por debajo del +0,089 de NQ.
- **El diagnóstico pesa, con N chico.** Sobre las mismas sesiones de NQ, la regla con W y G escalados (factor 1,22 en octubre) y zonas
  armadas por mes da 32 operaciones y −0,018 R/op, contra 79 y +0,089 de la regla original. La escala cambia qué señales salen
  (octubre 11 contra 18, noviembre 19 contra 46, diciembre 2 contra 15) y el resultado queda en ≈ 0, dentro del ruido del original.
- Consecuencias:
  1. El traslado, tal como se pre-registró, **no prueba el mecanismo de U1-CRUZADO en otros pares**: prueba una variante que ni en NQ
     reproduce el original. El resultado negativo de ES/YM no se puede atribuir al par.
  2. **Señal de posible fragilidad, no demostrada.** La variante escalada da menos señales (32 contra 79) y ≈ 0 R, pero la diferencia
     con el original está dentro del ruido (≈ 1,2 errores estándar). Con el resto de la evidencia de U1-CRUZADO (en R −0,06 / +0,015 en
     desarrollo y réplica, +0,089 con p 0,028 en el terminal) la probabilidad de edge real queda donde estaba: incierta.
  3. No se separan los dos cambios (escala y partición por mes): hacerlo exigiría otra lectura del mismo terminal con una variante
     elegida después de ver esta, que es justo lo que el pre-registro prohíbe.

Diagnóstico de grilla: sin grilla; 2 pares pre-registrados más 1 diagnóstico declarado. La única perilla es la escala de precio, fijada
antes por regla causal (rango M1 del mes anterior / 6,25): factor de octubre 0,20 en US500, 1,44 en USA30 y 1,22 en USATECH.

Episodios: ES tiene octubre +0,10 R/op (5 operaciones) y noviembre −0,17 (24); YM octubre +0,07 (9) y noviembre −0,32 (10). El
negativo se concentra en noviembre en los dos pares; con 2 meses no hay estabilidad que leer.

## Qué cambia

- **Tamaño de U1-CRUZADO (decisión 7 del 08-12):** queda como se decidió (1 MNQ fijo hasta que el e-proceso decida, activación de
  Nico). Este resultado no tiene N para moverla en ningún sentido.
- **Los dos pares siguen en seguimiento secuencial** con los datos que entren (el e-proceso es válido mirando en cualquier momento),
  sin ajustar nada. Con ≈ 12 operaciones por mes por par, la futilidad por N llega en ≈ 16 meses.
- **No se re-corre otra escala ni otra partición sobre este terminal.** Si se quiere separar escala de partición, se hace en forward
  (desde 2026-12-07) con las dos variantes pre-registradas a la vez, o en datos de desarrollo de U1-CRUZADO (2025-08 → 2026-09), que ya
  están mirados y sólo sirven como diagnóstico.
