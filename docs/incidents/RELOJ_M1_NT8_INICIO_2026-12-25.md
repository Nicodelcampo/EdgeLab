# Las velas de `data/m1nt8` marcan el inicio del minuto, no el final (2026-12-25)

Estado: CERRADO. No se cambió ningún resultado publicado.

**Cómo se ve:** en `*_M1_nonadj_utc.parquet` el volumen salta en la etiqueta 09:30 (NQ 687 a 3.523; ES 2.520 a 12.764), la última vela de contado con volumen de cierre es 15:59, la sesión arranca en 18:00 y termina en 16:59. Con etiqueta de final sería 09:31, 16:00, 18:01 y 17:00.

**Qué pasa con el código que resta un minuto** suponiendo etiqueta de final: opera todo un minuto más tarde de lo que dice. **No mira el futuro.** El ORB de NQ con contexto (`orb_contexto_nq_rep_20261223/regla.py`) arma el rango desde las 09:31, no desde las 09:30, y sale 15:56. En DESC da 0,127 R con el reloj real y 0,118 R con el publicado: la conclusión no cambia.

**Archivos que restan el minuto y leen esta carpeta** (sin medir el efecto en cada uno, salvo el ORB): `tools/intradia_min_cartera.py`, `tools/filtros_masivos_correr.py`, `tools/m1_largo.py`, `tools/fundedsync_frecuencia_y_roadmap.py`, `docs/research/cobro_rapido_20261222/extraer.py`, `docs/research/orb_canasta_20261224/motor.py`, `docs/research/swing_y_canastas_20261223/datos.py`.

**Regla desde hoy:** el robot y el papel del ORB usan un solo reloj, el real: rango 09:30–09:45 y 09:30–10:30, salida 15:55. Código nuevo: la etiqueta es el inicio, así que el cierre de la vela `t` recién se conoce en `t` + 1 minuto.

**Comprobado (2026-12-25):** `m1nt8_v2` tiene la misma etiqueta. La regla congelada del ORB, corrida con el archivo de esta máquina, da 805 de 817 operaciones idénticas y el 99,6 % de los puntos. El rango publicado va entonces de 09:31 a 10:00; con el reloj bien puesto da 785 operaciones y +0,130 R contra +0,127. No cambia la conclusión. Las 12 que difieren no se explicaron una por una.
