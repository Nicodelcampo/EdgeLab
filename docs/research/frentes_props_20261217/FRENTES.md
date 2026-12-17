# Frentes para props después de la integración (2026-12-17)

Estado: DECISIÓN DE RUMBO (sin pruebas gastadas; sólo `movimiento` y `potencia`, que no miran ganancias).

Pedido de Nico: operar en props porque el capital propio es chico; diversificar swing + intradía; ideas ortogonales; él baja datos de NT8 o JForex.

## Lo medido hoy
- **Movimiento contra costo** (`python -m edgelab movimiento`, DESC, 03:00–15:55 NY): índices (NQ, ES, YM, RTY), GC, CL, NG, 6E, 6B dan "hay lugar" en todas las ventanas (bruto necesario 0,03–0,28 sd). SI, HG y 6B dan "justo" en 09:30–10:30 y 14:00–15:55. ZN y ZB, "justo" en todas. HG:SI y 6E:6B, "justo". EMD no se puede medir: falta su spread (K33).
  Lectura: el costo ya no es lo que frena a casi ningún mercado; lo que falta es una señal. La puerta de costo no filtra.
- **Antecedentes**: el intradía de futuros CME está muy minado (M1_INTRADIA 551 pruebas, U1 millones de celdas, SOM/ORB/VWAP en NO_REPETIR). Otra regla de indicador sobre las mismas velas rinde poco.
- **Cripto S3 (rebote tras liquidación)**: `NOTA_POTENCIA_REP_20261217.md`. Con t 1,0 en 39 meses, 12 meses de REP dan 16–23 % de potencia. Agregar meses de 2019–2020 sube la muestra ~40 %, no ×4: no la confirma. Queda como pista; no se gasta lectura.
- **Cuenta prop**: ya medido. IBS en FTMO Swing NO_APTA (`ftmo_swing_sin_swap_20261216`), cripto en HyroTrader NO_APTA (`cripto_prop_hyro_20261215`), IBS en LucidFlex no mejora la cuenta (`huecos_intradia_prop_20261215`). Lo que sí cobra en Lucid es T+R(+Z) de NQ.

## Qué sigue (orden)
1. **Spreads medidos que faltan** (los baja Nico con el AddOn `EdgeLabSpreadNoEquity`, mismo procedimiento que el 17-12): 6J, MCL, MHG, NKD, SIL, EMD, M2K, QG; contrato vigente antes de 2026-10-01 (por ejemplo 09-26, 27-jul a 18-ago). Con eso se reemplazan los últimos estimados de `costos_canonicos.json` y quedan evaluables EMD (índice medio), M2K, NKD (Asia) y los micros de energía y metales.
2. **Ortogonalidad, no más reglas de indicador.** Candidatas con mecanismo distinto al IBS y a T/R: NKD y EMD como mercados nuevos, valor relativo ya descartado, 6J. Cada una pasa por `buscar` y `movimiento` antes de pre-registrar.
3. **Cuenta**: cuando aparezca una pata nueva con DESC+REP positivo, `python -m edgelab cuenta` con T+R como base; la pata entra sólo si mejora el cobro a 12 meses con la ventaja a la mitad.
