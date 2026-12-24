# Verificación de 4 candidatos (código propio)

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin usar; nada confirmado). Controles y vecinos mirados: unos 125, sin elegir nada.
Los cuatro se reproducen con código propio. No se encontró uso de futuro que cambie un resultado.

| Candidato | Bruto | Neto | Sharpe | Sin 3 mejores meses | 2022+ | Veredicto |
|---|---:|---:|---:|---:|---:|---|
| Mezcla CRIPTO_COMBO + FC84 | no medido para COMBO | 42,3 % anual a 19 % de vol. | 2,21 | 1,43 | 2,21 | DEBIL: no se prueba que mejore a COMBO (p 0,10) |
| Retroceso en tendencia, futuros 18:30 | +0,287 R/mes | +0,246 | 0,71 | 0,50 | 0,33 | DEBIL: 27 vecinos promedian 0,39; pierde 2022-2024 |
| Rebalanceo de fin de mes en índices | +0,266 ATR | +0,239 | 1,02 | 0,90 | 1,74 | SE SOSTIENE en DESC; 30 meses con operación, 0,67 días por mes |
| Oro sigue sesión china | +0,116 R | +0,071 | 0,58 | 0,35 | 1,39 | DEBIL: hasta 2021 Sharpe 0,26; no es propio del cierre de Shanghái |


Correr: `v_prep.py GC ES NQ YM RTY ZN ZB CL HG`, `v_fut.py`, `v_retro.py`, `v_cripto.py`. Números en `v_fut.json`, `v_retro.json`, `v_cripto.json`; el nulo de selección del rebalanceo y las bandas H/K de cripto salen por pantalla.
