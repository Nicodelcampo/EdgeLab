# CRIPTO_INTERDIA_20261212: resultado en DESC

Estado: NO_GANA. Nada GANA_DESC ni llega a PISTA. D1, D2 y D4 pasan la puerta de costo pero no E0; D3, D5, D6 y D7 DESCARTADA_COSTO.

Fecha: 2026-12-12. Definición congelada: `tools/kaggle_cripto_interdia.py` (`cripto_interdia_20261212_v1`), pre-registro `PREREGISTRO.md` (7 pruebas, anotadas en `TRIAL_REGISTRY_GLOBAL.jsonl`).
Corrida: cuaderno de Kaggle `edgelab-cripto-interdia-desc-20261212` v1, cuenta nicobuttaro. Velas diarias y funding de data.binance.vision, filtrados a días DESC dentro de Kaggle. Sólo DESC: 39 meses, 1.147 días, 144 símbolos del universo PIT (rango ≤ 20). No se leyó REP ni nada fuera de DESC.

Costo: `binance_taker` por moneda y día. Puerta: bruto ≥ 2 × costo. Bruto = precio − funding pagado. t sobre la serie mensual neta (39 meses).

| Estrategia | n | bruto pb | costo pb | neto pb | puerta | t mes | p info | meses + | decisión |
|---|---|---|---|---|---|---|---|---|---|
| D1_CAIDA_DIARIA_REV | 196 | 119,3 | 13,8 | 105,5 | sí | 0,61 | 0,25 | 0,54 | NO_GANA |
| D4_COMPRESION_RUPTURA_D | 150 | 73,6 | 14,0 | 59,6 | sí | 0,32 | 0,37 | 0,75 | NO_GANA |
| D2_SUBIDA_DIARIA_CONT | 293 | 66,9 | 14,0 | 52,9 | sí | 0,40 | 0,32 | 0,44 | NO_GANA |
| D3_FINDE_REV | 165 | 12,1 | 14,2 | −2,1 | no | −0,01 | 0,45 | 0,55 | DESCARTADA_COSTO |
| D7_RACHA_SEMANAL | 308 | −125,6 | 14,2 | −139,8 | no | −1,02 | 0,82 | 0,37 | DESCARTADA_COSTO |
| D5_ALT_REZAGO_BTC | 112 | −278,5 | 47,5 | −326,0 | no | −1,64 | 0,98 | 0,17 | DESCARTADA_COSTO |
| D6_VOLUMEN_EXTREMO_CONT | 32 | −318,6 | 14,2 | −332,8 | no | −1,06 | 0,97 | 0,37 | DESCARTADA_COSTO |

Pruebas: 7 nominales, N efectivo 4,9. BH q 0,10: ninguna (la menor p_e0 es 0,27).

Frecuencia: D1 5,0 ops/mes, +530 pb/mes neto (+105,5 pb/op), t mensual 0,61, 54 % de meses positivos; D2 7,5 ops/mes, +398 pb/mes, t 0,40, 44 %; D4 3,8 ops/mes, +229 pb/mes, t 0,32, 75 %; las cuatro descartadas por costo pierden por mes. 39 meses. Unidad: pb sobre el nocional, no R.

Lectura en dos preguntas: TRIAJE — es medición en DESC, la fase con la que se elige (no_usados_para_elegir = False), así que `decidir` devuelve TRIAJE; la pregunta 2 no se mide porque nada pasó DESC. El placebo de corrimiento ya muestra que en D1 y D2 buena parte del bruto es exposición.

## Lectura
- D1, D2 y D4 tienen bruto grande (67–119 pb por operación contra ~14 de costo) pero la serie mensual es tan ruidosa que t no pasa de 0,6. Con 4–8 operaciones por mes de tenencias de 3–5 días, el resultado lo deciden unas pocas operaciones. Ninguna llega a p_neto ≤ 0,20, así que ni siquiera son PISTA.
- En D1 y D2 el placebo (las mismas operaciones corridas en el tiempo) gana 122 y 149 pb por mes: buena parte del bruto es estar largo en cripto en esos meses, no la señal. D4 es la única con placebo casi nulo (7 pb por mes contra 229 observado) y 75 % de meses positivos, pero t 0,32.
- D3: el fin de semana no revierte (bruto 12 pb).
- D7: tres semanas seguidas en una dirección no siguen; pierde 126 pb por operación de 7 días.
- D5: las alts más atrasadas tras un día fuerte de BTC siguen atrasadas en los 2 días siguientes (−279 pb bruto, 17 % de meses positivos). El signo contrario sería otra hipótesis (continuación del residuo) y necesitaría su propio pre-registro; no se relee acá.
- D6: casi no hay eventos (32 en 39 meses).
- La potencia previa era 0,00 para las siete; esta corrida era la compuerta barata y la cerró.

## Confirmación y cartera débil
- PR 225 (24 meses forward, q 0,08): no aplica, no hay GANA_DESC que congelar.
- PR 221 (cartera débil): nada entra; `elegibles` exige DESC+REP y REP no se abrió (no hubo nada que pasara DESC con claridad).
- No se tocó el acta del bloque final cripto (CRIPTO_COMBO).
