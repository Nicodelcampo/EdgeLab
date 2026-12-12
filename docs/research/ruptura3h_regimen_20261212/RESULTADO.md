# RUPTURA3H-REGIMEN: la ruptura de 3 h de USDJPY leída como ventaja de régimen — resultado (2026-12-12)

Estado: RESULTADO. Sólo DESC de A5. No promueve nada. No se leyó REP (nada pasó).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `docs/research/ruptura3h_regimen_20261212/PREREGISTRO.md` (commit f0d4cc27, antes de correr), contado en el registro
global (`RUPTURA3H_REGIMEN_20261212`, 3 pruebas, familia `RUPTURA3H_REGIMEN`, commit ef935283).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — las mismas secciones del pre-registro.
Corrida: cuaderno privado de Kaggle `nicolasbuttaro/edgelab-ruptura3h-regimen` (versión 1, sin internet, sin GPU), script generado por
`tools/kaggle_ruptura3h_regimen_20261212.py` en el commit f0d4cc27 (sha256 del script
`d20577a23877ac33649f440dbfabe0360ccf7595b6fa50cdce08d85b1d88891d`), sobre `nicolasbuttaro/edgelab-sqx-m1`. Tardó 27 s. Los números
salen del registro del cuaderno (bloques `===H …===` y `===RESULTADO===`), copiados sin cambios a `RESULTADO_DESC.json`. El control:
2016+ da +0,0328 R/op y 2018+ +0,0483, igual que el CTRL de RUPTURAS-HISTORIA (misma regla, mismos costos).

## En una línea
Nada pasa. La ventaja de 2018+ existe pero no es pareja: 2022 sola carga el 52 % del R desde 2018 y casi todo lo demás viene de
2023–2025, así que es más un régimen del yen 2022–2025 que uno desde 2016. La regla de corte de 12 meses sí reconoce el régimen a tiempo
con costo base, en las dos eras (p 0,033 neto, 0,023 contra meses al azar), pero con costo adverso queda negativa: lo que decide es el
costo real del par. Ningún estado del mercado (tendencia o volatilidad a 60 días) explica el cambio con fuerza.

## R1 Estabilidad dentro del régimen (descriptiva)
Criterio pre-registrado, desde 2018: al menos 70 % de años positivos, ningún año con más del 50 % del R total, y la media sigue > 0 al
sacar cualquier año.

| desde | años | positivos | R total | R por mes | año con más peso | media sin ese año | ¿estable? |
|---|---|---|---|---|---|---|---|
| 2016 | 11 | 8 (73 %) | +507 R | +6,9 | 2022 (62 %) | +2,8 | no |
| 2018 | 9 | 7 (78 %) | +604 R | +10,1 | 2022 (52 %) | +5,4 | **no, por poco** |

Por año (R neto por operación, base): 2016 −0,072; 2017 +0,006; 2018 +0,005; 2019 −0,113; 2020 +0,023; 2021 −0,024; **2022 +0,219**;
2023 +0,057; 2024 +0,114; 2025 +0,129; 2026 (hasta julio) +0,006. Antes: 2003–2008 negativo todos los años (−0,03 a −0,20); 2009–2011
cerca de cero o negativo; 2012–2015 positivo (+0,06 a +0,13). Hay dos tramos buenos (2012–2015 y 2022–2025) separados por seis años
planos o malos; 2018, 2020 y 2026 aportan casi nada aunque cuenten como positivos.

## Resultado por hipótesis

| | efecto | p | condición extra | BH q 0,10 | decisión |
|---|---|---|---|---|---|
| R2 corte K = 12 | +4,38 R/mes filtrado contra +2,25 sin filtro | neto 0,033; contra azar 0,023 | adverso −1,22 R/mes (tenía que ser > 0) | sí | **no pasa**: SIN_POTENCIA por costo |
| R3 estado tendencia (EF60) | +0,27 R/día alto − bajo | 0,228 | > 0 en las dos eras; alto 2003–15 +0,014 R/op | no | SIN_POTENCIA |
| R4 estado volatilidad (VOL60) | +0,18 R/día | 0,264 | 2003–15 −0,16 (tenía que ser > 0) | no | NO_CONFIRMA |

