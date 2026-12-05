# METASIMU_FUTUROS: el motor en 14 futuros ajustados por roll no concluye (Sharpe 0,15, t 0,51) (resultado, 2026-12-05)

Estado: RESULTADO — EF3, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (1 prueba, `METASIMU_FUTUROS`).
- Datos: DESC+REP de A5, orígenes 2010–2025, 144 meses. HOLDOUT A5 y TERMINAL sin leer.
- Herramienta: `python tools/metasimu_futuros_20261205.py construir razon|ninguno` y `correr` → `RESULTADO.json`.
- Universo: 798 estrategias reales (28 series × reglas del generador fechado).

## Primario
| Variante | Sharpe | t | Timing t | Series / clases distintas por origen |
|---|---|---|---|---|
| **V3-T (prueba)** | **0,15** | **0,51** | 0,74 | 7,9 / 4,3 |
| V2_ref | 0,24 | 0,84 | 0,99 | 6,3 / 4,2 |
| *Universo ETF (motor_v3_20261130)* | *0,66* | *2,30* | — | *8,2 series* |

**Veredicto pre-registrado: NO_CONCLUYENTE** (Sharpe > 0, t < 1,645; potencia previa 0,45–0,77). No se abre el HOLDOUT A5 ni se pasa a forward.

## Sensibilidad K68 (sin ajustar el roll)
V3-T 0,12 (t 0,42) y V2_ref 0,15. Ajustar el roll no le quita ventaja al motor: no la tenía por la deriva del contrato.

## Diagnóstico de mecanismo (descriptivo, todo DESC+REP)
Sharpe neto mediano de las reglas por clase y temporalidad:

| Clase | D1 | H1 |
|---|---|---|
| Índices EE. UU. | +0,05 | −0,61 |
| Bonos | −0,16 | −2,52 |
| Divisas | −0,06 | −0,92 |
| Metales | −0,09 | −1,01 |
| Energía | −0,05 | −0,95 |

- **Las reglas H1 del generador pierden por costo en todas las clases.** En bonos, la fricción de ZN/ZB a 1 h es mayor que el movimiento
  que capturan.
- **Las D1 rondan cero.** Las mejores son la reversión de corto plazo en índices: IBS en NQ (0,90) y ES (0,77), RSI2, D7, Turnaround
  Tuesday y VOL_PANIC en NQ. Es la familia de Carril 2, que ya está confirmada por su cuenta. Las siguen TSMOM126 en GC (0,62) y alguna
  regla suelta de energía.
- **Por qué rinde menos que con ETF:** la ventaja del motor V2 venía de reglas que en el universo ETF tenían prima propia (fin de mes en
  Tesoros de corto plazo, sectores, tendencia de bonos y oro en ETF con su carry). En futuros, el generador no ofrece reglas con ventaja
  neta fuera de la reversión en índices. Elegir cada año entre reglas de media ≈ 0 no crea ventaja.
- **Cartera del origen 2026** (descriptiva): IBS en NQ/ES/YM, RSI2 en NQ, TSMOM126 en GC y SI, EMA20/100 en 6E, TOM en ZN, Donchian 48 en
  GC H1 y NR_BO en YM.

Diagnóstico de grilla: sin grilla; dos variantes declaradas. 798 estrategias reales. Por origen se eligen 10, de 6–8 series y 4 clases.
Episodios: retorno de V3-T por origen entre −2,6 % (2010) y +5,1 % (2019); 7 de 16 orígenes positivos.

## Qué cambia
- **El motor no multiplica estrategias por sí mismo:** sólo reparte el riesgo entre lo que el generador le ofrece. La palanca no es sumar
  clases (N efectivo), sino reglas con ventaja neta en cada clase.
- **Siguiente:** alimentar al motor con mecanismos que tengan prima propia en futuros, en vez de reglas técnicas genéricas: fin de mes en
  ZN/ZF, tendencia de baja rotación en metales y energía con salida semanal, Carril 2 completo, y los bloques nativos que pasen su placebo
  (paso 2 del plan). Las reglas H1 genéricas salen del universo de futuros: con los costos canónicos no pagan.
- **El MetaSimu vigente** (universo ETF, V3-T 0,66) sigue en su forward sin cambios.

Aporte al referente: descarta con números que pasar el motor a futuros multiplique estrategias rentables por diversificar clases. Ubica la
restricción en la materia prima: el generador sólo tiene ventaja neta en la reversión de índices.
