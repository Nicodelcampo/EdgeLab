# M1 V5: segunda comparación de buscadores (plan previo a medir)

Estado: PLAN (2026-12-18), guardado antes de correr. Sólo mundos sintéticos del banco DR; sin REP, sin HOLDOUT, sin resultados reales.
Frecuencia: diaria (958 sesiones por mundo, ES y NQ).
Lectura en dos preguntas: se completa en el resultado.

Objetivo: ver si lo hallado en [M1_V5_DETECTORES_RESULTADO](M1_V5_DETECTORES_RESULTADO.md) se sostiene con más mecanismos y más nulos, y si juntar ES y NQ ayuda.

Mundos (`edgelab/discovery/recuperacion_dr2.py`, semilla 20261219):
- 300 nulos.
- Tres mecanismos plantados en ES y NQ a la vez, cada uno con su propio choque, a intensidad media (0,30) y fuerte (0,55), con 100 mundos por combinación:
  - inventario: la noche hasta las 08:45 se revierte de día (regla objetivo: NDR);
  - asia: lo que mueve Asia hasta las 02:00 continúa en Europa (AEU);
  - londres: el movimiento de 03:00 a 08:00 continúa después de las 09:30 (LNY).
- Comprobación previa a 0,55 en un mundo: NDR ES +0,24 R, AEU ES +0,14 R y LNY ES +0,17 R, contra entre −0,03 y +0,06 sin plantar.

Buscadores, sobre los mismos mundos:
- `base_es`: el actual (mitad y mitad), sólo ES;
- `completo_es`: el ganador anterior, sólo ES;
- `completo_ambos`: lo mismo con las 20 reglas de ES y NQ como familia;
- `agrupado`: suma por sesión, para cada plantilla, del resultado en R de ES y NQ (10 columnas).

La recuperación cuenta sólo si el mecanismo confirmado es el plantado.

Regla de decisión, fijada antes de medir:
1. Cualquier buscador que confirme más de 15 de 300 nulos (5 %) queda descartado.
2. `completo_ambos` y `agrupado` se comparan contra `completo_es` en los 600 mundos plantados, con McNemar unilateral exacto a 0,05 / 2.
3. Se informa además, por mecanismo y tipo de mundo, si `completo_es` sigue mejorando a `base_es`.

No se cambian semilla, umbrales ni variantes después de ver resultados.
