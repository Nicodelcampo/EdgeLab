# CRIPTO_INTRADIA_20261212: resultado en DESC

Estado: PISTA (S3_LIQUIDACION_REBOTE); las otras 8 DESCARTADA_COSTO. Nada GANA_DESC.

Fecha: 2026-12-12. Definición congelada: `tools/kaggle_cripto_intradia.py` (`cripto_intradia_20261212_v1`), pre-registro `PREREGISTRO.md` (9 pruebas, anotadas en `TRIAL_REGISTRY_GLOBAL.jsonl`).
Corrida: cuaderno de Kaggle `edgelab-cripto-intradia-desc-20261212` v1, cuenta nicobuttaro. Datos bajados y filtrados a días DESC dentro de Kaggle (data.binance.vision, klines 1h + funding). Sólo DESC: 39 meses, 1147 días, 144 símbolos del universo PIT (rango ≤ 20). No se leyó REP ni nada fuera de DESC.

Costo: `binance_taker` (5 pb por lado + medio spread por ADV + impacto). Puerta: bruto ≥ 2 × costo.
Bruto = precio + funding cobrado. t sobre la serie diaria neta.

| Estrategia | n | bruto pb | costo pb | neto pb | puerta | t neto | meses + | decisión |
|---|---|---|---|---|---|---|---|---|
| S3_LIQUIDACION_REBOTE | 1417 | 44,2 | 14,4 | 29,9 | sí | 1,00 | 0,61 | PISTA |
| S8_COMPRESION_RUPTURA | 3864 | 15,9 | 14,0 | 1,9 | no | 0,16 | 0,41 | DESCARTADA_COSTO |
| S1_XS_FLUJO_TAKER_8H | 3378 | 4,3 | 10,0 | −5,6 | no | −1,41 | 0,44 | DESCARTADA_COSTO |
| S2_XS_EFICIENCIA_4H | 6000 | 1,1 | 10,4 | −9,2 | no | −4,01 | 0,21 | DESCARTADA_COSTO |
| S5_FUNDING_HORA | 6072 | −7,2 | 15,1 | −22,3 | no | −1,76 | 0,49 | DESCARTADA_COSTO |
| S6_BTC_LIDERA_ALTS | 4148 | −6,9 | 34,7 | −41,6 | no | −5,32 | 0,13 | DESCARTADA_COSTO |
| S7_RUPTURA_ASIA_MAYORES | 1644 | −0,1 | 13,1 | −13,2 | no | −1,67 | 0,36 | DESCARTADA_COSTO |
| S9_OFI_TS_MAYORES | 1449 | 0,0 | 13,1 | −13,1 | no | −2,97 | 0,28 | DESCARTADA_COSTO |
| S4_EUFORIA_FADE | 1510 | −35,3 | 14,2 | −49,5 | no | −2,15 | 0,31 | DESCARTADA_COSTO |

Pruebas: 9 nominales, N efectivo 7,9 (autovalores de la correlación de series diarias). BH q 0,10 sobre la familia: ninguna sobrevive (S3 p una cola 0,158).

Frecuencia: S3 36,3 ops/mes, +1.113 pb/mes neto (+29,9 pb/op), 61 % de meses positivos, 39 meses; su t (1,00) es sobre la serie diaria, no se calculó t mensual. Las demás, por mes según n/39 de la tabla. Unidad: pb sobre el nocional, no R.

Lectura en dos preguntas: TRIAJE — es medición en DESC, la fase con la que se elige (no_usados_para_elegir = False), así que `decidir` devuelve TRIAJE; la pregunta 2 (de dónde sale lo que gana) no se mide hasta que algo pase DESC.

## S3_LIQUIDACION_REBOTE
Única que pasa la puerta: bruto 44 pb contra 14 pb de costo, neto 30 pb por operación, 36 operaciones por mes, 131 símbolos. Aguanta costo de 20 pb (24 pb neto) y apenas 40 pb (4 pb). Top-2 meses 40 % de la ganancia de meses positivos. Placebo de momento 0,5 pb. Pero t 1,0: el ruido entre días es grande y no llega a GANA_DESC. Queda como PISTA.

## Lo que no ganó
- S4: el fade de euforia pierde 35 pb bruto (t −2,15): la euforia sigue. Medir lo contrario sería una idea nueva con su propio pre-registro, no una relectura de esta.
- S8: bruto real pero no alcanza 2× costo (16 contra 28 necesarios).
- S5: el funding cobrado (14 pb) no compensa el precio (−22 pb).
- S1, S2, S6, S7, S9: bruto nulo o negativo.

## Confirmación y cartera débil
- PR 225 (24 meses forward, q 0,08): no aplica, no hay GANA_DESC que congelar.
- PR 221 (cartera débil): S3 es la única candidata, pero `elegibles` exige neto DESC+REP y REP no se abrió en esta tarea. Hoy no entra nada.
- No se tocó el límite ni el acta del bloque final cripto.
