# GAUSSIAN-H4 sin forward: resultado (2026-12-01)

Estado: RESULTADO — campaña EF4 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (v3; 4 pruebas en el contador global, familia
`EXTERNAS_ESCALA_A5`).
- **Datos:** 8 mercados no accionarios (M1 Dukascopy de SQX, hasta 2026-09-29), bloques DESC + REP de A5. HOLDOUT A5 y terminal sin abrir.
- **Herramienta:** `python tools/gaussian_h4_sin_forward.py ops|ops_rty|leer` → `RESULTADO.json`.
- **Corrida anterior:** descartada por un error de reloj en 5 mercados; ver `descartada_reloj/MOTIVO.md`. El veredicto era el mismo.

## Pruebas (BH q 0,10 sobre 4)
| Prueba | n | t (por día) | Veredicto |
|---|---|---|---|
| C1-V136 transferencia, R neto | 8.520 | −4,30 | no pasa |
| C1-V137 transferencia, R neto | 2.409 | −0,60 | no pasa |
| C2-V136 regla − control de exposición | 8.520 | +2,13 | **pasa** |
| C2-V137 regla − control de exposición | 2.409 | +3,15 | **pasa** |

**Lectura pre-registrada: la confianza BAJA** (C1 con R neto ≤ 0 en las dos).

## Qué dice
- **La señal es real y se transfiere en BRUTO.**
  - V137: bruto +0,085 R (V136: +0,045), con 7 de 8 mercados positivos (el bono, con 2019+, ≈ 0).
  - Le gana a una dirección fija con las mismas entradas: t 3,15 y 2,13. El control da ≈ 0.
  - Positiva en DESC y REP y en las dos mitades.
- **No paga los costos fuera de los índices.**
  - Fricción mediana ≈ 0,09 R por operación, contra 0,03–0,05 R en NQ/ES/YM/GC.
  - Neto: V137 −0,013 y V136 −0,054. Con costos ×2, −0,11 y −0,15.
- **Decae:** el bruto de V137 baja de +0,143 (hasta 2014, neto +0,063) a +0,058 desde 2015 (neto −0,049). Es el patrón de publicación y
  difusión que ya se vio en Carril 2.
- **RTY (descriptivo):** V137 bruto +0,051, neto +0,012 (196 operaciones).

## Alcance de la muerte (exacto)
- **Muere:** «Gaussian Trend H4 (V136/V137, salida genérica 3R/1R/tope) como estrategia NETA fuera de los índices de EE. UU. y el oro».
- **No muere:** el mecanismo, que se transfiere en bruto y le gana al placebo; ni la versión en índices/oro, que sigue viva y sin potencia.
- **Para que sea operable** hace falta más recorrido por operación frente a ≈ 0,09 R de fricción. Eso es una regla nueva, con
  pre-registro propio.

## Enmiendas
- **Antes de leer, el piso de 0,5 puntos:** `emitir_espaciadas` pone 0,5 puntos de piso al stop. Anulaba el stop en FX y metales baratos.
  Se corrigió escalando el precio (pre-registro §2b). Afecta a TODO el catálogo externo en instrumentos de precio bajo.
- **Después de leer, el reloj:** 5 símbolos venían en UTC. Se corrigió el dato, no la regla; el veredicto no cambió.

Aporte al referente: primera confirmación sin forward con potencia real sobre un candidato externo. La señal de tendencia H4 es genuina,
pero no es un edge neto fuera de los índices; eso evita desplegarla multi-activo.
