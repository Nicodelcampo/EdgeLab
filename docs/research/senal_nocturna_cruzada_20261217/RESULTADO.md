# Señal nocturna de otro mercado sobre la sesión regular: Japón (yen y Nikkei) apunta bien pero sin potencia; bonos, cobre y crudo no (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`SENAL_NOCTURNA_CRUZADA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/senal_nocturna_cruzada_20261217.py`, `edgelab/research/m1_history.py`.

**Veredicto: NO_PASA_DESC: ninguna nominada. YEN_A_INDICES neto 0,0873 R (t mensual 1,19, p 0,124); NIKKEI_MENOS_ES_A_INDICES neto 0,0612 R (t 1,0, p 0,1581); las otras tres con neto negativo. No se abre REP.**

Lectura en dos preguntas: ¿gana? Todavía no. Las dos de Japón tienen bruto 0,1237 y 0,0956 R contra costo de micros 0,0364 y 0,0345 R, neto adverso positivo (0,075 y 0,0495) y unas 23,89 operaciones por mes, pero no pasan BH (q 0,3952). ¿De dónde? Es la señal: la misma operación con yen o Nikkei quietos deja −0,079 y −0,0339 R (p de placebo 0,0025 y 0,0025). Lo que falta es historia: 6J y NKD empiezan en 2015 y DESC tiene 75 meses. Por época el yen da t 2,98 en 2015–2021 y 0,98 en 2022–2026; Nikkei−ES −0,26 y 3,36.

## DESC A5, R por operación (1 R = desvío de 120 sesiones del tramo operado)
| Regla | Ops/mes | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| YEN_A_INDICES | 23,89 | 0,1237 | 0,0364 | 0,0873 | 0,075 | 1,19 | 0,0025 |
| NIKKEI_MENOS_ES_A_INDICES | 24,35 | 0,0956 | 0,0345 | 0,0612 | 0,0495 | 1,0 | 0,0025 |
| BONOS_PREAPERTURA_A_NQ_RTY | 8,95 | −0,0571 | 0,0461 | −0,1032 | −0,1157 | −2,46 | 1,0 |
| COBRE_A_RTY_YM | 10,93 | 0,0161 | 0,0414 | −0,0253 | −0,0372 | −0,43 | 0,0898 |
| CRUDO_A_BONOS | 11,97 | 0,0383 | 0,1711 | −0,1328 | −0,242 | −3,59 | 0,6559 |

## Qué se aprendió
- Un yen que se fortalece de noche anticipa una sesión regular floja en los índices US, y al revés; el efecto no está los días con yen quieto.
- Cuando el Nikkei se separa del ES durante Tokio, el ES tiende a acercarse en la sesión regular; más fuerte en 2022–2026.
- Bonos antes de la apertura, cobre nocturno y crudo nocturno no anticipan nada que pague el costo; crudo → bonos pierde el costo entero de ZN/ZB.

## Límites
- Sin stop; umbral por tercio superior en lugar de los ATR de las fichas.
- 6J y NKD sólo desde 2015: 75 meses DESC; la falta de significancia mensual es de potencia, no de signo.

## Sin medir
- 6J y NKD antes de 2015.
- REP de las dos de Japón (no se abre sin nominación).

Frecuencia: 23,89 y 24,35 operaciones por mes en cuatro índices.
Diagnóstico de grilla: cinco reglas fijas, cero perillas; BH sobre 5.
Episodios: YEN_A_INDICES: media +0.087 (n 1792); sin los 3 peores meses +0.124; sin los 3 mejores -0.005; peores {'201601': -23.74, '202412': -14.8, '202206': -11.66}; mejores {'202005': 20.73, '201812': 30.52, '202003': 112.76}.
K68: excluye — sesiones con empalme en cualquiera de los mercados afuera.
