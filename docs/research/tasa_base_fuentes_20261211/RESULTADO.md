# Punto 1: búsqueda ciega congelada y tasa base por fuente (2026-12-11)

Estado: RESULTADO. Código: `tools/tasa_base_fuentes.py` (clasificación por palabras clave, reglas en el JSON). Congelamiento:
`config/congelamientos.json` + `edgelab/autopilot/generate.py::busqueda_ciega_congelada` (test `tests/test_congelamiento_busqueda_ciega.py`).

| fuente | campañas | factores-hipótesis | acierto (sobrevivió réplica) | acierto o pista |
|---|---|---|---|---|
| búsqueda ciega | 171 | 76 | 25 % | 62 % |
| hipótesis del agente | 633 | 144 | 24 % | 58 % |
| plantillas de terceros | 86 | 46 | 24 % | 67 % |
| observación de Nico | 7 | 8 | 63 % | 88 % |
| redes sociales | 10 | 8 | 0 % | 13 % |
| literatura | 1 | 1 | 0 % | 0 % |

Limitaciones: la fuente se infiere por palabras clave (sin etiqueta en los registros); "acierto" no es edge (0 promovidos); la
búsqueda ciega aporta 171 M pruebas con ~0 aciertos por cada 1.000. Siguiente: etiquetar `fuente` en cada factor nuevo.
