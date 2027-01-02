# Visualización Oficial de EdgeLab (`viz/`)

Directorio aislado para scripts de gráficos en Python (`matplotlib`).
Vive fuera de `edgelab/` y `tools/` para mantener limpio el lock estricto de dependencias de investigación (`tests/test_dependencias_lock.py`).

## Uso
```bash
python viz/curvas_edgelab.py
```
Genera el panel unificado de resultados (`arquitectura_y_analisis_20261214.png`) leyendo exclusivamente las salidas JSON ya medidas (< 2026-10-01).

`video_edgelab/`: proyecto editable del video de presentación (ver su `README.md`).
