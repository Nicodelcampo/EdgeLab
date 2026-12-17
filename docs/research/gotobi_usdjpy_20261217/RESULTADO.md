# Gotobi en USDJPY: compra hacia el fixing de Tokio en días de pago, con bid/ask real (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`GOTOBI_USDJPY_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/gotobi_usdjpy_20261217.py`.

**Veredicto: REPLICA según el criterio fijado, pero no se opera: la ganancia está en 2016–2021 y desde 2022 es casi cero. La versión que cierra dentro del día no pasa DESC**

Lectura en dos preguntas: ¿gana? La regla congelada, sí: DESC 0,0924 R por operación, Sharpe 0,99, p 0,008 (BH 0,025); REP 0,1893 R, p 0,075. La intradía (0,0127 R, p 0,31) y las fechas nuevas (0,0301 R, p 0,29), no. ¿De dónde? De los días de pago: la misma compra en los demás días hábiles da −0,0217 R en DESC y −0,0799 R en REP (p de placebo 0,0025 en las dos). No es deriva del dólar ni reloj diario.

## Pruebas, en R por operación (1 R = 0,5·ATR20)
| Regla | Ops | Bruto | Costo | Neto | Sharpe | p | p placebo |
|---|---|---|---|---|---|---|---|
| G1 congelada, DESC | 217 | 0,1304 | 0,038 | 0,0924 | 0,99 | 0,008 | 0,003 |
| G1 congelada, REP | 55 | 0,2275 | 0,0382 | 0,1893 | 1,11 | 0,075 | 0,003 |
| G2 intradía, DESC | 266 | 0,0633 | 0,0506 | 0,0127 | 0,19 | 0,308 | 0,020 |
| G3 fechas nuevas, DESC | 141 | 0,0677 | 0,0375 | 0,0301 | 0,21 | 0,287 | 0,090 |

## Revisión posterior de G1 (no pre-registrada)
| Corte | Ops | Bruto | Neto | t |
|---|---|---|---|---|
| 2016–2021 | 150 | 0,2451 | 0,2006 | 3,53 |
| 2022–2026 | 122 | 0,0332 | 0,003 | 0,07 |
| 2022–2026, DESC | 97 | 0,0548 | 0,025 | 0,5 |
| 2022–2026, REP | 25 | −0,0507 | −0,082 | −1,23 |
| REP sin la mejor operación | 54 | 0,1299 | 0,0916 | 1,35 |
| Todo, sin días de Fed | 266 | 0,1348 | 0,0976 | 3,17 |

## Qué se aprendió
- La mejor operación de REP (+5,47 R) es del 2016-12-15: la entrada cae una hora antes de un anuncio de la Fed. Sin ella REP queda en 0,0916 R, t 1,35.
- La mitad del bruto se gana entre las 03:00 de Tokio y la reapertura de las 18:00 NY: entrando a las 18:05 NY el bruto baja de 0,1304 a 0,0633 R y el costo se lo lleva.
- Es independiente del IBS: correlación diaria −0,007, mensual 0,078.
- Cuánto ayuda una fuente así: en FTMO dos pasos (ventaja a la mitad, vol 20 %) la probabilidad de cobrar en 12 meses pasa de 35% con el IBS solo a 48% con la mezcla. Está inflado por 2016–2021 y aun así no llega a 50 %.

## Límites
- El corte en 2022 se eligió después de ver los años: es una advertencia, no una prueba. Igual alcanza para no operarla.
- G1 cruza las 17:00 NY: no sirve en cuentas que exigen cerrar el día (Lucid) y en CFD lleva swap, que no se midió.
- Comisión y deslizamiento son estimados (1,2 pip); el spread es de Dukascopy, no de FTMO.
- No se quitaron los feriados japoneses.

## Sin medir
- Gotobi 2003–2015 en REP (sólo bid, en Kaggle): poco útil mientras esté apagada desde 2022.
- Gotobi en cruces del yen (EURJPY, GBPJPY, AUDJPY).

Frecuencia: G1 2,97 operaciones por mes en DESC y 2,5 en REP; 0,2747 R por mes en DESC.
Diagnóstico de grilla: reglas fijas, cero perillas.
Episodios: media +0.112 (n 272); sin los 3 peores meses +0.142; sin los 3 mejores +0.072; peores {'202603': -2.57, '201701': -2.17, '201705': -1.78}; mejores {'201708': 2.29, '202003': 2.95, '201612': 6.32}.
K68: no aplica, spot sin contratos.
