# Plan de Nico del 2026-12-11: estado para Claude Duet

Estado: HANDOFF. Rama viva `foundation/f0b-compatibility-probe` (y `main`) avanzadas a `09900bce` sin reescribir historia; antes se
verificó que ningún notebook de Kaggle ni workflow lee `main` (los notebooks llevan el código empaquetado; los workflows apuntan a otras ramas).

- [x] 1. Búsqueda ciega congelada + tasa base por fuente: `docs/research/tasa_base_fuentes_20261211/RESULTADO.md`.
- [ ] 2. Banco de señales plantadas (`edgelab/discovery/calibrate.py`), en Kaggle o PC local, no en la máquina del autopilot.
- [ ] 3. Generador de transferencia. 4. Forward con e-proceso tras el ritual semanal; ETF y FX diarios al mismo dataset sellado.
- [ ] 5. Grafo de hashes automático; pre-registro e índices por script. 6. Motor del 1 de enero (regen con datos a 2026-09-30 y V3-C).
- [ ] 7. AGENTS.md / CURRENT.md / ESTADO_VIVO.md citan A5, A6, LECTURA-A1; avisos K66–K72; sacar v2, v3, B refutadas.
- [ ] 8. EdgeLabCartera NT8: salidas trabadas de RQ5, T, Z; demo. 9. Borrador de doctrina única (North Star + enmiendas).
- [ ] 10. Archivar 107 ramas etiquetadas y las dos g2-a1 (conservar tags K37, ORB y el dossier del agente espiral).
- [ ] 11. Re-sondeo Dukascopy (DEUIDXEUR desde 2013-09, JPNIDXJPY desde 2011-09, Francia, UK, HK, Australia, cruces JPY).
- [ ] 12. Después del banco: prior del zoo y meta-modelo de replicabilidad.

Pendientes de esta sesión: forward cripto en Kaggle (`edgelab-cripto-terminal-2026-11-30`, traer con
`tools/kaggle_kernel.py output`); inventario de datasets en Kaggle (`edgelab-inventario-meta-1/2`, salida `META.json`; armar el
markdown en `D:\EdgeLab_inventario` y subirlo al Drive de Nico, no commitear). Nunca leer filas HOLDOUT ni TERMINAL.
