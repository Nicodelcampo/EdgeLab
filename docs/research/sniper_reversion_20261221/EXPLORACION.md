# IBS con entrada fina: qué aporta de verdad (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar sniper_reversion_20261221`; tabla en `TABLA.md`, contraste pareado en `contraste.py`.

- **Qué se miró:** 34 variantes (5 entradas finas con stop de 0,5 ATR, 1 ATR o estructural, contra la fija, en la sesión entera y desde las 09:30) y 10 reglas del contraste.
- **Rescata el stop ajustado.** Giro tras una caída de 0,5 ATR, hasta 3 disparos, stop de 0,5 ATR: +0,252 R netos por día de señal, Sharpe 0,79, 4/4 mercados, +0,168 R desde 2022. La entrada fija con el mismo stop: +0,002 R, Sharpe 0,01. Diferencia pareada por mes: p 0,009.
- **Lo que suma es volver a entrar, no el momento de la primera entrada.** Con un solo disparo queda en +0,019 R (p de la diferencia 0,42).
- **No le gana a operar sin stop:** −0,04 ATR por mes contra la fija sin stop (p 0,80). Con stop de 1 ATR rinde casi lo mismo que sin stop (−0,01 ATR por mes) y el peor mes pasa de −2,7 a −1,8 ATR.
- **El stop estructural (bajo el mínimo de la barrida o del giro) no sirve:** el riesgo queda entre 0,08 y 0,28 ATR y el costo se come todo.
- **Lectura:** sirve para llevar IBS a una cuenta prop, donde el stop es obligatorio. No multiplica la ventaja. Tres disparos de 0,5 ATR arriesgan 1,5 ATR en el día.
- **Falta:** comparar con reentradas sin disparador (volver a entrar a los X minutos del stop) para saber si el giro aporta algo por sí mismo.
