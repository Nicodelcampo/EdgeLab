# Ruptura de la tarde tras un mediodía quieto en índices: bruto cero (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`INDICES_TARDE_OPEX_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/indices_tarde_opex_20261217.py`.

**Veredicto: NO_PASA_DESC: neto −0,0651 R por operación en DESC (t mensual −2,69). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto −0,0002 R contra costo 0,0649 R, 7,15 operaciones por mes. ¿De dónde? La compresión no agrega nada: la misma ruptura tras un mediodía normal deja −0,0126 R (p de placebo 0,9526). El bruto por época es −0,0236, −0,0369 y 0,0621 R.

## DESC A5, R por operación (1 R = rango medio del mediodía de 120 sesiones)
| Regla | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| RUPTURA_TARDE | 715 | −0,0002 | 0,0649 | −0,0651 | −0,0867 | −2,69 | 0,9526 |

## Qué se aprendió
- Romper el rango del mediodía no anticipa la tarde, con o sin compresión y con GEX bajo.
- ID62 (vencimiento mensual) se contó: 3,9 operaciones por mes y mecanismo ya refutado; no se corrió.

## Límites
- Umbral por tercio en lugar de 0,25 ATR20; stop en el borde opuesto sin el tope de 0,80 ATR20.

## Sin medir
- ID62: fuera por frecuencia, sin resultado.

Frecuencia: 7,15 operaciones por mes en cuatro índices.
Diagnóstico de grilla: una regla fija, cero perillas.
Episodios: RUPTURA_TARDE: media -0.065 (n 715); sin los 3 peores meses -0.047; sin los 3 mejores -0.082; peores {'201303': -5.22, '201308': -4.99, '201910': -4.7}; mejores {'202207': 2.38, '202401': 2.4, '202201': 6.32}.
K68: excluye — sesiones con empalme afuera.