R2 por era (R por mes): 2003–2015 meses prendidos +9,5 y apagados −8,3; 2016+ prendidos +9,6 y apagados +3,1. Diagnóstico (no
elegido): K = 6 +2,5 R/mes (p 0,13, adverso −3,6); K = 24 +5,4 R/mes (p neto 0,015, contra azar 0,054, adverso −0,03). Con K = 12 se
prenden 69 de 150 meses elegibles; en 2016+ apaga 31 de 74 (entre ellos 2018-06 a 2018-12 salteado, 2019, 2021 y el primer trimestre de
2022), y como en 2016+ los meses apagados igual ganaban (+3,1), en el régimen actual el filtro cuesta ≈ 1,3 R por mes.

R3 por era: 2003–2015 alto +0,014 contra bajo −0,027 R/op; 2016+ alto +0,039 contra bajo +0,026. R4 por era: 2003–2015 alto −0,014
contra bajo +0,003; 2016+ alto +0,065 contra bajo +0,007 (la volatilidad alta ayuda sólo en la era buena: es el régimen, no lo explica).

## Lectura en dos preguntas
Lectura en dos preguntas: R2, R3 y R4 = TRIAJE → TRIAJE. Salida de `edgelab.research.lectura_dos_preguntas.decidir`: los meses
2016+ ya se usaron para elegir la ruptura, así que esta ronda ordena qué medir y no puede promover nada, pase o no pase.
Pregunta 1 (¿gana?): no, ninguna de las 3. R2 tiene la señal que se buscaba (un filtro de desempeño propio, fijado antes, separa meses
buenos de malos en las dos eras y le gana a prender meses al azar), pero el criterio de costo adverso lo tumba: con 1,0 pip de spread
desde 2016 y 2,0 antes, la serie filtrada queda en −1,2 R por mes. R3 apunta bien en las dos eras sin potencia. R4 no explica el cambio.
Pregunta 2 (¿de dónde?): la ganancia de 2016+ viene casi entera de 2022–2025, los años del diferencial de tasas abierto y la caída del
yen; 2012–2015 (Abenomics) fue el otro tramo bueno. Las dos son épocas de tendencia larga del yen por política, que es la justificación
económica del pre-registro, pero la eficiencia de tendencia a 60 días no alcanza para separarlas con significancia (p 0,23). El filtro de
12 meses funciona porque los tramos duran años, no porque sepa por qué empiezan.

Diagnóstico de grilla: cero grilla paramétrica (regla congelada; un K fijado y dos diagnósticos publicados; un umbral por estado).
Episodios: 156 meses DESC, dos tramos buenos (2012–2015 y 2022–2025) y la regla de corte tiene ≈ 12 cambios de estado en 23 años: son
pocos episodios independientes, que es por qué la potencia es baja.
Frecuencia: ≈ 210 operaciones por mes con la regla prendida; el filtro K = 12 la deja prendida 46 % de los meses.

## Decisión pre-registrada
- R1: no estable por el criterio (2022 pesa 52 %). La ventaja vigente es un tramo de unos 4 años, no un régimen parejo desde 2016–2018.
- R2: no pasa (adverso < 0). No queda pre-registrada para REP. Igual se publica como regla de corte para el forward, como fijó el
  pre-registro: apagar el mes si la suma del R neto de los 12 meses anteriores es ≤ 0. Hoy (con DESC hasta 2026-07) está prendida.
- R3: SIN_POTENCIA. R4: NO_CONFIRMA.
- Ninguna pasa en DESC, así que no se abre REP ni se pregunta nada a Nico sobre REP. El HOLDOUT A5 sigue cerrado.

MEDIDO: estabilidad por año 2003–2026 en DESC; regla de corte por desempeño propio (K = 12, con 6 y 24 como diagnóstico) con placebo de
meses al azar y costo adverso; tendencia y volatilidad a 60 días como estados causales, con placebo circular y lectura por era.
NO MEDIDO: REP de nada (no hacía falta); el costo real del par en el venue de Nico (el spread de la CSV es supuesto: es lo que decide R2);
variables de política (diferencial de tasas, intervenciones) como estado, que sería la siguiente condición candidata; meses seguidos en
lugar de sólo DESC para las ventanas (diferencia declarada).

Aporte al referente: convierte «ventaja de régimen» en algo operable y medido: una regla de corte simple que se habría apagado en 2003–2011
y prendido en 2012–2015 y 2022–2025, con su costo en el régimen actual (≈ 1,3 R/mes) y su límite (no sobrevive al costo adverso). Le dice
al forward qué vigilar: el spread real de USDJPY y si el filtro de 12 meses se apaga.
