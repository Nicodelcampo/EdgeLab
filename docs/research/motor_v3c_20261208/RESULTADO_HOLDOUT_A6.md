# MOTOR_V3C: relectura del HOLDOUT A5 por HOLDOUT-A6 — el motor limpio da Sharpe 1,10 en los 51 meses no usados (informativa, 2026-12-09)

Estado: RESULTADO — EF4 informativa (A6-1 relectura 2 por K69/K70 + A6-2 sin potencia), pre-registrado en
[ADENDA_HOLDOUT_A6.md](ADENDA_HOLDOUT_A6.md) (familia de lectura `MOTOR_V3C_HOLDOUT_A6`, 1 prueba, α 0,025). Apertura registrada en
`docs/research/HOLDOUT_VENTANAS.jsonl` antes de calcular. TERMINAL sin leer. Datos: `RESULTADO_HOLDOUT_A6.json`. Herramienta:
`python tools/motor_v3c_20261208.py holdout`.

## Integridad antes de leer
- Paridad del universo regenerado contra el caché en DESC+REP: diferencia máxima **0,0** (umbral 1e-5). Se interpreta.
- Regla congelada: la de `motor_v3c_20261208/RESULTADO.md` (V3-T sobre el pozo sin CME sin ajuste de roll ni H1), orígenes 2010–2026,
  selección con DESC+REP anteriores a cada origen, evaluación en exceso de caja en los meses HOLDOUT A5 anteriores al 2026-10-01.

## Resultado
| Serie (exceso de caja, 51 meses HOLDOUT A5) | Sharpe | t | p (1 cola) | IC 90 % | MDE (α 0,025) |
|---|---|---|---|---|---|
| **V3-C** | **1,095** | 2,26 | 0,012 | 0,30 a 2,08 | 1,36 |
| V3-C, componente de timing | 0,948 | 1,95 | 0,025 | — | — |
| Selección al azar del mismo pozo y topes (200) | media −0,007 | — | p 0,015 | — | — |

- **Pasa α 0,025** (la de la segunda lectura de esta ventana), pero la potencia era 0,07 con el efecto de DESC+REP (0,22): la lectura es
  **informativa** y sólo alimenta la posterior. El valor está por debajo del MDE de un Sharpe de 1,36 a potencia 0,8; un número así con
  51 meses es compatible con un efecto real chico más suerte.
- **El selector le gana al azar del pozo también fuera de muestra** (p 0,015): elegir 10 piezas al azar del mismo pozo y con los mismos
  topes da ≈ 0. Es la misma señal que en DESC+REP (p 0,045), ahora en meses no usados.
- **Contraste con DESC+REP (0,22):** el holdout sale mucho mejor que el desarrollo. No se interpreta como mejora: con dos muestras de
  144 y 51 meses, la diferencia cabe en el ruido (IC del holdout 0,30–2,08). La lectura 1 de estos meses (V2 con artefactos, 0,84) fue
  invalidada por K69/K70; ésta mide el motor sin ellos.

Lectura en dos preguntas: Pregunta 1 GANA (Sharpe 1,095, t 2,26, p 0,012 < α 0,025, IC 90 % 0,30 a 2,08, MDE 1,36; meses no usados para
elegir, relectura 2); Pregunta 2 SIN_PLACEBO de dirección o momento en el holdout, con el selector arriba del azar del mismo pozo (p 0,015);
`decidir` → `OPERAR_LO_MAS_SIMPLE`, que por A6-2 no se ejecuta sola: la lectura sólo entra a la posterior.

Frecuencia: 10 piezas D1 con rotación anual; 51 meses, 57 % de meses positivos, t mensual 2,26 (sin R: retorno de cartera con 10 % de
volatilidad objetivo).
Diagnóstico de grilla: sin grilla; una configuración congelada, una prueba.
Episodios: años positivos 13/17 (con los meses HOLDOUT de cada año); peor mes −1,35 %, mejor +1,65 %; peores años 2013 (−1,3 %) y 2023
(−0,6 %); mejor 2020 (+2,6 %). Sin concentración en un año.

## Cómo se usó (decidido antes)
- Libro de evidencia: `MOTOR_V2`, tipo holdout, 51 meses, `relectura: 2` (h + 0,15). Posterior: media 0,42, P(>0) 0,91 → PROBABLE en
  `docs/cartera/EDGES_PROBABLES.md`.
- **El tamaño NO cambia:** la regla pre-registrada de V3-C (caída de 0,23 por K70) lo deja a medio tamaño hasta 12 meses de forward, y la
  adenda dice que esta relectura no lo cambia. El factor de tamaño de la posterior (0,86) queda como techo, no se aplica.
- Nunca se compara contra V3-T para elegir.

## Cómo podría refutarse (lo que queda)
12 meses de forward de la cartera V3-C del origen 2026 en exceso de caja ≤ 0, o el selector por debajo de la mediana del azar del pozo en
el forward.

Aporte al referente: el motor limpio, sin las series con artefactos, gana en 51 meses no usados y su selector le gana al azar del mismo
pozo fuera de muestra; sube a PROBABLE por posterior, pero se sigue operando a medio tamaño hasta el forward.
