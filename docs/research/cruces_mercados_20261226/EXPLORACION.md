# ¿Un mercado anticipa a otro a escala de horas? (cruces entre mercados, 2026-12-26)

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta: en general no. De 10 cruces con mecanismo escrito antes, el conjunto no se distingue del azar y casi nada paga el costo.** Asoma uno solo, débil: con el oro en volatilidad alta, si el ES se movió de noche, el oro va al revés desde las 09:31. Neto +0,039 ATR, t 1,8, 305 operaciones. Es una pista de respaldo, no una regla para operar.

## Qué se miró
- **Señal:** movimiento 18:05–09:25 (entrada 09:31) o 09:31–11:00 (entrada 11:01), si pasa de 0,5 o 1 desvío de sus 60 sesiones previas.
- **Salida:** 12:00 o 15:55. Sin stop. Costo base, con micros donde hay. Resultado en anchos medios de 20 sesiones (ATR).
- **Partido por:** volatilidad propia del mercado operado (alta = percentil 70 o más) y VIX de la víspera (22).
- **Variantes:** 358 casillas en `cruces.py`, más unas 20 de control sobre la que asomó en `oro.py`.

## El conjunto
| | Real | Azar (signo por mes, mediana / 95 %) |
|---|---|---|
| Mayor t bruto, en cualquier sentido | 3,26 | 2,97 / 3,72 |
| Casillas con t bruto mayor a 2, en cualquier sentido | 29 | 17 / 35 |
| Mayor t neto | 2,02 | 1,62 / 2,59 |
| Casillas con t neto mayor a 2 | 2 | 0 / 2 |

Sólo el 7 % de las casillas da neto positivo.

## Cada cruce (media de los dos umbrales y las dos salidas, ATR)
| Cruce | Volatilidad propia alta: bruto / neto | Baja: bruto / neto | Lectura |
|---|---|---|---|
| Bonos de noche → 4 índices (mismo lado) | −0,021 / −0,041 | +0,019 / −0,017 | No |
| Bonos de noche → NQ | −0,032 / −0,046 | +0,001 / −0,027 | No |
| CL de noche → índices (mismo lado) | +0,041 / +0,019 | −0,047 / −0,088 | Cambia de signo; desde 2020 neto −0,019 en alta |
| CL de noche → 6E (mismo lado) | −0,027 / −0,046 | −0,029 / −0,056 | Va al revés, pero invertido deja menos de 0,01 |
| NQ−ES de la mañana, vuelta a la tarde, 2 patas | −0,003 / −0,031 | −0,002 / −0,049 | No hay rotación |
| NQ−RTY de la mañana, vuelta a la tarde, 2 patas | −0,001 / −0,010 | −0,019 / −0,033 | El líder sigue, no devuelve; invertido no cubre dos costos |
| GC de noche → índices (al revés) | +0,003 / −0,019 | −0,031 / −0,073 | No |
| ZN de noche → índices (al revés) | +0,019 / −0,001 | −0,019 / −0,055 | Con VIX>22, neto +0,013; bruto t 0,6 |
| ES de noche → ZN (al revés) | −0,005 / −0,068 | +0,006 / −0,088 | El costo de ZN lo impide |
| **ES de noche → GC (al revés)** | **+0,068 / +0,045** | +0,005 / −0,034 | Único que asoma |

La señal de la mañana (09:31–11:00) es igual o peor en casi todos; en el oro no hay nada (bruto −0,000 en alta).

## ES de noche → oro al revés, volatilidad alta del oro, 09:31–15:55
| Corte | n | Bruto | Neto | t neto |
|---|---|---|---|---|
| Umbral 0 / 0,5 / 1 / 1,5 | 547 / 305 / 144 / 56 | 0,045 / 0,062 / 0,091 / 0,084 | 0,022 / 0,039 / 0,067 / 0,061 | 1,3 / 1,8 / 2,0 / 1,3 |
| Antes de 2020 / desde 2020 (umbral 0,5) | 138 / 167 | | 0,056 / 0,026 | |
| ES cae, compra oro / ES sube, vende oro | 130 / 175 | 0,084 / 0,045 | 0,063 / 0,022 | 2,1 / 0,7 |
| Con NQ / con YM en lugar de ES | 310 / 307 | 0,062 / 0,057 | 0,039 / 0,035 | 1,8 / 1,6 |
| Control: noche del propio oro, seguir / al revés | 271 | 0,003 / −0,003 | −0,020 / −0,025 | −0,7 / −0,9 |
| Control: comprar oro siempre, volatilidad alta | 564 | 0,017 | −0,006 | −0,3 |
| Control: ES de 1, 2, 3 y 5 sesiones antes | 244–285 | −0,044 a +0,018 | −0,067 a −0,004 | −2,7 a −0,2 |

Fechas corridas en bloque (1.000): bruto real 0,062 contra −0,004 de media y 0,032 al 95 %; p 0,003 **sin** ajustar por haberla elegido.

**A favor:** el bruto no cae a cero en ningún umbral, crece hasta 1 desvío, sale con los tres índices y no es el oro devolviendo su propia noche.
**En contra:**
- Es la mejor de 10 cruces; con el conjunto entero el azar llega a lo mismo.
- Sin los 10 mejores días queda +0,006.
- Desde 2020 baja a +0,026, y 2022–2024 da entre −0,08 y +0,01 por año.
- NQ y YM no son pruebas aparte: se mueven con el ES.
- Con VIX>22 en vez de volatilidad del oro, t 1,1.

## Ya medido antes (no se repitió la grilla)
`F-RELATIVO-INTRADIA-CLASES-NO` (15.224 variantes, ruido) y `SENAL_NOCTURNA_CRUZADA_20261217` (bonos, cobre y crudo nocturnos no pagan). Lo nuevo acá es partir por volatilidad propia y VIX: no rescata a bonos ni a petróleo.

## Qué sigue
- Cerrar bonos, petróleo y rotación NQ–ES y NQ–RTY. No gastar REP en ninguno.
- ES → oro: no va sola. Si se arma una familia de reglas con volatilidad propia alta, puede entrar como un miembro más, con umbral 0,5 fijo y sin elegir lado.

## Líneas de factor propuestas (no escritas en FACTORES.jsonl)
- `F-CRUCES-HORAS-POR-VOLATILIDAD-NO` · NO_REPETIR · Bonos y CL de noche o de mañana hacia índices y 6E, rotación NQ–ES y NQ–RTY, y oro o ZN como aviso para índices, partido por volatilidad propia y VIX · 358 casillas, 7 % netas positivas, mayor t bruto 3,26 contra 2,97 de mediana al azar.
- `F-ES-NOCHE-ORO-AL-REVES-VOL-ALTA` · PISTA_VIVA (débil) · Oro contra la noche del ES, 09:31–15:55, volatilidad propia del oro alta · neto +0,039 ATR, t 1,8, n 305; desde 2020 +0,026; sin 10 días +0,006.

## Rehacer
`PYTHONPATH=. python precios.py p.pkl`, después `cruces.py p.pkl` y `oro.py p.pkl`.
