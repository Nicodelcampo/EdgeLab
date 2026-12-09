# MOTOR_V3C: sin las series con saltos de roll ni H1, el motor baja de 0,45 a 0,22, pero el selector le gana al azar del mismo pozo (resultado, 2026-12-08)

Estado: RESULTADO — EF2, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia `MOTOR_V3C`, 1 prueba). DESC+REP de A5, orígenes
2010–2025, 144 meses. HOLDOUT A5 y TERMINAL sin leer. Datos: `RESULTADO.json`, `SERIES_MENSUALES.csv`. Herramienta:
`tools/motor_v3c_20261208.py` (43 s).

## Qué se corrigió
- **K68:** el caché del motor (`datos_v2`) arma ES, NQ, YM, RTY, EMD y GC desde M1 NT8 **sin ajustar el roll**. Fuera del pozo.
- **H1:** todas las series H1 fuera (CME H1 sin ajustar, Dukascopy, DAX sin costo canónico).
- Quedan 39 ETF D1 y canastas: 467 estrategias reales menos en el pozo.

## Resultado
| Serie (exceso de caja, mensual) | Sharpe | t | Retorno medio por mes | % meses + | Años + |
|---|---|---|---|---|---|
| V3-T (como estaba) | 0,452 | 1,57 | +0,111 % | 59 % | 14/16 |
| **V3-C (corregido)** | **0,223** | **0,77** | +0,055 % | 53 % | 11/16 |
| V3-C, componente de timing | 0,265 | 0,92 | +0,059 % | 52 % | — |
| Hermanos NULO_SIM (dirección al azar, mismas ventanas) | −0,138 | −0,48 | −0,023 % | 48 % | — |
| Hermanos NULO_DIR (mismo lado, momento al azar) | −0,108 | −0,38 | −0,016 % | 53 % | — |
| Selección al azar del mismo pozo y topes (200) | media −0,233; p95 0,208 | — | — | — | — |

- **La mitad de la ventaja medida de V3-T venía de las piezas con artefactos:** IBS en NQ y ES sin ajustar, y H1. La caída (−0,23) supera
  el umbral de 0,15: por la regla pre-registrada, **el forward del motor queda a medio tamaño hasta 12 meses de forward.**
- **El selector sí agrega:** elegir al azar 10 piezas del mismo pozo con los mismos topes da −0,23 de media; V3-C queda arriba del 95,5 %
  de esos sorteos (p 0,045). El pozo solo no gana: lo que gana es elegir.
- **Contra sus placebos hermanos** V3-C está +0,33 a +0,36 de Sharpe arriba, pero la prueba pareada mensual no llega a 0,10 (p 0,19 y 0,15).
- **Cartera V3-C del origen 2025:** EMA 20/100 y Donchian 50 en SHY; TOM en IEI y TIP; martes en XLK y EWS; TSMOM 126 en UUP y FXE; D7 en
  XLK; retroceso a la SMA 20 en TLT. Es casi toda tasas cortas, dólar y calendario.

Lectura en dos preguntas: Pregunta 1 TRIAJE (Sharpe 0,223, IC 90 % −0,22 a +0,69, MDE 0,61; los meses se usaron para diseñar el motor);
Pregunta 2 EXPOSICION por la regla (p dirección 0,19, p momento 0,15), con el selector arriba del azar del mismo pozo (p 0,045);
decisión `TRIAJE` → el motor sigue en forward como V3-C, a medio tamaño.

Frecuencia: 10 piezas D1 con rotación anual, +0,055 % de retorno en exceso por mes, t mensual 0,77, 53 % de meses positivos, 144 meses
(sin R: el motor se mide en retorno de cartera con 10 % de volatilidad objetivo).
Diagnóstico de grilla: sin grilla; una configuración (el selector de V3-T) sobre el pozo corregido; 8,2 activos distintos por origen.
Episodios: años positivos 11/16; peores 2018 (−2,7 %), 2015 (−2,5 %) y 2023 (−2,4 %); mejores 2020 y 2022 (+3,6 %).

## Qué implica
- **El 0,84 del HOLDOUT A5 de V2 también incluía esas series** (mismo caché). No se puede volver a leer ese holdout con el pozo corregido:
  la apertura de la familia ya se usó. La confirmación del motor corregido es su forward.
  **Superado el 2026-12-09:** con HOLDOUT-A6 firmado, la ventana se releyó por integridad (A6-1, relectura 2, informativa):
  V3-C da 1,10 en esos 51 meses ([RESULTADO_HOLDOUT_A6.md](RESULTADO_HOLDOUT_A6.md)); el medio tamaño de acá se mantiene.
- El motor que se transfiere al experimento de «2 meses → 3ro» es V3-C.

Aporte al referente: se sacó del motor una ventaja que era artefacto de datos (mitad del Sharpe) y se midió que el selector agrega sobre el
azar del mismo pozo; el forward sigue con el motor limpio y a medio tamaño.
