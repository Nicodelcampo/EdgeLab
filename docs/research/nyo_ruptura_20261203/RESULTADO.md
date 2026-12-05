# NYO_RUPTURA: resultado (2026-12-03)

Estado: RESULTADO — EF2, meses DESC de A5 (2006–2026-09), pre-registro `PREREGISTRO.md` (2 pruebas, BH q 0,10). Holdout sin leer.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Datos: `RESULTADO.json`.

Corrida descartada: la primera versión (`DESCARTADA_V1_RESULTADO.json`) usaba un simulador propio que permitía re-entrar una barra antes
que el motor calibrado de la Fase 2 (K28). Se alineó la convención, se agregó la prueba de paridad
(`tests/research/test_nyo_ruptura.py`) y se relanzó; las conclusiones no cambian.

| Activo | Ops señal | R neto señal | R bruto señal | R neto control (n) | Contraste | t | p (1 cola) | BH |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ES | 631 | −0,019 (t −0,35) | +0,125 | −0,123 (3.309) | +0,104 | 1,74 | 0,041 | pasa |
| YM | 656 | +0,055 (t 1,02) | +0,156 | −0,077 (3.372) | +0,133 | 2,25 | 0,012 | pasa |
| NQ (referencia, ya minado) | 699 | +0,096 (t 1,76) | +0,214 | −0,074 (3.463) | +0,169 | 2,85 | 0,002 | fuera de BH |

## Lectura
- **La información existe y transfiere.** En ES y YM, comprar la ruptura del rango de 24 horas a la apertura de Nueva York rinde ≈ 0,10–0,13 R
  más que comprar a la misma hora sin ruptura. Pasa BH en los dos activos no minados. No es la tendencia del índice: el control tiene la
  misma exposición comprada.
- **No es operable sola.** El neto por operación es ≈ 0 en ES y +0,055 R (t 1,02) en YM. La fricción canónica (≈ 0,10–0,15 R por operación
  con este stop) se come casi todo el bruto. Una parte del contraste viene de que el control pierde (comprar en la apertura sin ruptura
  rinde −0,08 a −0,12 R neto), no de que la señal gane mucho.
- **Candidata por la regla pre-registrada sólo en YM** (pasa BH y media > 0), pero la réplica NO se abre ahora: con ≈ 190 operaciones en los
  meses REP y +0,05 R por operación, la potencia es ≈ 0,1 (K27). Queda como PISTA_VIVA de información, no de P&L.
- Años: ES 10/21 positivos, YM 15/21; el peor año es 2016 en los dos (−19,7 y −18,8 R).

Diagnóstico de grilla: no aplica — una celda congelada de antemano (lookback 24, horas 9–11, stop 1,5 × ATR20, objetivo 3 × ATR20, 24 barras).
Episodios: ES 43,8 % de meses positivos (peor mes −6,7 R); YM 52,8 % (peor mes −5,6 R); NQ 53,5 % (peor mes −11,6 R).

## Siguiente
- No ajustar la regla mirando esto. Lo útil es el **filtro**: «en la apertura, sólo comprar si rompe el rango del día» separa ≈ 0,1–0,2 R.
  Una hipótesis nueva y pre-registrada podría usarlo como filtro de otra regla de apertura con bruto más alto (por ejemplo T o RQ5), o
  como canasta NQ+ES+YM para ganar frecuencia antes de pensar en la réplica.
