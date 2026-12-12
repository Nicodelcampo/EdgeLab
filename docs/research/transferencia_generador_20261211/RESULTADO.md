# TRANSFERENCIA_GENERADOR: resultado en DESC (2026-12-11)

Estado: RESULTADO — EF3 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas, familia `TRANSFERENCIA_GENERADOR`, registro
global línea 909). Sólo sesiones **DESC** de A5 (`3060` sesiones, `68` tramos); REP sin tocar; nada de HOLDOUT, EMBARGO ni desde la sesión
2026-10-01 (filtro por tramo al leer el parquet y `assert` por sesión en cada vela y en cada evento).

Corrida: notebook privado de Kaggle `nicolasbuttaro/edgelab-transferencia-generador-20261211` (versión 1, sin internet, un solo dataset
adjunto: `edgelab-nt8-m1-futuros`), texto generado por `tools/kaggle_transferencia_20261211.py` (md5 `2ae6ae8c3b9556993efabe6cdaab72d3`,
commit `df30d619`), `133 s`. [RESULTADO.json](RESULTADO.json) es la salida completa; `EVENTOS.csv.gz` (los `1689` eventos y sus placebos)
quedó en la salida del notebook: el proxy de esta sesión no deja bajarlo, se trae con `tools/datos.py` o desde la página del notebook.

Unidad: retorno con tamaño por volatilidad (w = clip(0,10 / vol20, 0,25, 2)), en puntos básicos (pb) por evento; neto con la fricción
ida y vuelta de `costos.py`.

## 1. Las dos canastas
| Prueba | Mercados | Fechas | Neto pb/fecha (t) | Bruto pb/fecha (t) | Placebo pb | Exceso sobre placebo (t) | Sharpe mensual | N efectivo | Ganancia de varianza |
|---|---|---|---|---|---|---|---|---|---|
| TESOROS_FIN_MES_LARGO | 12 | 109 | **−13,1 (−2,02)** | −10,0 (−1,55) | −0,5 | −12,5 (−1,84) | −0,56 (144 m) | 4,37 | 2,34 × |
| PRE_FOMC | 8 | 81 | **+6,0 (1,59)** | +10,3 (2,75) | −4,8 | +10,8 (2,82) | +0,48 (130 m) | 5,03 | 3,47 × |

Lectura en dos preguntas: TESOROS_FIN_MES_LARGO → pregunta 1 `NO_GANA` (Sharpe −0,565, t −1,96, p 0,975, IC90 [−0,99, −0,11] entero bajo
lo útil 0,3; MDE 0,61), pregunta 2 `EXPOSICION` (p dirección 0,974, p momento 0,952; la exposición equivalente rinde 0,124), decisión
**`DESCARTAR`**. PRE_FOMC → pregunta 1 `NO_CONCLUYENTE` (Sharpe 0,481, t 1,58, p 0,0565, no pasa BH con q 0,10 en familia de 2 porque
p > 0,05; IC90 [0,014, 0,923]; MDE 0,645), pregunta 2 `ACIERTO` (p momento 0,002, p dirección 0,0575; la exposición equivalente rinde
−0,051, peor que la regla), decisión con prior económico **`FORWARD_REGLA`**.

- TESOROS: la regla de fin de mes de los bonos **no se transfiere**: en renta variable y metales el tramo antepenúltimo → último día va en
  contra (ES −23,6, YM −24,3, EMD −22,0, SI −21,7 pb, t ≈ −2,1 a −2,4) contra placebos de 2 sesiones cercanos a 0. Sólo las divisas
  (6E +10,6, 6B +11,9; t ≈ 1,3) van a favor. No se propone el lado opuesto: sería elegir por el resultado.
- PRE_FOMC: lo que paga es el lado y el momento, no la deriva: el placebo con la misma tenencia en días sin FOMC pierde −4,8 pb, la
  canasta gana +6,0 pb neto. La fricción se come el 42 % del bruto (10,3 → 6,0); en tasas se come todo (ZN bruto +0,1 → neto −6,9; ZB
  +4,5 → −3,7).

