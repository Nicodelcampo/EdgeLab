# ¿El acuerdo entre mercados dice cuánto arriesgar en T, R, Z y ORB_NQ? (2026-12-30)

Estado: CERRADA. Sólo DESC. Plan en `IDEAS.md`, subido antes de medir.
Frecuencia: no cambia; sólo cambia el tamaño de operaciones que ya existen.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** Las cuatro reglas ya ganaban; variar el tamaño no lo mejora de forma confiable. **Pregunta 2, ¿de dónde sale?** El contexto separa un poco las buenas de las flojas, pero desde 2020 no alcanza.

Tres variantes sobre 3.902 operaciones; juzgadas 3.066 (las primeras se usan para aprender).

| Medida | Correlación (p) | Sharpe parejo | Sharpe variable (p) | Mejora impares / pares / desde 2020 |
|---|---|---|---|---|
| ACUERDO entre mercados | 0,032 (0,048) | 1,96 | 1,83 (0,46) | −0,28 / −0,01 / −0,30 |
| JUNTOS, 243 factores y el acuerdo | 0,056 (0,008) | 1,96 | 2,02 (0,06) | −0,11 / +0,19 / −0,12 |
| JUNTOS sin el acuerdo | 0,056 (0,006) | 1,96 | 2,02 (0,07) | −0,12 / +0,20 / −0,10 |

- **El acuerdo no aporta.** Con el acuerdo o sin él, el modelo da lo mismo. Y no es parejo: el saldo de cero gana 0,073 y el de más dos, 0,020.
- **El contexto existe pero es chico.** El tercio alto gana 0,074 y el bajo 0,020, con el mismo signo en las cuatro reglas. Aun así, dar 1,5 y 0,5 empeora los años impares y desde 2020: lo que se gana eligiendo se pierde concentrando.
- **Queda:** el mismo tamaño para las cuatro. No probar otros cortes ni otras escalas.
