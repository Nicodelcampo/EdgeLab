# Huecos intradía para props (resultado, 2026-12-15)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`HUECOS_INTRADIA_PROP_20261215`, 4 pruebas). Sólo DESC+REP de A5; HOLDOUT y terminal sin leer.
Herramientas: `tools/huecos_intradia_prop_20261215.py` → `RESULTADO.json`; `tools/huecos_intradia_prop_lucid_20261215.py` → `LUCID.json`.

**Veredicto: el IBS se puede operar sin dormir posición en el corte diario y no pierde nada (CANDIDATA_PROP por la regla fijada), pero en LucidFlex 25K y 50K no mejora la cuenta. El fixing de fin de mes y el gap del domingo no pasan.**

Lectura en dos preguntas: ¿gana? H1 sí en DESC+REP (no es evidencia nueva de mercado: la señal ya estaba leída); H2 y H3 no concluyentes. ¿De dónde? H1 de la señal, por encima del control de exposición.

| Prueba | Meses | Ops | R/op | R/mes | Sharpe (IC 90 %) | t | p | BH |
|---|---|---|---|---|---|---|---|---|
| H1 IBS por sesión, neto | 186 | 1.428 | +0,152 | +0,338 | 1,04 (0,64 a 1,45) | 4,10 | <0,001 | pasa |
| H1 exceso sobre exposición | 186 | 1.428 | +0,143 | +0,323 | 0,99 (0,58 a 1,41) | 3,91 | <0,001 | pasa |
| H2 fixing de fin de mes, 6E y 6B (DESC) | 89 | 129 | +0,036 | +0,026 | 0,28 (−0,27 a 0,84) | 0,75 | 0,23 | no |
| H3 gap del domingo, 6E, 6B y GC (DESC) | 144 | 232 | +0,036 | +0,022 | 0,26 (−0,18 a 0,69) | 0,91 | 0,18 | no |

## H1: comprar 18:05, vender 16:00, repetir
- Sólo REP: +0,135 R, Sharpe 0,86, p 0,048; exceso p 0,067. Con fricción adversa: +0,135 R, Sharpe 0,92.
- Durmiendo posición daba +0,144 R y Sharpe 1,04 (`ibs_ejecucion_real_20261215`): partir la posición no cuesta nada medible (1,6 tramos por señal).
- Correlación diaria con las reglas de NQ, sólo días DESC+REP: T 0,06, R 0,02, Z 0,05, RQ5 0,08, Franklin 0,11 (hasta 0,16 contando sólo los días con IBS abierto). La cifra de `RESULTADO.json` es algo menor porque rellenó con cero los días HOLDOUT; vale la de `LUCID.json`.
- Cola: no tiene stop. Peor tramo −4,2 ATR; pérdida dentro del tramo: mediana 0,41 ATR, 5 % peor 1,63, máxima 6,1.
- Comprobado aparte con un cálculo sin los ayudantes de sesión: 400 tramos de ES, mismo signo en el 99 %.

## ¿Sirve en LucidFlex? (simulación con `lucid_plan`, diagnóstico)
Neto medio a 12 meses en USD, 3 evaluaciones a la vez, con la ventaja contraída a la mitad; entre paréntesis, con ventaja cero. Son cuentas del simulador para comparar columnas, no un pronóstico.

| Plan | Sin IBS | +1 MES | +2 MES | +1 MNQ |
|---|---|---|---|---|
| 25K, T+R ×2 | 5.075 (155) | 4.561 (−577) | 3.882 (−862) | 3.290 (−1.245) |
| 50K, T+R ×5 | 10.411 (862) | 10.234 (739) | 8.554 (−324) | 8.828 (−494) |
| 150K, T+R+Z-banda ×9 | 13.647 (−4.862) | 14.469 (−4.386) | 15.210 (−3.792) | 15.010 (−4.088) |

- En 25K y 50K resta: un MES sin stop llega a perder USD 1.626 dentro de un tramo y el piso es 1.000 o 2.000.
- En 150K suma 6–11 %, pero con ventaja cero también mejora: parte de la mejora es sólo variar el riesgo.
- Sólo IBS no sirve en ninguna: ≈ 4 señales por mes y por índice no alcanzan.
- El lugar natural es una cuenta con pérdida máxima fija del 10 % (FTMO Swing): al cerrar a las 16:00 y reabrir a las 18:05 no se paga el swap de las 17:00, que se llevaba 16–23 %. **No medido** con spread de CFD.

## H2 y H3
- H2: el signo es el esperado (bruto +0,067 ATR contra +0,008 en los demás días del mes), pero con 129 operaciones sólo se detectaba ≥ 0,087 R por mes. Sin potencia; un evento por mes no alcanza para una prop.
- H3: GC +0,116, 6E +0,060, 6B −0,042. Sólo se detectaba ≥ 0,061 R por mes. No se eligen mercados mirando esto.
- REP no se leyó en ninguna de las dos.

## Límites
- H1 es la misma apuesta que IBS_US2 e IBS en ETF: comparten el tope conjunto de 1 %. No se suma como otra estrategia.
- El spread a las 18:05 se tomó igual al canónico; en la reapertura puede ser mayor. La fricción adversa lo cubre sólo en parte.
- La serie de T, R y Z es la traducción propia en NQ, sin muestra limpia.

Frecuencia: H1 ≈ 7,7 señales por mes entre los 4 índices; H2 ≈ 1,4; H3 ≈ 1,6.
Diagnóstico de grilla: cero perillas.
K68: ventanas con empalme excluidas.
