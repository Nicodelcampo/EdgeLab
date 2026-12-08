# Primas diarias — desarrollo (< 2026-10-01)

Estado: VIGENTE (2026-12-08). REENCAUCE 2026-12-08, acción 1.

- 28 activos (7 FX G10 + 21 ETFs) de Yahoo v8, descargados desde la máquina de Nico con `tools/descargar_primas_forward.py`.
- `PROCEDENCIA.json`: sha256 de la respuesta cruda y de cada parquet (desarrollo y forward).
- Compuerta de integridad: reproduce 28/28 la serie usada por la fábrica (mismas fechas; retornos idénticos en FX/GLD, |dif| ≤ 3e-6 en ETFs por reajuste de dividendos).
- Para usar como `data/fabrica_primas_prop`: copiar los parquet a esa carpeta (o pasar `primas_dir=`).
- **Forward (>= 2026-10-01) NO está en el repo**: está sellado en el dataset privado de Kaggle `nicolasbuttaro/edgelab-holdout-sellado`, carpeta `primas_diarias/`. Sólo lo lee el runner de forward pre-registrado.
