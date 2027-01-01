# Tanda 48 · Qué se mueve en Tokio y cuándo combinar señales en CL

Estado: EXPLORACION. Sólo DESC, reutilizado. [Plan y ampliaciones posteriores](IDEAS.md). Intervalos descriptivos al 95% por 10.000 remuestreos mensuales, sin corrección por búsqueda. La tanda 41 ya identificó los cruces del yen al medio. Aquí se controla la divisa, la fricción y la demora. No hay réplica independiente ni promoción.

## Tokio · aislar la divisa

[Contraste](CRUCES48.csv) de 414 pagos con los no pagos del mismo mes en fechas completas para siete pares. De 00:55 a 01:00 UTC, retornos logarítmicos del medio M1 en puntos básicos, positivos para apreciación del yen o depreciación del dólar. El control mensual puede reutilizar días posteriores y no se usa para entrar.

- Yen contra EUR, GBP y AUD, diferencial medio +1,63 pb (intervalo +1,11 a +2,19). Aportes por cruce +1,55, +1,49 y +1,83 pb.
- Dólar débil contra AUD, NZD, CAD y CHF, −0,05 pb (−0,40 a +0,27). El USDJPY sintético vía AUD da +1,62 pb a favor del yen. Es una identidad entre precios, no evidencia independiente.

Compatible con un movimiento común del yen. No identifica al comprador ni equivale a rentabilidad binaria.

### Precio de esperar

[Operaciones](FX_DIAS48.csv) y [combinaciones](FX48.csv). En USDJPY se comparan dos señales conocidas sólo tras el primer minuto. A exige que bajen al menos dos cruces JPY y B que se debilite el dólar en al menos tres de cuatro pares. Se asume disponibilidad de las aperturas M1 de 00:56. PUT por 300 s con igual peso de demoras de 2, 3, 6 y 11 s y último tick de hasta 5 s de edad. Pago hipotético 90%, empate o falta pierde. Puntas compara bid inicial con ask final de Dukascopy como estrés. La plataforma real puede liquidar distinto.

En 413 pagos con señales completas, +12,94% al medio y +1,21% con puntas. A +0,13% en 278, B −3,50% en 158 y ambas −10,94% en 96. [Demora](DEMORA48.csv) en 417 pagos sin exigir cruces, +9,92% en la tanda 46 contra +0,81% tarde. Con las ocho observaciones completas en 351 fechas, +13,00% contra +5,42%. Cambian también las demoras internas. No esperar al primer minuto para confirmar.

### Seguimiento M1 posterior

[PUT de 300 s por cruce](YEN48.csv) en 416 pagos comunes, una ausencia, con [observaciones](YEN_DIAS48.csv) y [estrés anual](STRESS48.csv). Una unidad total repartida por igual para la canasta, series dependientes. No se verificó el instante del primer tick de cada vela ni la disponibilidad de contratos.

| Cruce | Acierto con puntas | Retorno 00:55 | Con 0,5 pip adicional |
|---|---:|---:|---:|
| EURJPY | 61,06% | +16,01% | +8,25% |
| GBPJPY | 50,96% | −3,17% | −6,83% |
| AUDJPY | 58,41% | +10,99% | +2,31% |

Canasta +7,94% contra −19,37% en 1.029 controles. Cae a −7,22% en 2020–22 y a −13,68% entrando a 00:56 en todo DESC. EURJPY, elegido tras comparar, da +3,33% en 2020–22 con intervalo −14,83 a +21,67%. Con medio pip adicional pierde en cada uno de esos años. Entrando a 00:56 pierde 5,46% en todo DESC. Prioridad de datos: ticks EURJPY bid/ask con marca UTC subsegundo alrededor de 00:55 y comparación prospectiva con demo, incluido pago, rechazos y precio efectivo.

## CL · primera perforación

[Reglas y cruces](CL48.csv), [sesiones](CL_DIAS48.csv). Sin empalmes del SDK. 2.415 eventos de 2.469 sesiones, 29 sin perforación, 15 incompletas y 10 ambiguas o sin datos. Se exige cobertura previa de al menos 90%, apertura de NY completa y primera perforación sin tocar ambos extremos. Cierre dentro o justo al nivel implica reversión, fuera implica continuación. Entrada siguiente, salida tras 120 minutos, un micro equivalente con CL y costo adverso MCL de USD 7,351. Se comparan inversa y azar con igual duración. El volumen repartido uniformemente entre ticks de cada vela es una aproximación. El cuerpo corto con volumen alto no prueba absorción efectiva.

| USD netos por operación | Todas | A posible absorción | B volumen bajo | A y B |
|---|---:|---:|---:|---:|
| Continuación | −7,79 | −3,33 | −8,61 | −17,70 |
| Reversión | −5,11 | −6,80 | −6,20 | −9,61 |

[Unión posterior](UNION48.csv) sin filtros de volumen en días 1–4. En todo DESC, 318 operaciones, +5,20 USD brutos y −2,15 netos. Desde 2023, 63 operaciones, +24,08 brutos y +16,73 netos (intervalo +0,05 a +36,45), +2,13 sin cinco mejores, +9,38 al doble de costo y −16,39 netos en días 5–25. [Por año](ANUAL48.csv), excluir 2026 deja +8,95. Antes de 2020 perdió 6,54 netos y durante 2020–22 perdió 7,78. La media reciente reúne apenas 1,5 operaciones por mes en los tres años completos de DESC y el corte ya se conocía. No incorporar a la canasta.

## Reproducción

Usar EDGELAB_DATOS y TICKS45 de la tanda 45 y CRUCES48 apuntando a los recortes M1 de la 41. Conservar FX_DIAS47.csv. Ejecutar en esta carpeta python estudio48.py, python seguir48.py, python auditar48.py y python -m pytest -q test_48.py. Las tasas de los CSV son fracciones. Las celdas sin muestra o sin cinco observaciones para retirar quedan vacías.