## 2. Por mercado (descriptivo, no prueba; no se nomina ninguno por su máximo)
| Mecanismo | Mercado | n | Neto pb (t) | Bruto pb | Placebo pb | Contraído pb | P(>0) |
|---|---|---|---|---|---|---|---|
| PRE_FOMC | 6E | 81 | +11,5 (2,13) | +13,8 | −4,0 | +11,4 | 1,00 |
| PRE_FOMC | 6B | 78 | +15,9 (2,34) | +19,6 | −5,5 | +12,4 | 1,00 |
| PRE_FOMC | CL | 75 | +13,5 (1,44) | +15,4 | −2,5 | +7,9 | 0,96 |
| PRE_FOMC | HG | 61 | +9,7 (1,11) | +13,4 | −6,9 | +5,8 | 0,93 |
| PRE_FOMC | NG | 78 | +2,3 (0,27) | +6,4 | −5,1 | +5,3 | 0,89 |
| PRE_FOMC | SI | 79 | +1,4 (0,20) | +6,0 | −4,7 | +3,8 | 0,84 |
| PRE_FOMC | ZB | 68 | −3,7 (−0,58) | +4,5 | −6,9 | −3,5 | 0,13 |
| PRE_FOMC | ZN | 81 | −6,9 (−1,32) | +0,1 | −6,1 | −4,6 | 0,06 |
| TESOROS | 6B | 101 | +11,9 (1,28) | +15,4 | −4,5 | +9,1 | 0,97 |
| TESOROS | 6E | 106 | +10,6 (1,29) | +13,0 | −4,6 | +8,9 | 0,97 |
| TESOROS | CL | 93 | +6,4 (0,54) | +8,2 | +2,1 | +2,1 | 0,59 |
| TESOROS | NQ | 106 | −10,4 (−1,11) | −7,6 | +7,3 | −16,0 | 0,00 |
| TESOROS | RTY | 44 | −8,1 (−0,55) | −6,7 | −0,1 | −16,5 | 0,00 |
| TESOROS | GC | 70 | −9,3 (−0,87) | −6,2 | −1,4 | −13,2 | 0,01 |
| TESOROS | HG | 72 | −17,1 (−1,21) | −13,4 | −7,9 | −14,8 | 0,00 |
| TESOROS | NG | 87 | −20,9 (−1,59) | −16,9 | −7,8 | −16,0 | 0,06 |
| TESOROS | SI | 91 | −21,7 (−2,09) | −17,3 | −4,5 | −16,2 | 0,00 |
| TESOROS | EMD | 106 | −22,0 (−2,16) | −19,7 | +0,6 | −18,1 | 0,00 |
| TESOROS | ES | 106 | −23,6 (−2,24) | −19,8 | +3,1 | −18,3 | 0,00 |
| TESOROS | YM | 106 | −24,3 (−2,43) | −21,7 | +4,7 | −18,5 | 0,00 |

Contracción mercado → clase → mecanismo (bayes empírico): PRE_FOMC μ +4,7 pb (se 4,6), clases FX +13,2, Energía +7,4, Metales +4,7,
Tasas −5,6; TESOROS μ −7,7 pb (se 7,9), FX +11,2, Energía −6,7, Metales −16,0, Renta variable −18,4. La varianza entre clases es chica
frente al error (τ² ≈ 2·10⁻⁶ y 6·10⁻⁷), así que cada mercado se encoge entre 70 % y 90 % hacia su clase.

Frecuencia: TESOROS_FIN_MES_LARGO 7,56 operaciones/mes en 12 mercados, −0,008 de retorno/mes (−0,001 por operación), t mensual −1,77, 33 %
de meses positivos, 144 meses. PRE_FOMC 4,62 operaciones/mes en 8 mercados, +0,003 de retorno/mes (+0,001 por operación), t mensual 1,65,
36 % de meses positivos, 130 meses (cerca del 38 % de los meses no tiene comunicado y cuenta 0). (Unidad: retorno con tamaño por volatilidad, no R.)

Diagnóstico de grilla: no aplica, cero perillas: 2 reglas congeladas tomadas del libro; lo único libre fue qué mercados entraban, fijado
en el pre-registro por «nunca mirados».

Episodios: TESOROS media −0,001 por operación (n 1088), sin los 3 peores meses −0,001, sin los 3 mejores −0,001; peores 2007-02, 2014-01,
2025-07; mejores 2023-07, 2012-06, 2020-06. PRE_FOMC media +0,001 (n 601), sin los 3 peores +0,001, sin los 3 mejores +0,000; peores
2018-08, 2026-03, 2012-06; mejores 2024-07, 2024-11, 2008-10. PRE_FOMC depende de sus 3 mejores meses (2008-10 sólo aporta +0,10): es la
debilidad que hereda del origen (sin top-5 su t bajaba a 0,21).

## 3. Lo que esto dice del generador (el motivo de la prueba)
- **La transferencia sí agrega N**: N efectivo 4,4 de 12 mercados y 5,0 de 8; la canasta tiene 2,3 y 3,5 veces menos varianza que un
  mercado solo. Es el número que pedía el plan del generador: con la misma historia, cada mecanismo se mide con ≈ 4–5 veces más información.
- **No agrega efecto**: de 2 mecanismos del libro, uno se cae al transferirse y el otro queda donde estaba en el origen (no concluyente,
  con fuente de acierto). Tasa observada 0 de 2 GANA; 1 de 2 sigue a forward.
- La clase importa más que el mercado: en los dos mecanismos el signo lo pone la clase (divisas a favor en ambos, tasas y renta variable
  en contra donde no son el origen). Para el próximo lote conviene transferir por clase y no mercado por mercado.

Aporte al referente: primera medición del generador de transferencia con datos reales: cuantifica la información que agrega (N efectivo
≈ 4–5, varianza 2,3–3,5 × menor), descarta la transferencia de fin de mes de los Tesoros a otros 12 futuros y deja PRE_FOMC en 8 mercados
nuevos como candidata a forward con fuente de acierto y potencia baja, todo sin abrir REP ni HOLDOUT.
