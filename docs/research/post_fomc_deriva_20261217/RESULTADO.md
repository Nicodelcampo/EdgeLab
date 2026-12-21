# Deriva posterior al FOMC en bonos y euro: seguir la reacción 10 sesiones no paga (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`POST_FOMC_DERIVA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/post_fomc_deriva_20261217.py`.

> **AFECTADO por K73 (2026-12-21)**: las columnas FOMC de us_market_events_calendar_2006_2026.parquet traen reuniones no programadas (5 en is_fomc_day, 18 en is_fomc_statement_day), falta 2012-08-01 en is_fomc_day y 8 anuncios de 2011–2012 salieron a las 12:30, antes de la salida de 13:55; se conocía desde el 2026-11-28 y sólo se había corregido en tools/pre_fomc_limpio_20261127.py. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-21: fuente única edgelab/calendario_fomc.py; sdk.datos.cargar_calendario_eventos corrige las columnas; tests/test_calendario_fomc.py impide leer la columna cruda. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

**Veredicto: NO_PASA_DESC: BONOS neto −0,1222 R (t mensual −1,23), EURO −0,111 R (t −0,81). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto negativo en los dos grupos (−0,09 y −0,1007 R) con costo de apenas 0,0322 y 0,0102 R. ¿De dónde? De ninguna continuación: seguir la reacción del FOMC rinde menos que seguir la misma ventana un miércoles cualquiera (placebo −0,0076 y 0,0141 R; p 0,9576 y 0,9002). Por época, bonos 2015–2021 −0,373 R y 2022–2026 0,2244 R.

## DESC A5, R por operación (1 R = desvío de 10 sesiones)
| Grupo | Ops | Bruto | Costo | Neto | t mensual | Placebo neto | p placebo |
|---|---|---|---|---|---|---|---|
| BONOS (ZN, ZB) | 141 | −0,09 | 0,0322 | −0,1222 | −1,23 | −0,0076 | 0,9576 |
| EURO (6E) | 73 | −0,1007 | 0,0102 | −0,111 | −0,81 | 0,0141 | 0,9002 |

## Qué se aprendió
- La continuación publicada (Brooks, Katz y Lustig) no aparece en futuros con la reacción de 13:55–15:15: en 2015–2021 la reacción incluso se revierte.
- Bonos 2022–2026 da positivo con 34 operaciones; es una época elegida al mirar y no se lleva a candidata.
- El costo no es el problema (≈ 0,01–0,03 R): falta bruto.

## Límites
- Reacción medida con el precio del propio futuro, no con la sorpresa de tasas (fed funds futures), que es la variable del paper.
- REP no leída: la potencia era ≈ 25 %.

## Sin medir
- La versión con sorpresa de tasas medida en futuros de fed funds (dato no disponible localmente).

Frecuencia: 1,01 operaciones por mes en bonos.
Diagnóstico de grilla: dos reglas fijas, cero perillas.
Episodios: BONOS: media -0.122 (n 141); sin los 3 peores meses -0.032; sin los 3 mejores -0.190; peores {'202003': -5.36, '201501': -4.17, '201910': -3.64}; mejores {'202401': 2.46, '202206': 2.86, '202309': 3.12}.
K68: excluye — eventos con empalme entre la entrada y la salida.
