# ATH-PLANTILLAS lote 2: texto fuente (AlgoTradingHub, `get_strategy`, 2026-12-09, revisión 0)

Estado: REFERENCIA. Resumen literal de la descripción oficial de cada plantilla; la traducción operativa está en `PREREGISTRO_LOTE2.md`
y en `tools/ath_lote2.py`. Ids de la plataforma entre paréntesis.

- **IBS US500 (25365) / US30 (25364):** a las 15:55 NY mide dónde cierra la última M5 en el rango de la sesión 09:30–15:50; compra si
  < 0,20; cierra en un chequeo posterior con IBS > 0,5. Sin stop ni objetivo; 100 por ATR20 diario.
- **IBS JP225 (25366) y canasta (25367, incluye JP225):** sin datos de JP225 → no medidas.
- **Turnaround Tuesday US100 (25355) / US30 (25356):** desde el lunes 01:05 hora servidor (NY + 7 h) compra la primera vez que el
  precio está bajo la SMA diaria de 9 (US100) o 25 (US30); cierra el martes 23:10 servidor. Una por semana; sin stop ni objetivo.
- **Turnaround Tuesday DE40 (25354), Range Breakout DE40 (25361):** sin datos de DAX → pendientes.
- **Go Long US100 (25359):** 18:05–22:30 servidor compra una vez que el precio hace nuevo máximo del día; cierra a las 22:30.
- **RSI + EMA Confluence (25358, US100 H4 desde 18:00 NY):** RSI14 < 30 y vela entera bajo EMA200 → buy stop 0,25 sobre el máximo
  (vale una vela); stop en el otro extremo, objetivo 1 × rango; corto simétrico.
- **Friday Range Monday Short (25353, US100 M5):** si el máximo del viernes no superó al del jueves y la primera vela RTH del lunes
  abre dentro del rango del viernes, vende al cierre; stop 0,1 × ATR14 D1 y objetivo 1 × ATR14 desde la apertura; cierra 16:00.
- **TJR Asian Session Sweep (25352, US100 M5):** rango Asia 22:00–03:00 NY; en Londres (03:00–08:00) espera el barrido de un lado y la
  ruptura de estructura en contra; stop en el extremo de Londres, objetivo el otro lado de Asia; sin entradas desde 07:00; cierra 08:00.
- **4H FU Retest US500 (25362, M15 NY):** ventana 06:00–10:00 barre el rango 02:00–06:00 y cierra del otro lado; 10:00–14:00 entra en el
  primer retroceso a la mitad del lado; stop 4 × ATR14, objetivo 0,5 × stop; una por día.
- **Donchian Channel Scalper (25351, XAUUSD):** M1 cierra sobre/bajo el canal de 175 H1; stop 0,5 %, objetivo 1 %, trailing 0,1 % desde
  +0,5 %; el lado queda bloqueado hasta cruzar el medio del canal.
- **ATR Expansion (25349, XAUUSD H1 UTC):** rango > 2,5 × ATR120 y cierre en su 20 % extremo; stop 1 %, objetivo 2 %.
- **Range Breakout USDJPY (25360), Daily Range Breakout (25350, USDJPY):** a la espera de los datos JForex 2016–2022.
