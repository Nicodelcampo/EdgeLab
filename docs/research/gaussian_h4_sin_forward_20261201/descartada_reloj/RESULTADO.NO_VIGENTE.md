# GAUSSIAN-H4 sin forward: resultado (2026-12-01)

Estado: RESULTADO — campaña EF4 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (v3; 4 pruebas en el contador global, familia
`EXTERNAS_ESCALA_A5`).
- **Datos:** 8 mercados no accionarios (M1 Dukascopy, 2003/2011/2012/2019 → 2026-09-29), bloques DESC + REP de A5.
- **Sellado:** HOLDOUT A5 y terminal sin abrir.
- **Herramienta:** `python tools/gaussian_h4_sin_forward.py ops|ops_rty|leer` → `RESULTADO.json`.

## Pruebas (BH q 0,10 sobre 4)
| Prueba | n | t (por día) | Veredicto |
|---|---|---|---|
| C1-V136 transferencia, R neto | 8.334 | −4,95 | no pasa |
| C1-V137 transferencia, R neto | 2.425 | −1,47 | no pasa |
| C2-V136 regla − control de exposición | 8.334 | +2,61 | **pasa** |
| C2-V137 regla − control de exposición | 2.425 | +3,08 | **pasa** |

**Lectura pre-registrada: la confianza BAJA** (C1 con R neto ≤ 0 en las dos).

## Qué dice
- **La señal es real y se transfiere en BRUTO.**
  - V137: R bruto +0,067 (V136: +0,037), con 7 de 8 mercados positivos en bruto.
  - Le gana a una dirección fija con las mismas entradas: t 3,1 y 2,6. El control da ≈ 0.
  - Positiva en DESC y REP y en las dos mitades (hasta 2014 / desde 2015).
- **Pero no paga los costos fuera de los índices.**
  - La fricción mediana es 0,085 R por operación, contra 0,03–0,05 R en NQ/ES/YM/GC.
  - Neto: V137 −0,032 y V136 −0,062. Con costos ×2, −0,13 y −0,16.
  - Sólo petróleo, euro y yen quedan con neto positivo en V137 (+0,03 a +0,07). Eso es elegir después de mirar: no se usa.
- **RTY (cercano, descriptivo):** V137 bruto +0,051, neto +0,012 (196 operaciones). V136 neto −0,038.
- **Decaimiento:** el bruto baja de la primera a la segunda mitad (V137 0,087 → 0,057), como en Carril 2 fuera de muestra.

## Alcance de la muerte (exacto)
- **Muere:** «Gaussian Trend H4 (V136/V137, salida genérica 3R/1R/tope) como estrategia NETA fuera de los índices de EE. UU. y el oro».
- **No muere:**
  - el mecanismo, que se transfiere en bruto y supera al placebo;
  - la versión en NQ/ES/YM/GC/RTY, donde la fricción relativa es menor y el neto sigue chico pero positivo en V137.

  Para esa versión, lo que falta es N (la REP no tiene potencia), no otra prueba.
- **Para que sea operable**, el margen bruto tiene que superar ≈ 0,1 R de fricción: más recorrido por operación (salida distinta). Eso es
  una regla NUEVA: pre-registro propio, no ajuste de ésta.

## Enmienda durante la corrida (antes de leer)
- El piso de 0,5 puntos de `emitir_espaciadas` anulaba el stop en FX y metales baratos (riesgo constante 0,5). Lo detectó el chequeo de
  fricción ≈ 0.
- Se corrigió con precio escalado: misma regla, ver §2b del pre-registro. Las operaciones previas se borraron sin leer su R.
- **Señal para todo el catálogo externo:** este piso existe en las 16 traducciones. En instrumentos de precio bajo, cualquier uso
  futuro debe escalar.

Aporte al referente: primera confirmación sin forward con potencia real sobre un candidato externo. La señal de tendencia H4 es genuina
(transfiere y vence al placebo), pero no es un edge neto fuera de los índices. Eso evita invertir en desplegarla multi-activo y deja el
problema concreto: ganar recorrido por operación frente a la fricción.
