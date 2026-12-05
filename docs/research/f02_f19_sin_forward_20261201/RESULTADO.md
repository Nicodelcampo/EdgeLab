# F02 y F19 sin forward: potencia previa, paridad futuros/CFD y período anterior (2026-12-01)

Estado: RESULTADO DESCRIPTIVO (EF2). Pedido de Nico (2026-12-01): aplicar a F19 y F02 la batería de confirmación sin forward.
- **Sin pruebas nuevas en el contador:** la prueba confirmatoria no tenía potencia y no se corrió como prueba (K49). Lo de abajo es
  paridad e integridad, no confirmación.
- **Herramientas:**
  - `tools/sqx_futuros_nt8.py`: importa el M1 de futuros de NT8 a SQX como `FUT_<INST>_EST7`, con el mismo reloj de la fábrica,
    desde 2006 (RTY desde 2017).
  - `tools/sqx_paridad_futuros.py`: compara operación por operación contra el CFD.
- **Corrida:** los MISMOS `.sqx` de la fábrica, sin tocar, en DESC + REP de A5. HOLDOUT A5 y terminal sin leer. Datos en
  `PARIDAD.json`.

## 1. Potencia previa: el período anterior no puede confirmar
- El efecto por operación de DESC es ≈ 0,03–0,05 desvíos:
  - F02 k0,0: t 1,88 en NQ con 661 operaciones; ES 0,60; RTY 0,95; YM −0,14.
  - F19 k1,5 rev: t 1,76 en NQ con 246 operaciones; ES 0,46; RTY 0,36; YM 0,30.
- En 2006–2011 (antes de los CFD) hay ≈ 250–650 operaciones agrupadas. El t esperado con el efecto entero es ≈ 0,8, y con la mitad
  ≈ 0,4. Potencia ≈ 0,10.
- **Ninguna lectura de ese período podía confirmar ni refutar**, así que no se gasta como prueba. Se publica sólo como descriptivo.

## 2. Paridad futuros/CFD (2012+ y 2013+ en YM; integridad del dato, no del edge)
- **Misma regla, misma señal:**
  - en los días que operan las dos fuentes, el resultado en puntos correlaciona 0,94–1,00;
  - el lado coincide en el 96–100 % de los días.
- **El CFD pierde noches en F02:**
  - el futuro opera 1.182 noches de F02 NQ k0,0 donde el CFD opera 825;
  - sólo el 68–75 % de las noches del futuro existen en el CFD (NQ, ES, YM). En RTY, 98 %.
  - Causa: la reapertura tardía o ausente de Dukascopy (2012, 2015–17, 2024–25). El CFD muestrea mal justo la noche, que es donde está la
    regla.
- **F19 opera las mismas mañanas:** 87–93 % de coincidencia.
- **Neto en futuros (puntos, fricción canónica), mismo período del CFD:**

  | | NQ | ES | YM | RTY |
  |---|---|---|---|---|
  | F02 k0,0 neto | +5,5 (t 1,72) | +0,8 (t 1,11) | +0,6 (t 0,11) | +1,2 (t 1,85) |
  | F02 k0,0 NQ, el CFD daba | +9,9 | | | |
  | F19 k1,5 rev neto | +18,5 (t 1,86) | +0,5 (t 0,23) | +5,0 (t 0,28) | +1,8 (t 0,72) |

  En los futuros la señal sigue ahí, pero en NQ es más chica que en el CFD.

## 3. Período anterior (2006–2011, futuros; SIN potencia, descriptivo)
| Regla | Neto | n |
|---|---|---|
| F02 k0,0 NQ | +0,2 pts (t 0,27) | 463 |
| F02 k0,0 ES | −0,35 (t −0,87) | 540 |
| F02 k0,0 YM | −0,3 (t −0,10) | 592 |
| F19 k1,5 rev NQ | −0,5 (t −0,28) | 180 |
| F19 k1,5 rev ES | +0,2 | 185 |
| F19 k1,5 rev YM | −2,9 | 186 |

- Lo que se ve de las dos está en 2012+. Antes no aparece.
- Sin potencia, eso no las refuta, pero tampoco suma confianza.
- La dirección opuesta, F19 «cont» (seguir el día ancho), pierde también en 2006–2011 (NQ t −2,96, ES −1,76). La asimetría
  reversión > continuación existe en las dos épocas; lo que no paga en 2006–2011 es su tamaño neto.

## 4. Lectura
- **La confianza no sube.** F02 y F19 rev siguen vivas en NQ 2012+ y sin confirmar.
- **El período anterior no las acompaña**, aunque no tiene potencia para matarlas.
- **Lo más útil es de integridad:**
  - la fábrica debe correr los índices sobre los futuros (`FUT_*_EST7`) y no sobre el CFD;
  - el CFD pierde el 25–32 % de las noches de F02;
  - los futuros suman 2006–2011, unos 6 años más de N.
- **Para confirmarlas** hace falta la canasta (ADENDA_V3), no más pruebas individuales.

Aporte al referente: se evitó gastar datos en una prueba que no podía decidir. Se descubrió que el CFD muestrea mal las noches y se dejó
la base de futuros reales en SQX para todo lo que sigue.
