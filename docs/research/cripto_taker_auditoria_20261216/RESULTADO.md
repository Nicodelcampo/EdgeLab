# Auditoría de XS_TAKER_FLOW_7D_DB: universo, funding, deriva y episodios (resultado, 2026-12-16)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CRIPTO_TAKER_AUDITORIA_20261216`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/cripto_taker_auditoria_20261216.py`.

**Veredicto: SATELITE_POSIBLE: pasa todas las condiciones fijadas. El funding no juega en contra, suma. Eso habilita un satélite chico, no lo confirma: son días ya usados para elegir la señal y al lado de CRIPTO_COMBO agrega poco**

Lectura en dos preguntas: ¿gana? Sí en DESC+REP, con funding, 10 pb y deriva: 51,8 % anual, Sharpe 1,03, p 0,020; sólo Bybit, Sharpe 1,44, p 0,006. ¿De dónde? Le gana al placebo con la misma rotación (p 0,0025). Sale de la pata larga (51,9 % contra 6,8 % la corta, con funding) y de días extremos: recortando cada moneda a ±20 % diario queda 24,5 %.

## Escalera desde el original (DESC+REP)
| Versión | % anual | Sharpe | p | Meses + |
|---|---|---|---|---|
| Original, 10 pb | 45,8 | 0,91 | 0,033 | 56% |
| Sin SNDK ni SKHYNIX | 40,6 | 0,8 | 0,052 | 56% |
| Más funding real | 53,3 | 1,06 | 0,017 | 60% |
| Más deriva (prueba 1) | 51,8 | 1,03 | 0,020 | 60% |
| Prueba 1, DESC | 54,1 | 0,97 | 0,044 | 60% |
| Prueba 1, REP | 43,9 | 1,54 | 0,060 | 58% |
| Prueba 1, 40 pb | 31,1 | 0,62 | 0,099 | 44% |
| Prueba 1, un día de atraso | 32,3 | 0,74 | 0,064 | 62% |
| Prueba 1, recorte ±20 % | 24,5 | 0,84 | 0,040 | 54% |
| Sólo Bybit (prueba 2) | 51,7 | 1,44 | 0,006 | 57% |
| Prueba 2, 40 pb | 34,1 | 0,95 | 0,043 | 48% |
| Prueba 2, recorte ±20 % | 32,1 | 1,38 | 0,006 | 57% |

## Al lado de CRIPTO_COMBO, desde 2022 (posterior, no pre-registrado): Sharpe
| Peso del taker | Universo completo | Sólo Bybit |
|---|---|---|
| 0 % | 1,49 | 1,49 |
| 10 % | 1,54 | 1,59 |
| 20 % | 1,55 | 1,66 |
| 25 % | 1,53 | 1,69 |
| 50 % | 1,36 | 1,73 |

## Qué se aprendió
- Funding: suma 12,7 % por año (8,3 % sólo Bybit). La pata larga cobra porque compra monedas con funding muy negativo; una parte sale de pocas monedas (LAB, TRB).
- Acciones tokenizadas: SNDK (SanDisk) y SKHYNIX estaban en el universo. Sacarlas baja el original de 0,91 a 0,8 de Sharpe.
- También estaban en CRIPTO_COMBO, en 85 días desde 2026-05. Ahí restaban: Sharpe 1,4 con ellas y 1,49 sin ellas. Se agregaron a la lista única de exclusión y a la señal diaria.
- Episodios: sin los 3 mejores meses la prueba 1 queda en 22,7 % anual; una serie normal con la misma media y desvío daría 31,1 %. Quitar sólo los mejores meses baja a cualquiera: no es señal de fragilidad por sí solo.
- Concentración en el tiempo: en 2026 hizo 80,7 % y en 2022 −6,5 %. Antes de 2026 (desde 2022) el Sharpe es 0,71.
- Correlación mensual con CRIPTO_COMBO 0,37: no es una fuente independiente.

## Límites
- DESC y REP ya se usaron para elegir la señal entre varias; el HOLDOUT, ya abierto, dio p 0,093 a 0 pb y 0,127 a 10 pb, sin funding.
- Precios y funding de Binance. Las monedas que más aportan son chicas: no se midió si Lighter las lista ni su liquidez ahí.
- No se probó el efecto de mercado propio ni la ejecución con órdenes límite.
- La lista de exclusión es por nombre: un activo tokenizado nuevo entra hasta que alguien lo agregue.

## Sin medir
- XS_TAKER_FLOW_7D_DB con listado, precios y funding de Lighter.
- Aviso automático de activos tokenizados nuevos en el universo cripto.

Frecuencia: rebalanceo diario; rotación 0,153 por día más 0,044 de deriva; 52 meses, 60% positivos.
Diagnóstico de grilla: regla congelada, cero perillas.
K68: no aplica, sin futuros de CME.
