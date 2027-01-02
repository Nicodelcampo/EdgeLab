# Ruptura de apertura en acciones con balance: pierde en HOLDOUT (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`RUPTURA_BALANCE_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/regla_fija.py`, `docs/research/ruptura_balance_holdout_20261227/leer.py`, `docs/research/ruptura_balance_holdout_20261227/verificar.py`.

**Veredicto: EN_CONTRA: neto −0,0752 % por día en HOLDOUT (p 0,8363; hacía falta 0,025 o menos) contra 0,1998 en DESC. Un minuto tarde −0,1655. LORD++ no rechaza. No se opera.**

Lectura en dos preguntas: ¿gana? No: pierde aun antes de costos (−0,0085 bruto). Sharpe −0,41, entre −1,2 y 0,36. ¿De dónde? Nada que explicar: las rupturas del mismo grupo sin balance dan 0,0056, mejor que con balance (p placebo 1,0).

## En % por día; decide sólo la primera fila
| Corte | Operaciones | Días | Bruto | Neto | t | Un minuto tarde | Con 0,15 % de costo | Sin los 10 mejores días |
|---|---|---|---|---|---|---|---|---|
| **HOLDOUT (decide)** | 2.372 | 831 | −0,0085 | −0,0752 | −0,87 | −0,1655 | −0,1585 | −0,1768 |
| DESC | 5.587 | 1.890 | 0,264 | 0,1998 | 3,55 | 0,0831 | 0,114 | 0,1318 |
| HOLDOUT hasta 2010-06 | 416 | 209 | 0,2521 | 0,1797 | 1,0 | 0,0295 | 0,1021 | −0,1288 |
| HOLDOUT 2010-07 a 2016 | 624 | 239 | 0,0439 | −0,0213 | −0,16 | −0,0431 | −0,1061 | −0,2835 |
| HOLDOUT desde 2017 | 1.332 | 383 | −0,1834 | −0,2479 | −1,83 | −0,3482 | −0,3334 | −0,4388 |
| HOLDOUT desde 2020 | 931 | 256 | −0,2041 | −0,2657 | −1,5 | −0,3741 | −0,3541 | −0,5209 |
| HOLDOUT, comprar | 1.291 | 637 | 0,0406 | −0,0273 | −0,24 | −0,1263 | −0,1094 | −0,174 |
| HOLDOUT, vender | 1.081 | 576 | −0,0828 | −0,1479 | −1,46 | −0,2126 | −0,2328 | −0,2672 |

## Qué se aprendió
- REP había replicado (+0,196 %, p 0,036). REP y HOLDOUT juntos dan +0,034 % por día en 1.392 días (t 0,5), con REP tal como se leyó. Una réplica con p de 0,036 en 42 meses no alcanzaba.
- Con «salto o vela», son dos reglas de acciones con balance que fallan fuera de DESC. La idea común, seguir la primera dirección del día después del balance, queda descartada para operar.
- **Revisión de errores:** otro código coincide en 2.372 de 2.372 operaciones, diferencia máxima 0,0 %. HOLDOUT se parece a DESC en operaciones por mes (36 y 37), movimiento mediano (2,0 % en ambos), costo, stops y lados. Bajar los datos otra vez dio las mismas 2.510 operaciones de «salto o vela».
- Máximo, mínimo y cierre de cuatro de los días más extremos (GME, ZS, TWLO, PTON) coinciden con Twelve Data con diferencias menores a 0,2 %.
- El peor día es real: compra de GME el 2024-06-07, −27 %. Sin ese día HOLDOUT sigue negativo (−0,042 %).

## Límites
- Segunda lectura de HOLDOUT de la familia, por excepción firmada (`ADENDA.md`). Potencia a 0,025: 0,64 con el efecto de DESC, 0,22 con la mitad.
- Costo estimado. La lista de balances sólo tiene empresas que siguen cotizando.
- REP se leyó con el defecto de balances viejos y no se recalculó.

## Sin medir
- Operación en papel o en vivo.

Frecuencia: 12,59 días y unas 36 operaciones por mes en HOLDOUT; 12,52 días en DESC.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: no aplica — acciones al contado; los días de división se sacan.
