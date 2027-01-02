# Lectura previa: cuatro pistas en datos que no las eligieron

Estado: EXPLORACION. Escrito el 2026-12-25 antes de medir. Las reglas van congeladas: no se prueba ningún otro parámetro.

**Sello.** `a5_bloque` asigna bloque a cualquier año, también antes de 2006. El repo ya usó 1990–2005 entero como «premuestra permitida» (`pre2006_ibs_temporada_20261212`), pero acá se aplica igual la máscara DESC a todos los años y símbolos. Las filas que no son DESC se tiran al leer, antes de cualquier cálculo; los indicadores se calculan sólo con días DESC contiguos.

**Aviso sobre el encargo.** La regla (1) no se puede probar entera con velas diarias: su mitad decisiva es la caída de 15:30 a 15:50 de ayer. Con diario sólo se prueba la mitad «sobreventa, comprar la apertura, vender el cierre». La regla entera necesita minutos.

| Pista | Con qué se eligió | Ya mirado sin elegir | No mirado y permitido |
|---|---|---|---|
| 1 Reversión de día | NQ, ES, YM, RTY M1, DESC 2006–2026, mejor de ~330 | EMD (+0,089) | Regla entera: DAX, CAC, FTSE, SMI, Nikkei, ASX M1 en su propia rueda. Media regla: SPY, MDY, DIA, QQQ, IWM y 9 sectores diarios hasta 2005 |
| 2 Devolución del cierre | Los mismos cuatro, mejor de 234 | EMD (+0,060); Francia, Reino Unido, Australia y Japón (bruto −0,022 a +0,034: ya fallaban) | DAX y SMI M1. Los otros cuatro se miden como repetición, no como dato nuevo |
| 3 TEMPORADA tras caída | DAX, CAC, Japón, Australia CFD 2016+, ~120 variantes | EE. UU. 2006–2026 (negativo o sin ventaja), DAX 2013–15 (−0,156) | FTSE y SMI M1 2016+; Japón M1 2011–15; índices diarios 1990–2005 (la ventana de temporada ya se vio ahí, la condición de caída no) |
| 4 RUPTURA_NY | BTC y ETH 2020–2026 M1, mejor de 436; funding, mejor de 169 | Spot 4H 2018–20 (−33 pb), 13 altcoins 15 min 2024–25, altcoins 1 h 2022–26 | BTC 2013–2019 (Bitstamp y Binance) y ETH 2016–2019 (Coinbase y Binance) a 15 min; 10 altcoins grandes 2018–2021 a 15 min; funding en altcoins 2020–21 |

## Reglas congeladas
1. Ayer IBS < 0,10 **o** (≥ 2 de 10 motivos de caída y ≥ 1 de miedo), **y** promedio 15:45–15:55 menos promedio 15:25–15:35 < −0,14 ATR(20). Comprar 1 minuto después de abrir, vender 5 minutos antes del cierre. Afuera, las ventanas se ponen a la misma distancia del cierre local y todo se mide sobre la rueda local. Miedo: último VIX de fecha anterior (ya publicado al abrir allá). En diario: comprar la apertura, vender el cierre; miedo con los motivos que existían (sin VIX3M ni VVIX).
2. Mismo movimiento de cierre, en valor absoluto > 0,14: al revés, mismas horas, los dos lados.
3. Días 10 a 45 del trimestre (por lunes de la semana) y suma de los 5 retornos previos < −1 ATR. Comprar al empezar la sesión CFD (02:05 NY Europa, 20:05 Asia), vender 15:50 NY. En diario: de cierre a cierre, que incluye la noche; es una aproximación.
4. Desde las 09:30 NY, si a las 10:30 o después (cada 30 min, hasta las 16:00) el precio sube más de 2 veces su |movimiento| medio de 14 días a esa hora: comprar a la vela siguiente; salir 17:00 o al volver a la apertura de 09:30. Con funding: sólo si el de ayer ≤ su mediana de 30 días.

## Costos
Época y hoy, ida y vuelta. ETF: 1/8 de dólar antes de 2001 y 2 pb después + 1 centavo (supuesto mío); hoy 2 pb. CFD: 1,25 × horquilla + 0,6 pb (la convención de la tanda original). Índices diarios 1990–2005: 10 pb época, 3 pb hoy. Cripto: spot 2013–2017 50 pb, 2018–2019 24 pb; hoy 12 BTC/ETH y 20 altcoins.
Altcoins, lista fija de antemano: XRP, LTC, BNB, ADA, EOS, TRX, XLM, BCH, LINK, ETC (incluye perdedoras; igual son sobrevivientes).

## Qué la haría caer
Dato principal por pista, uno solo: 1 = seis índices de afuera, regla entera; 2 = DAX + SMI; 3 = FTSE + SMI + Japón 2011–15; 4 = BTC + ETH hasta 2019.
- **Cae:** bruto ≤ placebo, o neto con costo de hoy ≤ 0 con error suficientemente chico para excluir la mitad de lo publicado.
- **Se sostiene:** neto de hoy > 0, t por día > 1,65 y p contra el placebo < 0,05, y sigue > 0 sin los 10 mejores días.
- **Débil:** todo lo demás, incluido «no hay datos para decidir».
Placebo: días DESC al azar del mismo mercado y año, mismas horas y lado, 1.000 sorteos. t sobre la suma por día. Los datos de apoyo se informan pero no cambian el dato principal.

## Contracción
Lo publicado se corrige por haber sido elegido (media condicional a haber pasado t = 2: resolver µ con E[Z | Z > 2, µ] = t) y se junta con lo no visto ponderando por inverso de la varianza. Se informa la fracción de lo publicado que conviene esperar.
