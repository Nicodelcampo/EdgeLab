# DONCH-TRANSFER: resultado (2026-12-09)

Estado: RESULTADO. Pre-registro `PREREGISTRO.md`; herramienta `tools/ath_donch_transfer.py`; detalle `RESULTADO_{DESC,REP}.json`,
`OPS_*`. Paridad con la plataforma: `PARIDAD_XAUUSD.md` (7/10 exactas, 10/10 mismo lado y ruptura). k de V = 0,352 (en GC equivale a
0,50 % en la mediana).

## DESC (BH q 0,10 sobre 31)
- **Nominada: sólo C-V-ETHUSDT** (+0,55 R, n 41, IC +0,39/+0,71, supera a los dos placebos). V-GC +0,099 R (p 0,018, placebos p 0,00)
  queda fuera del corte de BH (0,0065) — es la misma señal del oro con otra escala, no un lugar nuevo.
- **Futuros fuera del oro: no transfiere.** 26 de 26 pruebas sin efecto o negativas: el bruto suele ser levemente positivo (+0,02…+0,09
  R) y los costos lo dan vuelta. Negativas con IC entero bajo 0: EMD, SI, NG, ZB (V), ZN (V), YM (V). Coincide con Turtles fuera del oro.
- **BTC:** L −0,27 y V +0,05, sin potencia (n ≈ 45, MDE 0,4–0,6). ETH L −0,36.

## REP (una vez)
| Prueba | n | meses | R neto | p | MDE | placebos (p) | Lectura |
|---|---|---|---|---|---|---|---|
| C-V-ETHUSDT | 17 | 4 | −0,097 | 0,65 | 0,56 | 0,43 / 0,55 | SIN_POTENCIA, no replica en signo |

## Lectura
- **El Donchian es una regla del oro.** En el resto de los futuros, tal cual o escalado, no paga los costos. Donde más se beneficia
  EdgeLab de ella no es en otros instrumentos sino **en la cartera**: su serie mensual en DESC correlaciona +0,09 con la canasta IBS y +0,05
  con IBS-NQ; Sharpe anual DESC canasta 0,81, Donchian-GC 0,56, mitad y mitad 0,90 (descriptivo, no cuenta como prueba).
- **Cripto: sin respuesta todavía.** ETH escalado fue lo mejor del tamiz con 14 meses, pero 4 meses de REP (17 operaciones) no tienen
  potencia y salieron negativos. Con velas de 15 min de 2024-01 → 2025-11 no se puede decidir: hace falta el M1 de BTC/ETH 2017–2026.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: C-V-ETHUSDT, Pregunta 1 SIN_DATOS (REP de 4 meses, menos de 12); Pregunta 2 EXPOSICION (placebos de REP p 0,43 / 0,55); `decidir` → `TRIAJE`. Los futuros fuera del oro no llegaron a REP (sólo DESC) → `TRIAJE`.

Frecuencia: 4.25 ops/mes, -0.411 R/mes (-0.097 R/op), t mensual -0.36, 50 % de meses positivos, 4 meses (C-V-ETHUSDT, REP).

Frecuencia: 2.93 ops/mes, +1.611 R/mes (+0.550 R/op), t mensual 5.07, 93 % de meses positivos, 14 meses (C-V-ETHUSDT, DESC); V-GC en DESC: 2.83 ops/mes, +0.280 R/mes, t 2.07, 130 meses.
