# Re-evaluación de los candidatos vivos con las reglas nuevas (2026-12-12)

> **Corrección (2026-12-12, `RECONCILIACION_POTENCIA_IBS.md`):** las potencias de IBS de esta tabla están mal. La REP de las
> cuatro celdas ya la leyó el lote 7, así que sólo queda el forward, y la corrida en mundos con el efecto de la cartera da **23 %**
> para la familia (no 0,76). Las demás potencias usan la misma aproximación con t mensual y sobreestiman: sirven para ordenar.

Insumo para el lote 7 de la segunda ronda (PR 211). No mide nada nuevo: sólo DESC y lo ya leído, sin abrir REP.
Datos en `reevaluacion_candidatos.json`; la cuenta está en `reevaluar_candidatos.py` (se corre con la ruta del JSON de salida).

## Reglas que se aplican

1. **Confirmación F24 + q 0,08** (`ADOPCION.md`): REP más 24 meses de forward de una sola mirada, BH a q 0,08.
   La regla vieja (E0) es REP sola a q 0,10.
2. **Puerta de costo con bruto propio** (`ENMIENDA_PUERTA_BRUTO_DESC.md`, PR 224): sigue sólo si el bruto medido en
   nuestro dato DESC es al menos 2 veces el costo. El bruto del paper no cuenta.
3. **Transferencia a clase hermana:** qué instrumentos de la misma clase siguen sin probar.

## Cómo se calcula la potencia

Potencia de una celda (k = 1, como `potencia_replica` de MDE-A1): t esperado en confirmación
= t neto DESC × √(meses de confirmación / meses DESC); potencia = Φ(t esperado − z₁₋q).
Meses REP = meses DESC × 2/7 (A5). F24 suma 24 meses. Si la REP de esa celda ya se leyó para una regla hermana,
no cuenta: queda sólo el forward. La columna «recorte 50 %» supone que el efecto real es la mitad del de DESC
(el t de DESC sale de una selección y suele estar inflado). Con varias celdas en el mismo BH la potencia es algo menor.

## Tabla

| Candidato | t neto DESC (meses) | Potencia E0 q 0,10 | Potencia F24 q 0,08 | F24 con recorte 50 % | Bruto vs costo (dato propio) | Hermanos sin probar |
|---|---|---|---|---|---|---|
| IBS canasta ES/YM/RTY/EMD | 3,07 (129) | 0,64 | **0,76** | 0,36 | pasa en las 4 (5,3 a 13,6) | DAX; NQ bajo la regla nueva |
| IBS ES | 4,01 (129) | — (REP con linaje) | 0,63 (sólo forward) | 0,29 | 7,7, pasa | — |
| IBS EMD | 2,08 (129) | 0,43 | 0,51 | 0,24 | 5,9, pasa | — |
| IBS RTY | 1,90 (129) | 0,40 | 0,46 | 0,23 | 13,6, pasa | — |
| IBS YM | 1,60 (129) | — (REP con linaje) | 0,24 (sólo forward) | 0,14 | 5,3, pasa | — |
| Gotobi USDJPY 03:00 JST | 2,73 (~96) | 0,57 | 0,72 | 0,34 | 2,3 a px 115, ≈1,8 a px 150: **no pasa hoy** | EURJPY, GBPJPY, AUDJPY |
| Donchian oro con acierto | 1,88 (129) | — (REP leída) | 0,28 (sólo forward) | 0,16 | sin bruto separado | ninguno (26 futuros ya sin efecto) |
| Reversión de racha en oro K10 | 0,78 (129) | 0,19 | 0,19 | 0,13 | pasa | SI, HG |
| Extremo 10 con tendencia en oro | 0,77 (129) | 0,19 | 0,19 | 0,13 | pasa | — |
| Reversión tras shock, metales y CL | −2,45 | — | — | — | pierde | — |
| Hueco de CME en cripto | −0,67 (bruto) | — | — | — | bruto −0,69 %/evento | — |
| Pre-FOMC fuera de índices | 1,59 (130) | 0,33 | 0,38 | 0,19 | neto +6 pb, bruto sin separar | (índices ya en papel) |
| Carry de funding en perpetuos (CFC3) | NO_REPETIR | — | — | — | — | — |
| CRIPTO_COMBO (papel) | confirmado HOLDOUT A5 | no aplica | no aplica | — | pasa a 25 pb | — |
| Carril 2 (papel) | confirmado HOLDOUT A5 | no aplica | no aplica | — | pasa en micros | ZN/ZF: neto Sharpe 0,13 con 3 pb, **no pasa** |
| Gaussian H4 V137 | REP sin potencia | — | — | — | 1,4: **no pasa** | — |
| Última media hora ES/NQ (LETF) | mecanismo sin edge neto | — | — | — | 0,7–1,0: **no pasa** | — |

Notas de la tabla:
- ES e YM ya tuvieron REP leída para la regla hermana X1D (IBS<0,10 con día completo, `F-IBS-DIA-COMPLETO-B`).
  Esa REP no es limpia para la regla del lote 6. La canasta de 0,64/0,76 supone REP limpia; la versión honesta
  confirma RTY y EMD con REP + forward y ES e YM sólo con forward.
- Los meses DESC del gotobi salen de 468 operaciones a unas 34 por año (ADENDA_V4); el bruto en porcentaje es fijo
  y el costo en JPY crece con el cuadrado del precio, así que el cociente baja como 1/precio.
- «Reversión de metales» se leyó como las reversiones de oro y metales del lote 6. Lo que de metales está en papel
  (estacionalidad de metales y energía dentro de PRIMAS_CANASTA) ya confirmó y no necesita confirmación nueva.

## Lista priorizada para el lote 7

1. **IBS (familia):** la REP ya se leyó en el lote 7; la confirmación es sólo por forward de 24 meses (23 % con MDE-A1). Congelarla
   una vez con horizonte 24 y seguirla en la cartera con su freno; no hay REP que gastar.
2. **IBS en DAX, sólo DESC:** el único hermano de índice sin probar con dato en T1. Si pasa la puerta de costo,
   se suma a la confirmación del punto 1 en el mismo congelamiento.
3. **Cruces del yen en DESC (EURJPY, GBPJPY, AUDJPY):** el gotobi tiene potencia (0,72) pero no pasa la puerta de
   costo al precio de hoy. No gastar REP de USDJPY. Medir los cruces en DESC con su costo propio; sólo el que pase
   2× costo va a confirmación. Las tablas están corriendo en Kaggle.
4. **Pre-FOMC fuera de índices:** separar el bruto antes de cualquier REP; con 0,38 de potencia no conviene gastarla.
5. **Donchian oro:** seguir en forward; nada que hacer en el lote 7.

Se descartan para el lote 7: reversiones de oro del lote 6 (potencia 0,19 aun con la regla nueva), reversión tras
shock en metales y CL, hueco de CME, CFC3, el hermano ZN/ZF de Carril 2, Gaussian V137 y la última media hora.
CRIPTO_COMBO y Carril 2 siguen en papel sin cambios.
