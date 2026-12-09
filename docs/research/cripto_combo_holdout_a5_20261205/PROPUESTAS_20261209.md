# Cartera cripto (CRIPTO_COMBO 1D + 4H): propuestas para profundizar (2026-12-09)

Estado: PROPUESTA (no corrida). Base: F-CRIPTO-COMBO-AL-LIBRO (HOLDOUT A5 Sharpe 1,47 taker, 1,58 post-only, 1,00 con 40 pb; pre-2021
spot 2,28; z combinado 4,06). Lo que falta según su propio acta: tamaño y costos reales; el TERMINAL (≥ 2026-10-01) sigue sellado.

Descriptivo nuevo (no cuenta como prueba): en los 39 meses DESC comunes 2021–2026 la serie mensual del combo (taker) correlaciona
**−0,30 con la canasta IBS** y **+0,06 con Donchian-GC**. Sharpe en esos meses: combo 1,72, canasta 0,12, Donchian-GC 0,91.

1. **TERMINAL del combo congelado (prioridad 1).** Bajar los perpetuos de Binance 2026-10-01 → hoy a la carpeta sellada (sin leer acá),
   y correr una sola vez el combo congelado con el protocolo de apertura (`holdout_apertura`, acta, plan de potencia con ~2–3 meses:
   no decide solo; se encadena con un e-proceso semanal en forward). Da el primer dato real de tamaño.
2. **Paper con post-only.** La ventaja depende de los costos (taker 1,47 → 40 pb 1,00). Medir el fill maker real (el autor midió 92 %
   en simulación) y el slippage del rebalanceo diario/4H en Binance testnet o cuenta chica, antes de dimensionar.
3. **Gestión de riesgo pre-registrada en DESC+REP y evaluada en TERMINAL:** volatilidad objetivo de la cartera (escalar a 15–20 % anual
   con la vol realizada de 30 días) y corte por drawdown; hoy el MDD del HOLDOUT es −$1.653 sobre $10k sin control.
4. **Cartera multi-frente:** combo cripto + canasta IBS + Donchian-GC en igual riesgo. Correlaciones −0,30 / +0,06 / +0,10; con 39 meses
   el combo domina y la mezcla no sube el Sharpe (1,66 contra 1,72), pero baja la dependencia de un solo mercado. Pre-registrar pesos
   fijos (igual riesgo) y leerlo sólo en forward.
5. **Pata intradía (baja prioridad):** Donchian-ETH escalado tiene acierto en bruto (+0,20 R) pero no paga taker; sólo con salidas
   maker y costo medido. No se propone correr hasta tener el costo de (2).
