# Fábrica SQX — resumen de las tandas 1 a 3 (sólo DESC), 2026-12-01

Estado: RESULTADO PARCIAL — la cola terminó; datos en `VIVO.md` (92 estrategias, 10 familias, placebos de 10 semillas). Este resumen
NO selecciona: la decisión es `fabrica_sqx.py seleccionar` + `confirmar` (ADENDA_V3), que corre la nube. REP y holdout sin leer.

- **Viables (V1 frecuencia + V2 movimiento/fricción ≥ 3):** 62 de 92.
- **Por familia (t mediano en DESC / percentil mediano contra su placebo):**
  - con t positivo: F01 0,62 / 0,60 · F02 0,54 / 0,65 · F05 0,36 / 0,60 · G01 1,03 / 0,90 (G01: 0 viables).
  - con t negativo: F03 −0,26 · F17 −1,99 · F18 −1,87 · F19 −0,37 · G06 −2,42 · G07 −0,41. Los percentiles contra el placebo rondan 0,3–0,55,
    o sea, como el azar.
- **Viables por encima del percentil 90 de su placebo (compuerta de ADENDA_V3):** 9.
  - F01: ES k0,5 (t 0,94), RTY k0,5 (0,76).
  - F02: NQ k0,0 (t 1,88).
  - F03 rev u0,2: RTY (1,09), YM (0,65), NQ (−0,02, neto negativo).
  - F19 k1,5 rev: NQ (t 1,76), ES (0,46), RTY (0,36).

  Repetición en varios índices: F19 k1,5 rev (NQ/ES/RTY) y F03 rev u0,2 (RTY/YM).
- **Potencia:** ningún t pasa de 1,9. La canasta necesita un Sharpe DESC de alrededor de 2,5 para que REP tenga potencia al nivel LORD++
  (ADENDA_V3, K49). **Con lo de hoy no se leería nada en REP**: lo esperable es `SIN_POTENCIA_PREVIA`, no confirmación.
- **Integridad:**
  - Corregido: 187 placebos vacíos y la T3 real de YM/RTY (proyecto roto tras el reinicio). Se re-corrieron con proyecto recreado y hoy no
    queda ningún CSV vacío.
  - Pendiente: `G01__RTY__k1.5` tiene 4 semillas en vez de 10. No pasa la compuerta de ≥ 10 semillas hasta completarse.
- **Lectura:** las familias de tendencia nocturna y de sesión (F01, F02, F19 rev) son las únicas con señal sobre el placebo. Sola, ninguna
  alcanza la potencia. Lo que acerca al referente es más N por estrategia (más instrumentos o la canasta), no más familias parecidas.
