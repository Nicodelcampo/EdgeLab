# Trabado, amplitud y doble pico en temporalidad mayor: no conviene seguir

Estado: EXPLORACION, sólo días DESC, 2026-12-27. Dos vueltas, cada una escrita antes de medir (`IDEAS.md`). Miradas: 66 variantes y 36 cortes.
Frecuencia: de 1 a 55 operaciones por mes según la variante; la mejor, 1,5.
Lectura en dos preguntas: ¿gana neto? No: 18 de 66 variantes a favor y la mejor no le gana al azar (t 2,76, p 0,13). ¿De dónde sale? De nada propio: lo único que asoma es comprar índices tras una caída, que ya se conocía.

16 futuros, sesiones enteras, de 1 a 20 sesiones, en ATR diario y con costo.

| Familia | Variantes | t mediano | Neto mediano |
|---|---|---|---|
| A. Seguir un movimiento grande tras 20 a 120 sesiones trabadas | 40 | −0,9 | −0,066 |
| B. Doble pico en velas diarias | 8 | +0,7 | +0,054 |
| C. Sólo amplitud | 10 | −1,9 | −0,091 |
| D. Aguantar las operaciones nocturnas después de las 16:30 | 8 | +0,2 | +0,006 |

- **El mercado trabado no anticipa nada** en días ni semanas.
- **La mejor es aguantar el doble pico 5 sesiones** (+0,29 ATR, 223 operaciones, t 2,8). Gana en las dos épocas, pero parte de una regla que acaba de fallar en REP y HOLDOUT, son dos metales que se mueven juntos y no supera al azar.
- **El doble pico diario** a 20 sesiones da +0,31 (t 1,9), con 12 de 16 mercados a favor. No alcanza.

## Ir en contra de un día grande
Seguir un día grande con amplitud pierde con t −5,6, pero casi todo es costo. En contra, el bruto es +0,048 (t 3,0) y el neto +0,006 (t 0,4).

| En contra, una sesión | Ops | Bruto | Neto | t neto |
|---|---|---|---|---|
| Índices, comprar tras caída | 1.684 | +0,108 | +0,071 | 2,0 |
| Índices, vender tras suba | 1.551 | +0,055 | +0,015 | 0,4 |
| Sin índices | 4.709 | +0,025 | −0,020 | −1,3 |

Es la reversión de índices que ya cubren IBS_US2 y las reglas de miedo.

## Qué sigue
Nada en esta familia. Archivos: `mayor.py`, `contra.py`; `MAYOR.csv`, `CONTRA.csv`, `RESUMEN.json`.
