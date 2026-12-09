# MOTOR_V3C: relectura del HOLDOUT A5 por HOLDOUT-A6 (adenda al pre-registro, 2026-12-09)

Estado: PRE-REGISTRO (adenda) — antes de leer. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Autorización: Nico, 2026-12-09, «Sí, releer» y «Firmo HOLDOUT-A6, dale con la relectura y las primas».

- **Base:** A6-1 (relectura por integridad: K69 y K70 afectan a `META_SIMULADOR_EDGELAB_V2` y `MOTOR_V3`, ver
  `config/errores_afectados.json`) y A6-2 (informativa: potencia 0,07 con el efecto completo de DESC+REP, 51 meses, α 0,025; MDE 1,36).
- **Lectura 2 de la ventana** (la 1 fue `metasimu_v2_holdout_20261129`). α = 0,05 / 2 = 0,025. En el libro de evidencia entra con
  `relectura: 2` (h + 0,15).
- **Regla congelada:** `tools/motor_v3c_20261208.py` tal cual está en este commit (selector V3-T sobre el pozo sin CME sin ajuste de roll
  ni H1; selección con DESC+REP anteriores a cada origen 2010–2026; evaluación en exceso de caja en los meses HOLDOUT A5 < 2026-10-01).
- **Paridad antes de leer:** el universo regenerado tiene que reproducir el caché en DESC+REP (|dif| ≤ 1e-5); si no, no se interpreta.
- **Qué se publica:** Sharpe en exceso de caja, t, IC 90 %, timing, y selección al azar del mismo pozo (200).
- **Cómo se usa:** sólo alimenta la posterior del libro (`LIBRO_EVIDENCIA.json`, `MOTOR_V2`, tipo holdout, relectura 2). No confirma ni
  refuta ni cambia el tamaño por sí sola (A6-2). Nunca se compara contra V3-T para elegir.

Pregunta 1: Sharpe en exceso de caja de los 51 meses HOLDOUT A5 de V3-C contra cero, α 0,025 (una prueba).
Pregunta 2: contra la selección al azar del mismo pozo y topes (200 sorteos).
Frecuencia: igual que el pre-registro (10 piezas D1, rotación anual).
