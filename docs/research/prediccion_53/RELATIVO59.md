# Funding relativo y dirección en Binance
Estado: EXPLORACION. Tanda 59. Sólo DESC. Sin promoción.
Frecuencia: 40 eventos candidatos en 33 días de 11 meses DESC, 3,64 por mes. Inferior al mínimo de cuatro del brief. Seis celdas con dirección inversa, sin inferencia confirmatoria.

## Diseño
En la hora de entrada t, usar la suma de tasas de (t−16h,t−8h] y el retorno BN de t−32h a t−8h. El signo del diferencial es HL menos BN. Giro indica precio de signo opuesto, persistencia incluye cero. Comprar el signo del diferencial significa largo si es positivo y corto si es negativo. Operar una sola pata BN durante 8 h. El archivo llama inverso a esta dirección porque la hipótesis principal era ir contra el diferencial. Las dos últimas filas son coberturas por cantidad común, vendiendo la bolsa con tasa superior.

|Regla|N|Neto contra diferencial bp|Inverso neto bp|
|---|---:|---:|---:|
|3 a menos de 12 bp, giro|1396|-26,67|-3,73|
|3 a menos de 12 bp, persiste|1705|-12,87|-16,78|
|12 bp o más, giro|40|-167,88|134,55|
|12 bp o más, persiste|110|-39,02|7,19|
|Dos patas HL y BN, extremo|150|-33,21|-36,96|
|Dos patas Bybit y BN desde 3 bp|482|-27,95|-30,65|

El bruto, flujo, estrés y desglose por año de la orientación primaria están en resumen59.csv. Para extremo giro inverso el bruto es +151,21 bp, neto estresado +129,55. Los 40 eventos abarcan 17 activos. 20 positivos, mediana +4,21 bp. Media 2025 +241,46 y 2026 +27,64. Sin los tres mejores (VVV dos veces y PUMP) resulta -15,76. Los largos aportan +278,45 de media frente a +16,81 los cortos. Son desgloses posteriores, no filtros.

## Controles posteriores
Con aperturas de minutos de [Binance](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Kline-Candlestick-Data) desplazando entrada y salida un minuto, neto +132,32 bp, mediana -20,02, sin tres mejores -15,20. A cinco minutos +135,50, mediana -32,61, sin tres mejores -1,10. No son precios garantizados. El control de otra moneda a la misma hora con diferencial absoluto inferior a 3 bp y retorno previo del mismo signo más cercano obtiene +22,73 bp. Diferencia media +111,82, sin las tres mejores diferencias -9,09. No neutraliza liquidez ni volatilidad. La pista merece datos independientes, no ajustar umbrales. No usar como pata autónoma.

## Datos y límites
58 monedas del archivo privado de la tanda 53, con sesgo de selección y supervivencia. Cruce exacto por hora sin saltar huecos. Ocho pagos horarios HL por bloque de señal. Las tasas BN y Bybit se suman por vencimiento y se aproxima la hora truncando segundos. Para flujos futuros se usa mark BN de cada pago, cierre de bloque HL y cierre horario de marca Bybit. Los precios de HL son cierres de velas y los de BN y Bybit son de referencia. No se modelan liquidación, capacidad ni riesgo intrabar. Costos de 100 USD con foto posterior de la tanda 54, HL 4,5 y BN 5 bp por lado, Bybit 5,5 más 2 de barrido supuestos. El tiempo simultáneo entre monedas reduce la independencia.

Bybit público, [histórico de tasas](https://bybit-exchange.github.io/docs/v5/market/history-fund-rate) y [marcas](https://bybit-exchange.github.io/docs/v5/market/mark-kline). Las ocho monedas de la tanda 56 cubren 7656 horas cada una. No se extrapola al resto de Bybit. Desde raíz con PYTHONPATH=. ejecutar bybit59.py, relativo59.py con zip Kaggle, contraste59.py y control59.py con el mismo zip. Los CSV comprimidos contienen los eventos y tasas. Ninguna orden real.
