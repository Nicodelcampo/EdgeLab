# Rotación y macro (MOTOR_V2, MACRO_RP, MVC1): ¿sirven dentro de la sesión? ¿mejora la versión swing?

Estado: EXPLORACION (sólo DESC, 2008–2026; nada confirmado; ~5.836 variantes contadas; ninguna pasa BH)

Reglas de cálculo: señal con el cierre de ETF anterior a la sesión; ningún retraso cruza huecos de bloque (se acorta al inicio del tramo DESC);
costo de `edgelab/costos.py` más medio spread extra a las 18:30 (medido en ES, NQ, YM y GC; supuesto en el resto); empalmes afuera; placebo = calendario de la señal corrido.

| Pregunta | Variantes | Resultado |
|---|---:|---|
| Macro como lado o filtro de índices (12 estados × 3 plazos, giros, choques) | 1.656 | Seguir la macro pierde: 0 de 180 positivas, Sharpe mediano −1,12. Invertida también pierde. No sirve como lado |
| Filtro sobre IBS10 (incluido arriba) | 216 | IBS sólo con crédito débil (HYG/IEF 21 ruedas < 0): Sharpe 1,01 contra 0,78 en los mismos días disponibles, pero en 2022+ da 0,02 y baja a 0,9 días/mes. No resuelve el problema actual de IBS |
| Pares NQ/YM, NQ/RTY, ES/RTY, ES/NQ por tasas, crédito o cíclicos | 696 | Bruto ≈ 0, dos costos: 2 de 696 positivas |
| Bonos, oro, crudo, euro, yen, cobre con señal macro cruzada | 1.152 | Estados lentos: casi todas negativas. Sólo quedan choques grandes (yen, crudo, bonos) |
| Comprar índices con macro débil (voto de 4) | 250 | Con 21 ruedas 0,50; con 30 y 42, ≈ 0; sin días IBS10, ≈ 0,2. Descartada |
| Refugio tras choque de la bolsa | 1.176 + 700 + 125 + 24 | **Yen: única pista.** Bonos: bruto alto, el costo se come la mitad. Oro: nada |
| Swing tipo MVC1 / RP4: rotación, bandas, caja, volatilidad objetivo | 30 + 17 | Ninguna mejora distinguible (ver abajo) |

## Pista: el yen devuelve el día después de un choque de la bolsa
Regla: si el retorno diario de SPY de ayer fue de 2 desvíos o más (60 ruedas previas), operar 6J a favor de ese signo (SPY sube → compra yen; SPY cae → vende yen)
de 18:30 a 15:55 NY, stop 1,5 ATR20 de 09:30–15:55. Razón: el flujo a refugio se pasa de largo y se deshace al bajar la urgencia.

| | |
|---|---|
| Operaciones | 163; 1,13 por mes; 59 % ganadoras |
| Bruto / costo / neto | +0,288 / 0,037 / +0,251 R (con costo doble +0,215) |
| Sharpe | 0,78 (IC90 0,45 a 1,12); sin los 3 mejores meses 0,64; 2022+ 0,79 |
| Épocas | 2008–12 0,43; 2013–17 1,00; 2018–21 1,07; 2022–26 0,79; 14 de 19 años a favor |
| Vecinos | 24 de 24 positivos (umbral 1,75 a 2,5; desvío 20 a 120), Sharpe 0,45 a 0,84 |
| Placebo | p 0,005 (el mínimo posible con 200 corridas) |
| p por meses / corregida | 0,007 / 0,053 contra el mejor de 140 familias clase × choque × signo; q BH 0,6–0,7 en el total |
| Controles | La reversión propia del yen sin choque de la bolsa no paga (−0,016 R con 1 desvío). Con 1 desvío de SPY el efecto cae a +0,051 R. El segundo día no paga |
| Junto a IBS10 | correlación mensual 0,04; IBS10 solo 0,84, los dos 1,10 en Sharpe |
| Riesgo | peor mes −2,4 R, caída máxima −4,6 R |

Dudas: poca frecuencia (no llega a 4 por mes sola); se encontró mirando miles de variantes y el máximo corregido queda en el borde; usa el contrato 6J entero
(≈ USD 660 por R); entre 1 y 1,5 desvíos el efecto no crece parejo. Potencia baja en REP por la cantidad de operaciones: calcularla antes de pedir lectura.

## Swing
- Reconstrucción sólo con DESC (faltan TIP, UUP, SLV y USO; plazos hasta 63 ruedas): sirve para comparar variantes, no para medir la original.
- Tendencia: base −0,08; bandas 20 y 50 % −0,25; volatilidad objetivo −0,17; sin SHY/IEI −0,04; rebalanceo mensual 0,34 (10 ruedas: 0,09). Bajar rotación con bandas no ayuda y con rebalanceo lento sí: no es una mejora consistente.
- Curva/crédito: base 0,36; banda 50 % 0,47; volatilidad objetivo 0,07. Diferencias dentro del ruido (|t| < 1,5 en las cuatro contrastadas).
- Series originales publicadas, filas DESC, sin restar caja: MVC1 0,40, con volatilidad objetivo 60–120 ruedas 0,52–0,55; RP4 baja de 0,32 a 0,21; MVC4 no cambia (0,58 a 0,52–0,55). La cartera pasiva 1/volatilidad da 0,33.

Queda: el yen tras choque de 2 desvíos como satélite. Se descarta el resto.
Scripts: `paso1_matrices.py` a `paso7_contraste.py`; `macro.py` define los estados. MOTOR_V2 no se volvió a correr: su caché no está en esta PC y no hay series diarias guardadas.
