# Entrada intradía dentro de una señal diaria: piloto (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar sniper_piloto_20261221`; tabla en `TABLA.md`.

- **Qué se miró:** 27 variantes (IBS, C2_VZ y prima del Nasdaq × entrada fija y 8 disparadores), hasta 3 disparos, stop de 0,5 ATR.
- **IBS (reversión): la entrada fina ayuda.** Con ese stop la entrada fija da 0,00 R; giro, barrida y precio bajo el VWAP, +0,13 a +0,15 R. La ruptura no sirve.
- **C2_VZ (compresión): estorba.** La entrada fija (+0,097 R) le gana a los ocho disparadores.
- **Prima del Nasdaq: indiferente.** La barrida (+0,138 R) queda cerca de la fija (+0,127 R).
- **Sola, ninguna entrada sirve:** en los días sin señal las 24 celdas dan entre −0,05 y −0,14 R. La dirección la pone la señal diaria.
- **Qué sigue:** `sniper_reversion_20261221`.
