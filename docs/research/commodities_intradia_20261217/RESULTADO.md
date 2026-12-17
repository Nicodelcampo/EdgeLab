# Seguir a Londres tras una Asia quieta en crudo, cobre y plata: no paga (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`COMMODITIES_INTRADIA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/commodities_intradia_20261217.py`.

**Veredicto: NO_PASA_DESC: neto −0,0584 R por operación en DESC (t mensual −1,35). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto 0,0166 R contra costo 0,075 R, 4,49 operaciones por mes. ¿De dónde? No hay efecto de la condición: seguir a Londres los demás días deja −0,0308 R (p de placebo 0,7431). Por época el bruto va de −0,0481 a 0,0827 y −0,0244 R.

## DESC A5, R por operación (1 R = desvío de 120 sesiones del tramo 08:05–14:30)
| Regla | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| RELEVO_LONDRES_NY | 575 | 0,0166 | 0,075 | −0,0584 | −0,093 | −1,35 | 0,7431 |

## Qué se aprendió
- Londres no anticipa la sesión de EE. UU. en materias primas, con o sin Asia quieta.
- Tres ideas más (ID27 retroceso Globex en CL, ID60 desequilibrio de la mañana en CL, ID61 oro que lidera a plata y cobre) se contaron con la herramienta y no llegan a 4 operaciones por mes; no se corrieron.

## Límites
- Sin stop; umbrales por tercios en lugar de los ATR de la ficha.

## Sin medir
- ID27, ID60 e ID61: fuera por frecuencia medida, sin resultado.

Frecuencia: 4,49 operaciones por mes en tres mercados.
Diagnóstico de grilla: una regla fija, cero perillas.
Episodios: RELEVO_LONDRES_NY: media -0.058 (n 575); sin los 3 peores meses -0.021; sin los 3 mejores -0.090; peores {'202202': -8.63, '201201': -7.21, '202109': -6.23}; mejores {'201911': 3.89, '202312': 4.5, '201409': 7.65}.
K68: excluye — sesiones con empalme afuera.
