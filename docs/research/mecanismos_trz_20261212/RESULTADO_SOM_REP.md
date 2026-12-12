# SOM sin trailing en los meses REP de A5 — resultado (2026-12-12)

Estado: RESULTADO EF4 (REP). Familia `SOM_SIN_TRAIL_REP` (2 pruebas), contada en el registro global antes de correr
(commit `783dada49a7dadba7200b8782d513a2e19fccffa`). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `PREREGISTRO_SOM_REP.md` (commit `0de6cb999`, escrito antes de leer REP).
Procedencia: Kaggle, cuenta principal, cuaderno `edgelab-lote10-som-rep` (kernel 151505766, versión 1), commit `783dada49`, 2.876 s.
Entrada `NQ_M1_nonadj_utc.parquet` sha256 `997bd508…cb60a48b`. Salida `RESULTADO_SOM_REP.json` (sha256 `a2d65e56…5c30cf2`, igual
al volcado del log). Sólo días DESC y REP de A5; nada desde la sesión del 2026-10-01. Ningún dato se bajó a la nube de Duet.

## Lectura en dos preguntas

Lectura en dos preguntas: (1) ¿gana? No. En REP, SOM sin trailing pierde (−0,054 R/op neto, n 620) y rinde MENOS que SOM de
fábrica con trailing (−0,078 R/op, IC90 alto −0,0001). Las dos salen EN_CONTRA; BH no nomina ninguna y LORD++ no rechaza (nivel 0,011,
p Simes 0,94). (2) ¿de dónde? La ventaja del «sin trailing» en DESC (+0,074) fue de selección: se eligió después de mirar y no se
reprodujo. Decisión: DESCARTAR el cambio; SOM sigue con su trailing de fábrica.

## Chequeo de reproducción (obligatorio antes de leer REP)

DESC dentro de la misma corrida: SIN_TRAIL − FAB = +0,0744 R/op con n 2.175 en 130 meses (FAB − SIN_TRAIL = −0,074), igual a la cifra
del lote 10. La corrida se lee.

## Plan de potencia (calculado sobre DESC, antes de leer REP; MDE-A1)

| Prueba | media DESC | sd/op | ops REP esperadas | potencia | clase |
|---|---|---|---|---|---|
| SOM_SIN_TRAIL_NETO | +0,097 | 1,69 | 632 | 0,44 | SOLO_VALOR_ESPERADO |
| SIN_TRAIL_MENOS_FAB | +0,074 | 1,44 | 632 | 0,54 | CONFIRMABLE |

## Réplica REP (2008–2026, 804 días REP, 620 operaciones en 38 meses)

| Prueba | media REP | t | p unilateral (sign-flip por mes) | bloques + | MDE80 | IC90 alto | BH | veredicto |
|---|---|---|---|---|---|---|---|---|
| SOM_SIN_TRAIL_NETO | −0,054 | −0,84 | 0,80 | 2/5 | 0,159 | +0,051 | no | EN_CONTRA |
| SIN_TRAIL_MENOS_FAB | −0,078 | −1,65 | 0,94 | 1/5 | 0,118 | −0,0001 | no | EN_CONTRA |

Puerta de costo de H1: bruto sin trailing +0,006 R/op contra costo 0,059 (pide ≥ 2×): no pasa.
SOM de fábrica neto en REP: +0,024 R/op (t 0,73, n 620): positivo y sin significancia, como en DESC.
Frecuencia: 16,3 operaciones por mes en REP (el 28 % de las operaciones sale en una sesión posterior a la de entrada).

Episodios: por año, sin trailing neto en REP: 2008 +0,04, 2009 −0,28, 2010 −0,33, 2011 +0,01, 2012 −0,28, 2013 −0,37, 2014 +0,47,
2015 +0,19, 2016 −0,08, 2017 −0,58, 2018 −0,16, 2019 +0,06, 2020 +0,43, 2021 +0,13, 2022 −0,34, 2023 +0,06, 2024 +0,05, 2025 −0,21,
2026 +0,25 (n 22–39 por año). Desde 2020 promedia ≈ +0,05 R/op con años de signo alterno: no hay un régimen reciente estable que
rescate la variante (lectura de régimen pedida por Nico, aplicada acá sin cambiar el veredicto pre-registrado).

## Qué queda y qué no

- El trailing a la EMA120 de SOM NO se saca: en datos no usados para elegir protege (−0,078 R/op sin él).
- El factor F-SOM-TRAILING-RESTA pasa a NO_REPETIR con este alcance: la variante «sostener hasta el viernes 15:55» de SOM en NQ.
  No se transporta a otras estrategias ni a otros trailings.
- Lección para el generador: una pieza que «resta» elegida en DESC sobre 25 comparaciones necesita REP antes de tocar una regla; acá
  la cifra de DESC no sobrevivió, como pasó con las grillas grandes (FACTORES: «lo elegido cae a ≈ 0 en la réplica»).

Aporte al referente: se evitó cambiar una regla de cartera (SOM) por una mejora de DESC que en datos no mirados empeora 0,078 R/op.
