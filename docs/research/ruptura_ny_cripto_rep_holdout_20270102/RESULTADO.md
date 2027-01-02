# Ruptura de Nueva York en BTC y ETH: afuera no alcanza (resultado, 2027-01-02)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`RUPTURA_NY_CRIPTO_REP_HOLDOUT_20270102`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/ruptura_ny_cripto_rep_holdout_20270102/leer.py`, `docs/research/ruptura_ny_cripto_rep_holdout_20270102/verificar.py`.

**Veredicto: NO_CONCLUYE: en REP y HOLDOUT juntos deja 8,3 pb netos por operación (p 0,2437); en DESC se había publicado 36,0. Con costo de 20 pb queda en 0,3. No se suma a la cuenta cripto.**

Lectura en dos preguntas: ¿gana? No se puede afirmar: 420 operaciones, bruto 20,8 pb, neto 8,3, Sharpe 0,42. HOLDOUT da −0,1 y desde 2023 da −1,3. ¿De dónde? En parte de la ruptura: 12,2 pb más que comprar a las mismas horas otro día del mismo año (p 0,0817, no llega a 0,05). Eso es justo lo que cuesta operar. Todo sale de ETH (27,4 pb); BTC pierde (−9,8).

## Puntos básicos por operación
| Corte | Operaciones | Bruto | Neto | p | Sharpe | Sobre el azar | p |
|---|---|---|---|---|---|---|---|
| **REP y HOLDOUT (decide)** | 420 | 20,8 | 8,3 | 0,2437 | 0,42 | 12,2 | 0,0817 |
| REP | 167 | 33,6 | 21,1 | 0,1915 | 0,9 | 26,7 | 0,0297 |
| HOLDOUT | 253 | 12,3 | −0,1 | 0,5146 | −0,01 | 2,4 | 0,4151 |
| BTC | 216 | 2,7 | −9,8 | 0,8409 | −0,54 | −2,5 | 0,6123 |
| ETH | 204 | 39,9 | 27,4 | 0,0569 | 1,03 | 27,8 | 0,014 |
| Nuevos hasta 2022 | 192 | 32,2 | 19,7 | 0,1539 | 1,01 | 15,8 | 0,1302 |
| Nuevos desde 2023 | 228 | 11,2 | −1,3 | 0,5466 | −0,07 | 8,9 | 0,2099 |
| DESC como se publicó | 370 | 48,5 | 36,0 | 0,0069 | 1,29 | 47,8 | 0,0002 |
| DESC con los días que faltaban | 514 | 35,4 | 22,9 | 0,0645 | 0,96 | 34,3 | 0,0005 |

## Por año, REP y HOLDOUT
| Año | Operaciones | Neto |
|---|---|---|
| 2020 | 84 | 34,4 |
| 2021 | 59 | 24,4 |
| 2022 | 49 | −11,2 |
| 2023 | 75 | 12,0 |
| 2024 | 40 | −27,4 |
| 2025 | 55 | 1,6 |
| 2026 | 58 | −3,3 |

## Qué se aprendió
- La cifra de DESC estaba inflada antes de leer (K88): la base borraba los otros bloques antes de la media de 14 días y cada tramo perdía sus dos primeras semanas. Faltaban 144 operaciones que dan −10,7 pb. Completo, DESC es 22,9 pb (p 0,0645), no 36,0.
- Sin sus diez mejores operaciones, lo nuevo pierde (−7,3 pb): depende de pocos días de mucha suba.
- Coincide con 2013-2019, donde la regla daba −3 pb netos.
- Quedarse sólo con ETH sería elegir después de leer. No se hace.
- El verificador rehízo todo con velas de 5 minutos: las mismas operaciones y el mismo neto.

## Límites
- La potencia era baja si quedaba la mitad de la ventaja (0,26) y 0,72 si quedaba entera. El resultado descarta lo publicado, no una ventaja chica.
- El costo es de 12 pb por ida y vuelta con orden a mercado. Una ejecución más barata cambiaría el neto, pero no se midió si las órdenes se llenan.
- El funding se cobró fijo, 1 pb por corte, igual que en DESC.

## Sin medir
- Último holdout (desde el 2026-10-01): sellado hasta que Nico lo diga.
- Sólo ETH, otras horas, cortos y el filtro de funding: no se leen.

Frecuencia: 420 operaciones en 35 meses de REP y HOLDOUT: unas 12 por mes entre las dos monedas.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: no aplica — perpetuos, sin cambio de contrato.
