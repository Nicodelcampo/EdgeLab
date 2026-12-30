# Seis de momentum en un contrato por día, con contexto: el motivo se ve, la cuenta no alcanza (2026-12-30)

Estado: EXPLORACION, sólo DESC; REP y HOLDOUT no se leyeron. Reglas y criterio subidos antes de medir en [IDEAS.md](IDEAS.md).
Frecuencia: 4,9 días por mes desde 2018.
Lectura en dos preguntas: Pregunta 1, gana neto en DESC, pero con t 1,9, menos de lo pedido. Pregunta 2, la ganancia sale del motivo y no de la hora ni del lado: el placebo pierde 0,038 y las mismas reglas sin el motivo pierden 0,031.

**Cuánto se miró:** cinco versiones y el control. Las seis reglas ya venían de 583 celdas de estos mismos datos, así que el p y el t son optimistas.

| Versión | Ops | Neto (rangos) | t | USD netos por día hoy | Con ORB_NQ, conservando 28,5 % |
|---|---:|---:|---:|---:|---|
| **A, principal: un contrato, con contexto** | 616 | **+0,035** | 1,9 | +15,6 | −41 USD al año, pierde 2 puntos más |
| B, sin contexto | 988 | +0,022 | 1,5 | +22,1 | +9 |
| C, con el Nasdaq primero | 713 | +0,039 | 2,3 | +36,0 | −212, pierde 14 puntos más |
| D, riesgo parejo | 616 | +0,035 | 1,9 | +17,3 | −26 |
| E, hasta dos por día | 996 | +0,032 | 1,8 | +26,9 | −169 |
| Control: sin el motivo | 1.317 | −0,031 | −2,9 | −1,4 | −150 |

## Criterio de A
1. t de 2 o más y los cuatro períodos a favor: **no**. Los cuatro son positivos (+0,018, +0,077, +0,022 y +0,073), pero el t es 1,9.
2. Le gana al placebo: **sí**, p 0,002.
3. Acompaña a ORB_NQ: **no**. Hoy deja 19 USD brutos por día y harían falta unos 23.

No se pide REP.

## Lo que se aprendió
- **Es la canasta de momentum que quedó más cerca**, y las cinco versiones ganan. Lo que falta no es el motivo sino tamaño de la ganancia: si conservara todo lo de DESC sumaría 196 USD al año a ORB_NQ; con la mitad, 40.
- **El contexto sube la ganancia por operación (de 0,022 a 0,035) y saca un tercio de los días.** En dólares una cosa tapa a la otra.
- **Dos por día o el Nasdaq empeoran la cuenta** aunque ganen más plata: agregan riesgo más rápido que ganancia. Es lo mismo que en `tendencia_en_rebanadas_20261227`.
- Sin sus diez mejores días, toda la historia queda en +7 USD por día. Desde 2018, sólo 2022 y 2024 dan negativo, y por poco (−4 y −2 USD por día).

**Qué sigue:** no buscar más combinaciones de estas seis: cada una más gasta los mismos datos. Sirve como vara: una pata de índices de unos 5 días por mes tiene que dar 23 USD brutos por contrato chico.
