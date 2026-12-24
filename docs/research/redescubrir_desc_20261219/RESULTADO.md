# El generador V8 no redescubre IBS ni Franklin desde velas M1: la cola de IBS queda en el puesto 116 y ninguna de las 5 elegidas gana en 2022–2025 (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`REDESCUBRIR_DESC_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/redescubrir_desc_20261219/PREREGISTRO.md`.

**Veredicto: NO_REDESCUBRE: 0 de 5 elegidas pasan en la lectura DESC 2022–25; el control IBS queda en el puesto 116 de 2.790 condiciones distintas en el diseño.**

Lectura en dos preguntas: ¿gana? No. Ninguna de las 5 condiciones elegidas en DESC 2016–21 gana en DESC 2022–25 con BH 10 % y Holm 5 %; la mejor (parecida a IBS, Jaccard 0,73 con el control) deja 30,48 pb por mes con p máximo 0,305. ¿De dónde? El generador reconoce aproximadamente la cola baja de IBS (una de sus 5 elegidas coincide en 73 % de los días con el control), pero no la elige como tal; la ruptura de rango y VWAP no aparece y el inicio de mes no es representable en su menú. Con 499 días de soporte común la búsqueda no separa señal de ruido.

## Controles de redescubrimiento en el diseño (DESC 2016–21)
| Control | Puesto | Fechas | Jaccard con el top 5 |
|---|---|---|---|
| IBS_COLA | 116 | 74 | 0,73 |
| INICIO_MES | no_representable | 34 | 0,43 |
| RUPTURA_LARGA | 123 | 231 | 0,0 |
| RUPTURA_CORTA | 611 | 191 | 0,0 |

## Lectura única DESC 2022–25 de las 5 elegidas (pb de capital nocional por mes)
| Elegida | Clave (reloj, terna, lado, máscara) | Fechas | Neto | Adverso | Exceso sobre exposición | p máximo | Pasa |
|---|---|---|---|---|---|---|---|
| top1 | [570, 4, 1, 45] | 104 | −3,62 | −5,46 | −4,51 | 0,554 | False |
| top2 | [570, 5, 1, 7] | 195 | 3,52 | 0,14 | 1,38 | 0,478 | False |
| top3 | [570, 0, 1, 48] | 208 | 30,48 | 26,94 | 28,23 | 0,305 | False |
| top4 | [570, 4, 1, 41] | 106 | −6,49 | −8,4 | −7,41 | 0,596 | False |
| top5 | [570, 4, 1, 20] | 114 | −9,13 | −11,31 | −10,41 | 0,628 | False |

## Qué se aprendió
- Mejorar el motor en bancos sintéticos (V5–V8) no se traduce en reconocer ventajas reales conocidas: la prueba decisiva sale negativa.
- El generador sigue sirviendo para proponer y refutar, no para confirmar; la inversión en V9 queda frenada.

## Límites
- No es ciega: el autor conocía IBS, Franklin y calendario.
- Soporte común de los 4 índices: 499 días en diseño y 494 en lectura (RTY corto).
- La fase de diseño la corrió Astra a las 15:27, antes del registro global (determinista, semilla fija); la lectura se hizo después de la puerta.
- Código de Astra (astra-componentes/edgelab/discovery/redescubrir.py, sha256 en el pre-registro) corrido sin copiar a esta rama.

## Sin medir
- Versión ciega con un autor que no conozca las señales.
- Más historia común (RTY desde 2017 limita el soporte).

Frecuencia: Entre 104 y 208 fechas activas en 28 meses de lectura; entre 278 y 545 operaciones (4 índices).
Diagnóstico de grilla: búsqueda declarada de 4272 hipótesis (2790 distintas), top 5 por min(t neto, t exceso), una sola lectura.
Episodios: No aplica: no nominada.
K68: excluye — empalmes roll_nt8 y la sesión siguiente afuera.
