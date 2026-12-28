# Con miedo, los bonos no mandan: la regla pierde en REP y HOLDOUT (resultado, 2026-12-28)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`BONOS_MIEDO_REP_HOLDOUT_20261228`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/bonos_miedo_rep_holdout_20261228/leer.py`, `docs/research/bonos_miedo_rep_holdout_20261228/verificar.py`, `docs/research/bonos_miedo_rep_holdout_20261228/curva.py`.

**Veredicto: EN_CONTRA: en REP y HOLDOUT juntos deja −0,0363 ATR netos por operación (t −1,006), contra 0,0882 en DESC. Ni el bruto es positivo (−0,0112). Pierde en los dos bloques y en los cuatro índices. LORD++ no rechaza.**

Lectura en dos preguntas: ¿gana? No: −0,0363 ATR por operación, de −0,0927 a 0,0169 (p 0,8582). El intervalo deja afuera lo medido en DESC. ¿De dónde? El par no potencia: con miedo, ir contra los bonos cuando ayer no acompañó da −0,0412, casi lo mismo (diferencia 0,0049, p 0,4511). En DESC la diferencia era 0,0918.

## Neto por operación, en ATR
| Corte | Operaciones | Días | Bruto | Neto | t | Sin los 5 mejores | Sólo bonos | Diferencia | Total | Peor caída |
|---|---|---|---|---|---|---|---|---|---|---|
| REP y HOLDOUT (decide) | 536 | 188 | −0,0112 | −0,0363 | −1,006 | −0,0665 | −0,0412 | 0,0049 | −19,4791 | 33,4888 |
| REP | 229 | 78 | −0,0214 | −0,0454 | −0,8114 | −0,1033 | −0,0345 | −0,0109 | −10,3967 | 23,7798 |
| HOLDOUT | 307 | 110 | −0,0035 | −0,0296 | −0,6262 | −0,0753 | −0,0457 | 0,0161 | −9,0824 | 15,8352 |
| DESC (donde se eligió) | 790 | 284 | 0,1142 | 0,0882 | 2,4497 | 0,0468 | −0,0037 | 0,0918 | 69,6617 | 10,4995 |
| Todo junto (no decide) | 1.326 | 472 | 0,0635 | 0,0378 | 1,4473 | 0,0132 | −0,0207 | 0,0585 | 50,1826 | 18,3223 |

## REP y HOLDOUT, por índice y por tramo
| Corte | Operaciones | Neto | Total |
|---|---|---|---|
| ES | 149 | −0,0277 | −4,13 |
| NQ | 146 | −0,0479 | −7,0 |
| YM | 154 | −0,0187 | −2,88 |
| RTY | 87 | −0,0628 | −5,47 |
| Hasta 2019 | 350 | −0,0509 | −17,8 |
| Desde 2020 | 186 | −0,009 | −1,68 |

## REP y HOLDOUT, por año
| Año | Operaciones | Neto | Total |
|---|---|---|---|
| 2006 | 12 | −0,2795 | −3,35 |
| 2007 | 46 | 0,1719 | 7,91 |
| 2008 | 25 | −0,0649 | −1,62 |
| 2009 | 15 | −0,0919 | −1,38 |
| 2010 | 3 | −0,1266 | −0,38 |
| 2011 | 47 | 0,0253 | 1,19 |
| 2013 | 6 | 0,1912 | 1,15 |
| 2014 | 14 | 0,0733 | 1,03 |
| 2015 | 34 | 0,0269 | 0,92 |
| 2016 | 9 | −0,0363 | −0,33 |
| 2017 | 8 | 0,202 | 1,62 |
| 2018 | 83 | −0,1997 | −16,58 |
| 2019 | 48 | −0,1658 | −7,96 |
| 2020 | 32 | −0,1588 | −5,08 |
| 2021 | 17 | 0,0012 | 0,02 |
| 2022 | 58 | 0,0021 | 0,12 |
| 2024 | 53 | −0,0342 | −1,81 |
| 2025 | 20 | 0,173 | 3,46 |
| 2026 | 6 | 0,2684 | 1,61 |

## Qué se aprendió
- En DESC tenía las siete horas vecinas a favor, más ganancia con más miedo, los cuatro índices, las dos mitades de años y 15 de 21 años. Nada de eso anticipó el resultado, igual que en las reglas genéricas de `factores_que_se_potencian_20261228`.
- La advertencia que sí valía era otra: no le ganaba al mejor de 390 pares armados al azar (p 0,095).
- El motivo se escribió después de ver el número. Un motivo así no sube la chance: la regla debía descontarse como genérica (5 %), no como regla con motivo (30 %).
- Más de la mitad de lo perdido está en 2018; desde 2020 queda cerca de cero.
- Las 1.326 operaciones rehechas desde las velas crudas dan lo mismo.

## Límites
- Los precios de estos meses ya se habían usado en otras reglas; esta combinación, no.
- La potencia era 0,67 con el efecto entero y 0,30 con la mitad: descarta lo medido en DESC, no un efecto muy chico.
- La suma de todo da positivo sólo por DESC, donde se eligió: no es una medida de la ventaja.

## Sin medir
- TERMINAL (desde 2026-10-01).
- Otras horas, otros cortes de VIX y ZB: no se miden sobre estos datos.

Frecuencia: 188 días en 105 meses de REP y HOLDOUT: 1,8 por mes, 5,1 operaciones por mes entre los cuatro índices.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: ajusta — precios sin el salto de contrato; la sesión del empalme y la siguiente no operan.
