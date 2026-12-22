# Verificación 1: FC84, retroceso en tendencia, yen tras choque, ZB→CL

Estado: EXPLORACION (sólo DESC; nada confirmado). Unas 85 mediciones de control con código propio; ninguna se usó para elegir.

| Candidato | Bruto → neto recalculado | Sharpe (2022+; sin 3 mejores meses) | Veredicto |
|---|---|---|---|
| FC84 cripto | +40,8 → +35,8 % anual a 1x, 20 pb | 2,10 (igual; 1,67) | SE_SOSTIENE |
| Retroceso en tendencia ETF | neto +1,07 % anual con el tamaño chico | 0,98 (0,48; 0,83) | DEBIL |
| Yen tras choque de SPY | +0,288 → +0,251 R, 163 ops | 0,83 (0,79; 0,68) | SE_SOSTIENE, como satélite |
| ZB víspera → CL | +0,068 → +0,040 ATR, 732 ops | 0,70 (0,96; 0,51) | DEBIL |

- FC84: serie diaria idéntica a la del agente (correlación 1,00). Atraso de 24 h: 1,99. Baja a 1,04 con volumen ≥ USD 150 M (2026: −12,6 %) y a 0,96 con ventana de 7 días. Sin funding, 1,35. No se verificó la cuenta HyroTrader.
- Retroceso: con retroceso gana 1,9 pb por día y activo a riesgo igual contra 0,7 del resto de la tendencia (p 0,039 sin corregir). Alfa sobre "siempre en tendencia" t 2,2; desde 2022, t 1,2.
- Yen: todos los corrimientos de calendario (2.997) quedan por debajo (p 0,0003). Con el choque medido en ES: +0,196 R, Sharpe 0,82. Entre 1 y 2 desvíos no hay nada (−0,014 R). Alfa sobre "revertir la bolsa en ES" t 2,6. Correlación con IBS10 de ES 0,0. Sólo 1,2 operaciones por mes.
- ZB→CL: mi calendario conserva 176 sesiones más (casi todas lunes y martes) y quedan 10/16 años a favor, no 14/16. 2019+ 0,25; comprar CL 0,27; MCL 0,47; umbral 0,6: 0,22; con ZN 0,19.

No se encontró uso de futuro ni filtro DESC mal hecho en los cuatro. Orden: `v1_etf.py`, `v0_m1.py <tmp>`, `v2_fut.py <tmp>`, `v3_extra.py <tmp>`, `v4_cripto.py`.
Los empalmes usan el detector del repo; costos de `edgelab/costos.py`; el resto es propio.
