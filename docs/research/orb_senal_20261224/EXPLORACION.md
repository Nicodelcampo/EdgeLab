# ORB de NQ con contexto: ¿qué días y qué rupturas tomar?

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin medir; las sesiones previas de cualquier bloque entran sólo como pasado del contexto, igual que en la regla congelada). Unas 440 miradas: 171 filtros, 125 puntajes y tamaños, 24 lecturas de ridge, 28 de meseta y piezas, 76 de selección cruzada y 15 cortes.

**Conclusión: ningún filtro de la ruptura mejora la regla. Queda una pista débil: con las mismas operaciones, poner más tamaño cuando ayer, la noche y el empuje de la mañana son más fuertes. Sharpe 2,62 → 2,94, p corregido 0,12. No cambia la regla de papel.**

## Reproducción
| | Ops | Neto R | Sharpe |
|---|---:|---:|---:|
| Publicado (`m1nt8_v2`) | 817 | 0,127 | 2,60 |
| `regla.py` con `data/m1nt8` | 805 | 0,131 | 2,67 |
| `regla.py`, reloj correcto | 785 | 0,130 | 2,58 |
| Panel de esta tanda, reloj correcto (**base**) | 784 | 0,131 | 2,62 |

Las 805 son todas publicadas; las 12 que faltan son por la versión de datos. Lo que sigue usa el reloj correcto (la vela lleva la hora de inicio).

## Filtros sobre la base (171)
- Volumen contra la misma hora, tamaño del rango, forma de la vela, otros índices, tendencia interna, niveles de ayer y de la noche, datos de 08:30, 10:00 y 14:00.
- Sólo 2 de 167 medibles suben el Sharpe, y casi nada: rango sin barrida previa del lado opuesto (+0,10) y entrar antes de las 12:00 (+0,01). p corregido 0,57 a 0,69.
- Lo elegido en años pares empeora en impares y al revés: 10 de 10. El orden entre mitades casi no coincide (0,08).
- El volumen relativo y los días de dato no ayudan.
- Ridge con todos los rasgos: Sharpe cruzado 1,3 a 1,9. Sólo con los tres contextos: 2,4 a 2,6, igual que la base.

## Contexto continuo
- Reemplazar 2 de 3 por una suma con corte no mejora de forma estable: 1,9 a 2,8 según el corte.
- **Pista:** no tocar las entradas y dar tamaño 0,5 a 1,5 según ayer + noche + empuje. Empuje = volumen con signo del rango, deriva del rango, movimiento desde la apertura y lugar de los otros índices.

| NQ 2018+ | Ops/mes | R | t | Sharpe | Pares / impares | Sin 3 mejores meses | Años | Caída R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Base | 13,1 | 0,131 | 4,5 | 2,62 | 2,83 / 2,34 | 2,49 | 9/9 | −6,5 |
| Tamaño por puntaje | 13,1 | 0,154 | 4,9 | 2,94 | 3,03 / 2,80 | 2,86 | 9/9 | −7,4 |
| Corte: puntaje > 0,5 | 9,4 | 0,188 | – | 3,02 | 3,13 / 2,86 | – | 9/9 | – |

A favor
- Meseta: 24 vecinas entre 2,71 y 3,02.
- Bruto por tercio de puntaje: 0,02 / 0,15 / 0,27.
- Fuera de NQ 2018+, ordena en NQ, ES y YM 2008–2017 juntos (t por día 3,1).

En contra
- p corregido 0,12 contando sólo 125 de las 440 miradas; con todas sería peor.
- El empuje se armó mirando también esos otros mercados y épocas: esa evidencia no es independiente.
- En NQ 2008–2017 solo, t 1,0; en ES, YM y RTY 2018+, t 1,0. RTY va al revés.
- El corte es inestable: 2,78 / 3,02 / 2,69 / 2,19 con umbrales 0,4 a 0,7.
- Al elegir el rasgo en una mitad y medirlo en la otra, la mejora queda en +0,1 a +0,2 de Sharpe. Eso es lo esperable, no +0,3.

## Por qué falla en 2008–2017
| | Neto 2008–17 → 2018+ | Por costo | Por bruto | 2008–17 con el costo de hoy |
|---|---:|---:|---:|---:|
| NQ | −0,008 → 0,131 | 0,074 | 0,066 (t 1,7) | 0,066 (t 2,5) |
| ES | −0,037 → 0,076 | 0,069 | 0,044 (t 1,1) | 0,032 (t 1,3) |
| YM | −0,041 → 0,023 | 0,046 | 0,018 (t 0,5) | 0,005 (t 0,2) |

- Con el reloj correcto NQ no pierde fuerte: queda en cero. **Algo más de la mitad del salto es costo:** el roce pasó de 0,092 R a 0,019 R al subir el índice. El resto es bruto más bajo, no distinguible del ruido.
- El 0,066 R de 2008–17 a costo de hoy se parece al 0,057 de REP: es el número sensato para planear.
- La volatilidad no da una regla: VIX sobre 25 fue lo mejor en 2008–17 y no en 2018+.
- **Cuándo operarla:** con costo de hasta 0,05 R. Hoy se cumple casi siempre (0,007 a 0,017 R desde 2021): sirve de alarma, no de filtro. En 2008–17 pocas llegaban (74 de 921, neto 0,068).

## Sigue
1. Anotar el puntaje en el papel junto a cada operación, sin cambiar tamaño ni entradas.
2. No buscar más filtros de esta regla sobre DESC.

Literatura: el impulso intradía es más fuerte con volatilidad, volumen y datos macro (Gao y otros, SSRN 2440866), y cuando los dealers cubren gamma negativa (Baltussen y otros, 2021). Acá, en el ORB ya filtrado, volumen y macro no lo repiten.

Archivos: `base.py` y `senales.py` (panel y rasgos), `regimen.py`, `criba.py`, `puntaje.py`, `tamano.py`, `cierre_pista.py`. Se corren en ese orden con `ORB_TMP` apuntando a una carpeta temporal.
