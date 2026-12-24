# Método de confirmación sintética: V3, primer registro con campañas reales

Estado: VIVO (2026-12-18). Se agregan casos a medida que las campañas de `regla_fija` guardan `OPS.csv.gz`. Sólo DESC y REP ya leídos por cada campaña; no se lee nada nuevo ni se agregan pruebas.
Frecuencia: la de cada campaña (ver su RESULTADO.json).
Lectura en dos preguntas: Pregunta 1 (¿qué confirma el motor sobre DESC real?): con el umbral actual, 2 de 14 campañas, gotobi y la lente sobre IBS; con umbrales estrictos, ninguna. Pregunta 2 (¿qué pasó en REP con lo que confirmó?): las dos siguieron positivas (+0,19 R y +0,21 R por operación, t de 1,6 y 1,7), sin significancia. Son pocos casos para calibrar; este documento deja el circuito andando.

Herramienta: `confirmacion_sintetica.casos_regla_fija(raiz, umbrales)` arma la matriz sesión × regla de cada campaña con `matriz_desde_ops`, corre el motor (`detalle_completo`) y, si la regla elegida tiene REP guardado, lo resume.

| Campaña | Reglas | Regla de máximo z | z | p familiar | n DESC | Confirma (0,05; 0) | Confirma (0,01; 0,5) | Confirma (0,002; 1) | REP |
|---|---|---|---|---|---|---|---|---|---|
| gotobi_usdjpy | 3 | G1_CONGELADA | 2,56 | 0,005 | 217 | sí | sí | no | n 55, +0,189, t 1,60 |
| ibs_lente_direccional | 21 | RETROCESO_025U | 2,88 | 0,023 | 631 | sí | no | no | n 177, +0,211, t 1,68 |
| ibs_dia_siguiente_rth | 1 | IBS_SESION_SIGUIENTE | 1,72 | 0,055 | 817 | no | no | no | n 240, +0,131, t 1,34 |
| las otras 11 campañas de 2026-12-17 | 1–5 | — | ≤ 1,5 | ≥ 0,30 | — | no | no | no | sin REP |

Fuente: `runs/kreg4local/v3_regla_fija.json`, ignorado por git.

## Para que V3 sirva

- Hacen falta decenas de casos con REP leído. Cada campaña nueva de `regla_fija` suma un caso sin trabajo extra, porque ya guarda `OPS.csv.gz`. Las campañas viejas guardaron agregados y no sirven.
- Con la calibración del motor terminada, cada caso recibe su P(real) y entra en `calibracion`: confirmaciones de REP observadas contra las esperadas.
- Las campañas de regla fija suelen tener familias chicas (de 1 a 5 reglas); el banco sintético tiene 20 columnas. El pareo exige calibrar con la familia del caso, o al menos con su tamaño.
