# Cripto intradía nuevo: ruptura alcista en horario de Nueva York

Estado: EXPLORACION (sólo DESC; nada está confirmado).
Variantes: 436 (123 + 66 + 59 + 94 + 51 en EXP1-5, 36 del candidato, 5 de cierre, 2 mezclas).
Datos: BTC/ETH M1 2020-2026 (1.358 días DESC), top 25 PIT en 4H desde 2020-10, 13 altcoins a 15 min 2024-2025, spot 4H 2018-2020. Costo ida y vuelta: 12 pb BTC/ETH, 20 pb altcoins, más funding.

## Queda: RUPTURA_NY_ALCISTA (BTC y ETH)
Desde las 9:30 NY, si el precio sube más de 2 veces su movimiento medio de 14 días a esa misma hora, comprar; salir a las 17:00 o si vuelve a la apertura de las 9:30.
- 370 operaciones, 6,6 por mes. Bruto 48,5 pb, neto 36,0 pb. Sharpe 1,28; 2022+ 1,25; 2024+ 1,11; sin los 3 mejores meses 0,58. 5/7 años a favor (2020 −1,9 %, 2023 −0,5 %). Caída máxima 12,8 % a 1x.
- p 0,007, pero q 0,15 contando todo lo mirado: no pasa.
- 27 vecinos: todos positivos, media 1,03, mínimo 0,47. Esa media es mejor expectativa que 1,28.
- Placebo de días al azar a las mismas horas: bruto 2,5 pb, p 0,0025 (su stop es fijo de 1,2 %, no el de la regla). Subir sin romper la zona: bruto 6,9 pb, neto −5,5.
- La hora importa: largos con ancla entre 8:00 y 12:00 dan positivo, y de 14:00 a 20:00 negativo. En altcoins 4H sólo el ancla 12 UTC gana (bruto 70 pb, Sharpe 0,68, t 1,2). Son los mismos días: no es réplica independiente.
- Costo: 20 pb → 1,00; 30 pb → 0,65. Entrar 15 min tarde: 1,11 (sin stop y 60 min tarde: 0,32).
- Correlación: IBS10 mensual −0,02 (corregida el 2026-12-30, K86: decía 0,18 porque contaba también los días sin aviso); FC84 diaria −0,10. Con FC84 en los mismos días, Sharpe 2,10 → 2,64 (2 partes de riesgo a 1).
- Cuenta HyroTrader sola: P(cobrar en 12 m) 0,27 como máximo con ventaja a la mitad. No alcanza; sirve como segunda pata.
- Versión CME (sólo BTC, costo tipo MBT de 5 a 8 pb, 9:30-16:30): Sharpe 1,1-1,2, pero 2024+ sólo 0,3-0,4. ETH solo: 1,30 y 1,51 en 2024+.

En contra: en spot 2018-2020 la forma 4H de la regla no funciona (BTC/ETH −33 pb neto, t −1,1). Puede ser cosa del mercado con flujo institucional de EE. UU., pero es una explicación posterior al dato.

## Se descarta
- Hora del día y fin de semana sin condición: ninguna franja de 2 h paga 12 pb; la mejor, 16-18 NY, 11 pb brutos.
- Máximos y mínimos de 5, 10 y 20 días: q > 0,8.
- Fijación de ETF 15-16 NY y seguir el fin de semana hasta el lunes: nada, y el fin de semana es negativo desde 2024.
- Cascada de todo el mercado (compra del top 25 tras caída conjunta): atractiva en 2020+ (120-280 pb netos, Sharpe 0,9-1,3), pero en spot 2018-2020 da negativo o cero con salida a 24 h, y son 1-3 eventos por mes. Mismo final que S3.
- Ruptura de BTC para comprar altcoins, residuo extremo de una altcoin contra el mercado, liderazgo del NQ y continuación tras CPI, NFP y FOMC: sin ventaja neta suficiente.
- Lado corto de la ruptura: 4,5 pb netos en BTC/ETH y negativo en altcoins.

## Qué sigue
Si se confirma, congelar BTC+ETH con los valores redondos de arriba. Un año de REP da un t esperado cercano a 1,3 (potencia cerca de 40 %; menos de 20 % con medio efecto): sola no justifica gastar la lectura; conviene junto a FC84.

Reproducir, en orden: `panel.py`, `exp1.py` a `exp5.py`, `candidato.py`, `cierre.py`. La carpeta `_cache` se borra y `panel.py` la rehace.
