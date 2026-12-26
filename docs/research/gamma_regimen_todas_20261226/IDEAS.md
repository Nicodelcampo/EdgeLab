# Gamma de los dealers: dónde se puede aplicar (escrito antes de medir)

Pedido: `Reel_DhTKww1hVBv_Gamma_Regimen_GEX.md`. El reel no trae estrategia; trae un estado del mercado. Con gamma positiva el precio debería revertir; con negativa, seguir y moverse más.
Ya medido en el repo: gamma baja anticipa días más amplios, no la dirección; como filtro de T, R, A20, RQ5 y de paredes en NQ no pasó; IBS10 ganó **más** con gamma negativa, al revés del reel. Falta: gamma cero bien calculada y todas las estrategias a la vez.

**Datos.** Cadenas completas de SPY y QQQ (2008 a dic-2025), foto de las 16:05. Calls suman, puts restan. Gamma cero: se revalúa la gamma de cada contrato con el precio corrido entre −12 % y +12 % y se busca el cruce más cercano (el programa viejo `edgelab/gex/reconstruct_daily_gex.py` acumulaba por strike: no es lo mismo). Se usa siempre la foto del día anterior a la sesión.
NQ usa QQQ; ES, YM y RTY usan SPY. Metales, energía, divisas y bonos usan SPY y se informan como control: no debería haber mecanismo.

**A. ¿El estado predice cómo se mueve el día?** Rango, tendencia (|cierre − apertura| / rango) y autocorrelación de 15 minutos, en ES y NQ, con y sin controlar por VIX.
**B. Todas las estrategias** de `docs/estrategias/` y las 472 de la memoria. Estado: precio al entrar arriba o abajo de gamma cero; y gamma neta en tercios de su último año. Predicción escrita: las que compran caídas mejoran con gamma positiva; las rupturas (ORB_NQ, RUPTURA_PREVIA) con negativa. El resto, sin predicción.
**C. Reglas propias del archivo**, una variante cada una: rechazo de pared con gamma positiva, y ruptura de gamma cero o de la pared de puts con gamma negativa.

Controles del archivo: gamma cero corrida ±0,5 %, foto de otra fecha, VIX en lugar de gamma, por mitades de años. Sólo DESC. Pasa lo que mejora por operación, le gana a esos controles y se repite en las dos mitades, contando todo lo mirado.
