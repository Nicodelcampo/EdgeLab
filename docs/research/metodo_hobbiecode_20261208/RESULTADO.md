# METODO_HOBBIECODE: resultado (2026-12-08)

Estado: RESULTADO — EF2. Pre-registro `PREREGISTRO.md` (commit anterior a la corrida; registro global METODO-HOBBIECODE-20261208, 2 pruebas).
Datos: sólo meses DESC de A5 (M1NT8 H1, 2008-01 → 2025-07). REP, HOLDOUT A5 y TERMINAL sin leer.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Herramienta: `tools/metodo_hobbiecode.py`. Datos: `RESULTADOS.json`. Duración: 17 minutos.

## Veredicto: NO_LANZAR. La fricción se come el método en futuros H1, y lo poco que le gana al azar es exposición, no momento

| Proceso (cartera de 10 reglas regenerada cada año 2010–2025) | Sharpe fuera de muestra | t | Orígenes positivos |
|---|---:|---:|---:|
| Con los filtros de hobbiecode (primario) | −1,47 | −4,44 | 3 de 16 |
| Sólo el t previo, sin filtros | −1,26 | −3,82 | 2 de 16 |
| Placebos de dirección (media de 20) | −1,71 (sd 0,34) | | |
| Placebos de timing, mismo lado (media de 20) | −1,40 (sd 0,38) | | |

| Prueba | Diferencia real − placebo | p | q BH |
|---|---:|---:|---:|
| P1 contra placebo de DIRECCIÓN | +0,24 | 0,29 | 0,57 |
| P2 contra placebo de TIMING (mismo lado) | −0,07 | 0,62 | 0,62 |

1. **La fricción decide.** El universo de 13.860 reglas en 14 futuros generó 13,1 millones de operaciones de 7 barras H1.
   - Por operación: bruto medio +0,007 R, fricción media 0,207 R, neto −0,200 R (R = 1 ATR(20) H1).
   - La fricción es 2,6 veces el tope de 0,08 R de la guarda K4–K9 y unas 30 veces la ventaja bruta media.
   - Con una tenencia de 7 horas, ninguna selección dentro de este universo compensa el costo: el proceso pierde en 13 de 16 años.
2. **Lo que le gana al azar de dirección es exposición.**
   - Contra el placebo de dirección el proceso queda en el percentil 0,75 (+0,24 de Sharpe, sin significancia).
   - Contra el placebo que conserva el lado y cambia el momento, la diferencia desaparece (−0,07).
   - El universo es 77 % largo: lo poco que la elección acierta es estar comprado, que se consigue sin builder. Es la hipótesis
     «beta, no acierto» del pre-registro.
3. **Los filtros de hobbiecode no ayudan.**
   - Con ellos: −1,47. Sin ellos: −1,26.
   - Casi ninguna regla los cumple todos: 0 a 2 por origen. El umbral relativo quedó en 3 de 6 filtros hasta 2014 y en 2 de 6 desde 2015.
   - La causa medida es «menos de 7 pérdidas seguidas», que con cientos de operaciones previas casi nadie cumple (ver el pre-registro).
4. **Sin potencia para lo que importa.**
   - El MDE con potencia 0,8 es 0,82 de Sharpe.
   - Una ventaja del tamaño de las cuentas auditadas de hobbiecode (0,2–0,5) no se detectaría aunque existiera.
   - Pero acá el nivel absoluto es −1,5: no es un nulo sin potencia, es un proceso que pierde plata con estos costos.

Diagnóstico de grilla: sin grilla de proceso. El universo tiene 990 reglas por instrumento: 33 contextos por 30 gatillos del catálogo por
defecto.
- Operaciones por regla en NQ: mediana 713.
- Elegibles por origen: 31 a 51 hasta 2014, 518 a 781 desde 2015.
- Activos distintos en la cartera: 6,5 de media. Concentración máxima de riesgo por activo: 0,26.
- Curva por antigüedad: plana y negativa (−0,7 a −2,1 según los años desde el origen). No hay una ventaja que decaiga.
- Valores extremos: 2.254 operaciones con |R bruto| > 20. Se revisaron las de ES y son movimientos reales (Brexit, 23-jun-2016; Fed,
  18-dic-2024), operados por muchas reglas a la vez. No se recortan (regla congelada).

Episodios: Sharpe por origen −5,7 a +2,0.
- Positivos: 2020 (+2,0), 2023 (+0,9) y 2025 (+1,2, sólo enero a julio).
- El resto, de −0,3 a −5,7.
- Sin los filtros, sólo 2019 y 2025 son positivos.

## Qué dice esto del método y de lo que pasamos por alto

- **La parte del método que sí transfiere es la conclusión de la revisión:** una cartera regenerada de reglas del builder no tiene, en
  este universo, información de momento por encima de su exposición. Lo que el builder «encuentra» con estos bloques es beta.
- **Lo que esta prueba no cubre** (alcance preciso, no se amplía la muerte):
  - la búsqueda genética de StrategyQuant, más amplia que este catálogo fijo;
  - la salida que él agrega después con Improve. Stops y objetivos más largos bajan la fricción en R
    (`F-STOP-GRANDE-FRENTE-A-FRICCION`);
  - temporalidades más largas: él opera H1 a H8, y una de sus cuentas es H8 sin cambios desde 2023;
  - CFD y FX de Darwinex, con otros costos y sin rolls;
  - Monte Carlo y permutación de parámetros.
- **La variante con más chance es la de horizonte largo.** Con 7 barras D1 o H8, la fricción en R cae a una fracción (≈ 0,03–0,06 R por
  operación). Necesita series con roll ajustado (K68: `edgelab.metasimu.datos_fut`) y bloques válidos en D1: es otro pre-registro, no
  una relectura de este.
