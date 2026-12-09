# Texto fuente de las 4 plantillas (AlgoTradingHub, get_strategy, revisión 1, 2026-12-09)

Estado: REFERENCIA. Copia literal para trazabilidad; la traducción a EdgeLab está en PREREGISTRO.md.

## ATH Range Breakout USDJPY (id 25360)
timezone America/New_York, on close(M1). serverMinuteOfDay = (díaSemana*1440 + horaNY*60 + minuto + 420) % 10080 % 1440.
rangeHigh/Low = priceRange(highest/lowest, 180) on M1, usados con [1]. Buy stop en rangeHigh[1] (sl rangeLow[1]) y sell stop en
rangeLow[1] (sl rangeHigh[1]) cuando 360 <= serverMinuteOfDay < 361, sin posiciones ni órdenes de ese lado y rangeHigh[1] > rangeLow[1].
Borra la orden opuesta si hay posición del otro lado; borra órdenes y cierra posiciones si serverMinuteOfDay >= 1080 o < 180.
Volumen: riesgo 100 entre entrada y stop.

## ATH Turnaround Tuesday DE40 (id 25354)
timezone America/New_York, on close(M1). Compra DEUIDXEUR a mercado si 1985 <= serverMinuteOfWeek < 2815 (lunes 09:05–22:55
servidor), bid < MA(40, 0, sma, close) on D1 y sin posiciones. Cierra si 4255 <= serverMinuteOfWeek < 10080 (martes 22:55 en
adelante). Volumen: nocional 10.000.

## ATH ATR Candle Breakout Gold (id 25357)
timezone UTC, on close(H1). candleRange = high − low de la vela H1; atrThreshold = ATR(200, sma)[1] * 2,5. Compra si candleRange >
atrThreshold, close > open y high − close <= 0,25 * candleRange: sl close*0,995, tp close*1,035. Venta espejo: sl close*1,005, tp
close*0,965. Volumen: riesgo 100 al stop. Sin control de posiciones abiertas (puede apilar).

## ATH Internal Bar Strength US100 (id 25363)
timezone America/New_York, on close(M5). IBS = (cierre M5 − sessionRange(low, 9:30, 15:50)) / (sessionRange(high) − sessionRange(low)).
Compra USATECHIDXUSD a mercado si 955 <= minutoNY < 960, rango > 0, IBS < 0,1, ATR(20) D1[1] > 0 y sin posición. Cierra en el mismo
horario si IBS > 0,5. Volumen: ATR(20) D1[1] vale 100.
