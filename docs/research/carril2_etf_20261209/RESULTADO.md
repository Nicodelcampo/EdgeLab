# CARRIL2_ETF: resultado (2026-12-09)

Estado: RESULTADO — EF4 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`CARRIL2_ETF`, 2 pruebas). Datos DESC+REP de A5 hasta
2026-09-30; HOLDOUT y terminal sin leer. Herramienta: `python tools/carril2_etf.py correr` → `RESULTADO.json`, `OPS_SECT.csv.gz`, `OPS_PAIS.csv.gz`.

**Veredicto: NO_CONFIRMA en los dos grupos.** Ninguno pasa como pieza de Carril 2. Ningún mercado ni regla se rescata con estos datos.

## Lectura en dos preguntas
Lectura en dos preguntas: ¿gana? NO_CONFIRMA en los dos grupos; ¿de dónde? de la señal antes de 2009, de la exposición desde entonces.
Pregunta 1 (¿gana?), R neto por mes de la canasta, DESC+REP, costos base:
| Grupo | Meses | Ops | Sharpe | t | Desde 2009 | Regla − control desde 2009 | BH | Veredicto |
|---|---|---|---|---|---|---|---|---|
| P1 sectores + IYR | 249 | 10.748 | 0,39 | 1,75 | 0,35 (t 1,27) | −0,011 (t −0,39) | pasa | NO_CONFIRMA |
| P2 países | 269 | 10.420 | 0,26 | 1,23 | 0,02 (t 0,06) | −0,029 (t −0,89) | no pasa | NO_CONFIRMA |

- Sectores: pasa el BH, pero no cumple la condición pre-registrada de ganarle al control desde 2009.
- Países: ni siquiera es positivo desde 2009.
- Con costos de estrés: sectores 0,26 (t 1,20), países 0,11.

Pregunta 2 (¿de dónde?):
- En todo el período la señal le gana a su control N, y no es por exposición: sectores +0,045 por mes (t 2,02), países +0,065 (t 2,29).
- Pero esa ventaja es de antes de 2009. Desde entonces la diferencia es negativa en los dos grupos.
- Es el mismo patrón que en los índices extranjeros (H1 de CONFIANZA_SIN_FORWARD): la prima se gastó.
- En sectores, el nivel positivo desde 2009 viene de estar comprado, no de la señal.

Diagnóstico de grilla: cero perillas. Reglas y stops de Carril 2 sin barrido, 21 mercados declarados antes, 2 pruebas, N efectivo 2.
Episodios: en REP, por regla, los sectores dan D7 t 1,58, TT 1,57, TOM 1,04, IBS 0,02 y VBB −0,50; los países, IBS −1,15. Por mercado
(REP) lo mejor es XLP t 2,01 y lo peor EWH −2,74. Todo esto es descriptivo y no se usa para elegir.
Frecuencia: ≈ 43 operaciones por mes en sectores y ≈ 39 en países (sobre los meses DESC+REP). Es menos que las ≈ 140 estimadas, porque
las reglas no disparan todos los días en cada mercado.
MDE: con 249 meses, un Sharpe de 0,50 tenía potencia ≈ 0,74. Un efecto de régimen actual del orden del de EE. UU. (≈ 1) se habría visto;
uno chico (Sharpe ≈ 0,3), no.

## Qué significa
- La ventaja de Carril 2 en los índices de EE. UU. no se reproduce desde 2009 en ETF de sectores ni de países: el mecanismo no es
  «general del mercado de acciones».
- Queda concentrada en los futuros de índices grandes de EE. UU., que es donde confirmó el HOLDOUT. Más mercados con las mismas reglas no
  suman información independiente.
- Subir la frecuencia de Carril 2 por esta vía queda descartado. No se reabre con otro subconjunto de mercados.
