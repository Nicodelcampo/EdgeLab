# Yen y Nikkei nocturnos sobre índices US: no confirman en 2007–2014 (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`JAPON_NOCTURNO_CONFIRMA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/japon_nocturno_confirma_20261217.py`, `tools/senal_nocturna_cruzada_20261217.py`.

**Veredicto: NO_PASA_DESC: el yen da bruto 0,0378 R y p de placebo 0,1172 en sesiones previas a 2015; el criterio declarado (bruto > 0 y placebo ≤ 0,10) no se cumple: la pista se cierra.**

Lectura en dos preguntas: ¿gana? No. Yen neto −0,0589 R (costo 0,0967); Nikkei−ES neto −0,0084 R con 255 operaciones. ¿De dónde? El bruto del yen cae a un tercio del de 2015–2026 y deja de separarse de los días sin señal (placebo −0,0848 R, p 0,1172). Nikkei−ES conserva bruto 0,0977 pero sin potencia (p de placebo 0,2519).

## DESC A5 < 2015, R por operación
| Regla | Ops | Bruto | Costo | Neto | t mensual | p placebo |
|---|---|---|---|---|---|---|
| YEN_A_INDICES | 950 | 0,0378 | 0,0967 | −0,0589 | −0,81 | 0,1172 |
| NIKKEI_MENOS_ES_A_INDICES | 255 | 0,0977 | 0,1062 | −0,0084 | −0,1 | 0,2519 |

## Qué se aprendió
- El efecto del yen de 2015–2026 no aparece antes: régimen o casualidad, no un mecanismo estable.
- Nikkei−ES positivo en bruto en ambos tramos pero NKD antes de 2012 casi no tiene velas: no decide.

## Límites
- Costo de micros aplicado a años sin micros (canónico, igual que el original).

## Sin medir
- Nikkei−ES con potencia antes de 2012 (faltan velas de NKD).

Frecuencia: 18,63 y 12,75 operaciones por mes.
Diagnóstico de grilla: reglas copiadas, cero perillas.
Episodios: YEN_A_INDICES: media -0.059 (n 950); sin los 3 peores meses +0.013; sin los 3 mejores -0.124; peores {'201103': -31.48, '201306': -18.62, '201211': -17.19}; mejores {'200811': 17.2, '201401': 17.48, '200803': 20.23}.
K68: excluye — sesiones con empalme afuera.
