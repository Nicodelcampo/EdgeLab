# Cómo reconocer rápido si una idea vale una prueba (2026-12-12)

Estado: VIGENTE — guía de triage para el generador y para quien proponga una idea. Lo medido está en `RESULTADO.md`; lo que no, en
`MEDIDO_Y_NO_MEDIDO.md`. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Cinco preguntas, en este orden. Las tres primeras se contestan en minutos con lápiz y matan la mayoría de las ideas antes de gastar una
prueba. El orden sigue lo que se midió en EdgeLab, no sólo la literatura.

## 1. ¿Puede confirmarse? — potencia previa (MEDIDO, vinculante)
`presupuesto.potencia_lapiz(n_desc, n_rep, efecto, sd, competidoras, publicado)`. Hace falta saber cuántas operaciones tendrá la idea
en DESC y en REP, el desvío por operación (de una tabla parecida o de la volatilidad del horizonte), y contra cuántas variantes compite.
Regla de bolsillo de la cadena vigente: para confirmar un efecto `e` en R con desvío ≈ 1 R hacen falta ≈ (2,49 / 0,1)² ≈ 600 operaciones
en REP sólo por la puerta MDE, y para potencia 0,8 la confirmación pide e·√n_rep / sd ≳ 2,33 + 0,84 (BH q 0,10 entre 10 hipótesis). Si no llega, la respuesta es SUBIR_N (canasta, más
historia, más frecuencia), no probar igual. Medido contra el banco plantado: predice qué señal se detecta con AUC 0,94.

## 2. ¿Quién paga? — mecanismo económico (MEDIDO, ya es el prior)
Una idea con alguien del otro lado que paga por algo (cobertura, liquidez, calendario de flujos, vencimientos, restricciones
institucionales) siguió viva el doble que una regla técnica (0,67 contra 0,32 en FACTORES). Es la señal barata más fuerte y la única que
importa del texto: sumarle otras señales textuales no mejoró nada (AUC 0,636 contra 0,638). Fuentes: Hsu-Kalesnik-Viswanathan 2015
(«intuitive»), Harvey-Liu-Zhu 2016, Arnott-Harvey-Markowitz 2019.

## 3. ¿El bruto aguanta el costo, achicado? (corrección declarada)
`presupuesto.bruto_esperado(bruto, publicado)` y la puerta COSTO_ALTO (bruto ≥ 2 × costo ida y vuelta). Un efecto publicado se ve 58 %
más chico después de publicarse; uno elegido por nosotros en la misma muestra, al menos 26 % más chico (McLean-Pontiff 2016). La caída
es mayor cuanto más vieja la publicación (Falck-Rej-Thesmar 2021) y cuanto más costoso operarlo (Novy-Marx-Velikov 2016): las ideas
intradía de alta frecuencia en índices mueren por costo antes que por señal (en FACTORES, intradía 0,28 contra 0,43).

## 4. ¿Cuántas cosas se probaron para llegar acá? (NO MEDIDO acá; el registro global ya lo cuenta)
Una idea que sale de una grilla, barrido o «la mejor celda» siguió viva menos (0,26 contra 0,42). Cada variante probada sube la vara:
t > 3 en vez de 2 (Harvey-Liu-Zhu 2016), Sharpe deflactado y largo mínimo de backtest (Bailey-López de Prado 2014). Si el texto de la
idea no puede decir cuántas variantes la precedieron, contarlas antes de leer su t.

## 5. ¿Ya lo probamos? — antecedente en el libro (descriptivo)
`python tools/antecedentes.py "<idea>"` y `triage.antecedente`. Cuando la idea anterior más parecida siguió viva, la nueva siguió en
10 de 11 casos; cuando murió, la nueva NO murió más que el promedio (0,50): el parecido con un fracaso no alcanza para descartar, hace
falta decir qué cambia (memoria activa ya lo exige).

## Lo que NO sirvió como señal barata en EdgeLab
- Amplitud (canasta, multiclase, ≥ 3 instrumentos): al revés de lo esperado (0,28 contra 0,41 de seguir viva). La amplitud ayuda a la
  potencia (pregunta 1), no al prior: juntar clases diluye un mecanismo que vive en una sola (F-POTENCIA-FRECUENCIA-Y-N-EFECTIVO).
- Complejidad del texto (muchos números y condiciones): plano.
- «Prima» como palabra: plano; lo que importa es que haya mecanismo (pregunta 2), no la palabra.
- Ajustar pesos a las señales: la logística en el 60 % viejo dio 0,48 en el 40 % nuevo. Con 185 ideas, pesos unitarios o nada.

## Fuentes
McLean & Pontiff 2016, «Does academic research destroy stock return predictability?», JF 71(1). Falck, Rej & Thesmar 2021, «Why and
how systematic strategies decay», arXiv 2105.01380. Novy-Marx & Velikov 2016, «A taxonomy of anomalies and their trading costs», RFS
(NBER w20721). Jensen, Kelly & Pedersen 2023, «Is there a replication crisis in finance?», JF (NBER w28432). Harvey, Liu & Zhu 2016,
«… and the cross-section of expected returns», RFS. Bailey & López de Prado 2014, «The deflated Sharpe ratio», JPM. Hsu, Kalesnik &
Viswanathan 2015, «A framework for assessing factors and implementing smart beta strategies», JII. Arnott, Harvey & Markowitz 2019,
«A backtesting protocol in the era of machine learning», JFDS. Altmejd et al. 2019, «Predicting the replicability of social science
lab experiments», PLOS ONE. Dawes 1979, «The robust beauty of improper linear models», American Psychologist.
