# Lo técnico como lente del IBS: ninguna entrada le gana a la de las 09:30 en REP; las de tendencia destruyen la señal (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_LENTE_DIRECCIONAL_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/research/lente_direccional.py`, `tools/ibs_lente_direccional_20261217.py`.

**Veredicto: LENTE NO CONFIRMA. Cuatro entradas mejoran a la base en DESC por diferencia pareada con BH sobre 21; en la lectura única de REP tres quedan por debajo de la base y la del retroceso de 0,25 U queda arriba sin significancia (0,026 R, p 0,1913). Aparte (informativo, no elige): el retroceso de 0,25 U solo replica en absoluto (REP neto 0,2109 R, p 0,0552).**

Lectura en dos preguntas: ¿gana? No como lente. La entrada de las 09:30 sigue siendo la referencia; el retroceso de 0,25 U es equivalente o algo mejor (DESC 0,0364, REP 0,026 R por día con señal) y opera 4,48 veces por mes. ¿De dónde? La señal es el IBS: todas las entradas, en días sin señal, rinden menos (p de placebo ≤ 0,02 en las 21). Lo que no viaja es la elección del momento: esperar a las 09:45 mejoraba 0,0323 R en DESC y empeora −0,0985 R en REP.

## Diferencia pareada contra la base (R por día con señal; 0 si la entrada no dispara)
| Entrada | Días que entra | DESC dif | DESC p | DESC q | REP dif | REP p |
|---|---|---|---|---|---|---|
| RETROCESO_025U | 631 | 0,0364 | 0,0018 | 0,0378 | 0,026 | 0,1913 |
| VELA_A_FAVOR_TRAS_CONTRA | 806 | 0,0349 | 0,0041 | 0,0406 | −0,0276 | 0,9801 |
| PRECIO_MEDIO | 794 | 0,034 | 0,0058 | 0,0406 | −0,0487 | 0,9759 |
| ESPERA_0945 | 806 | 0,0323 | 0,0134 | 0,0703 | −0,0985 | 0,997 |
| RUPTURA_APERTURA_15 | 538 | −0,0795 | 0,9997 | 1,0 | — | — |
| RUPTURA_APERTURA_30 | 483 | −0,1165 | 1,0 | 1,0 | — | — |
| DONCHIAN_60 | 663 | −0,1097 | 1,0 | 1,0 | — | — |
| CRUCE_EMA9_21_M5 | 490 | −0,0839 | 0,9989 | 1,0 | — | — |
| RECUPERA_MINIMO_PREVIO | 457 | −0,1234 | 1,0 | 1,0 | — | — |
| GAP_A_FAVOR | 433 | −0,0926 | 0,9914 | 1,0 | — | — |

## Absoluto (informativo): neto por operación
| Entrada | Ops/mes | DESC neto | DESC p | REP neto | REP p |
|---|---|---|---|---|---|
| RETROCESO_025U | 4,48 | 0,2273 | 0,0026 | 0,2109 | 0,0552 |
| VELA_A_FAVOR_TRAS_CONTRA | 5,72 | 0,1765 | 0,0098 | 0,1026 | 0,2669 |
| PRECIO_MEDIO | 5,63 | 0,1782 | 0,0079 | 0,0844 | 0,3084 |
| ESPERA_0945 | 5,72 | 0,1739 | 0,0081 | 0,0317 | 0,4427 |

## Qué se aprendió
- Con una señal de reversión, las entradas de tendencia la destruyen: ruptura del rango de apertura, Donchian, cruce de medias, recuperar el mínimo previo y gap a favor quedan entre −0,1234 y −0,0926 R por día debajo de la base en DESC (t entre −2,4 y −5,4): compran después del rebote.
- Las entradas que esperan un retroceso o una pausa (retroceso, precio medio, vela a favor tras una en contra, esperar 15 min) mejoran en DESC pero no repiten en REP, salvo el retroceso de 0,25 U que queda arriba sin significancia.
- Coincide con el informe de Gemini sobre DESC (dip límite y espera mejoran; ORB y EMA 9/21 empeoran); REP no confirma la parte de mejora.

## Límites
- DESC explorado en paralelo por Gemini (adenda del pre-registro): la decisión es la de REP.
- El límite se cobra como orden a mercado; sin auditoría de penetración de 1 tick.
- Sin stop.

## Sin medir
- Lente sobre señales de impulso.
- Retroceso con penetración estricta de 1 tick y costo de orden límite.

Frecuencia: Base 5,7 operaciones por mes; retroceso de 0,25 U 4,48.
Diagnóstico de grilla: catálogo fijo de 21 entradas declarado antes de correr; BH sobre 21; REP pareado una vez.
Episodios: RETROCESO_025U: media +0.224 (n 808); sin los 3 peores meses +0.283; sin los 3 mejores +0.174; peores {'201802': -18.0, '200712': -10.73, '201803': -8.51}; mejores {'201106': 10.54, '200708': 12.85, '201108': 23.94}.
K68: excluye — sesiones con empalme o no contiguas afuera.
