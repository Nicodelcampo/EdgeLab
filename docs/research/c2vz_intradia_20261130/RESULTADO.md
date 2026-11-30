# C2VZ_INTRADIA: la ventaja de C2_VZ es de noche; en la sesión regular es ≈ 0 y la versión intradía no tiene ventaja (resultado, 2026-11-30)

Estado: RESULTADO — EF2, pre-registro [PREREGISTRO.md](PREREGISTRO.md) (2 pruebas contadas, BH q 0,10). Sólo meses DESC de A5,
2011–2026-09; holdout A5 y TERMINAL sin leer. Datos: `RESULTADO.json`. Herramienta: `python tools/c2vz_intradia_20261130.py`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## P2 — ¿de dónde sale la ganancia? (1.568 días comprados por la regla swing, 4 índices)
| Tramo | Media por día (ATR20) | t | IC 95 % |
|---|---|---|---|
| **Noche** (16:00 → 09:31) | **+0,067** | **3,72** | +0,032 a +0,103 |
| Sesión regular (09:31 → 16:00) | −0,005 | −0,19 | −0,052 a +0,043 (efecto mínimo detectable 0,060) |

- **Por índice, noche contra día:** NQ +0,050 / +0,034; ES +0,075 / +0,007; YM +0,063 / −0,025; RTY +0,093 / −0,061.
- **Lectura:** toda la ventaja se cobra de noche, en los cuatro índices. Es la prima nocturna de las acciones, más grande cuando la
  volatilidad implícita cae. P2 no pasa BH porque su prueba pre-registrada era la sesión regular > 0.

## P1 — versión intradía (compra 09:31, stop 0,5 × ATR20, salida 15:55)
- Neto **−0,036 R** por operación (n 1.597; t −1,03; IC 95 % −0,105 a +0,033; efecto mínimo detectable 0,087). Bruto +0,021.
- Por índice: NQ +0,061 (t 1,34), ES −0,051, YM −0,062, RTY −0,137.
- Control (la misma operación todos los días DESC): −0,061. La señal mejora al control en +0,025 R, pero no alcanza para cubrir la fricción.
- Episodios: 40 % de meses positivos, peor mes −12,8 R; 2026 −20,7 R.
- **Lectura:** NO_CONCLUYENTE con media negativa. Una cola sola en NQ (t 1,34, elegida al mirar) no se lleva a candidata.

## Qué significa
- **C2_VZ no se convierte en intradía sin perder la ventaja:** la ventaja está en la noche.
- **Para prop con plano diario,** la única forma compatible con su lógica es llevar la posición dentro de la sesión CME: comprar en la
  apertura de Globex (18:00 ET) y vender en la apertura regular (09:30). Así no cruza el plano de las 16:45.
  - Es una hipótesis nueva, sugerida por estos datos DESC: sólo puede probarse en meses no mirados (REP de A5) y con su propio pre-registro.

Diagnóstico de grilla: sin grilla. Una regla de un día con parámetros fijados antes, más la descomposición.
Episodios: por año en `RESULTADO.json` (P1 negativa en 9 de 16 años); la noche gana en los cuatro índices.

Aporte al referente:
- Se sabe dónde vive la ventaja de C2_VZ: de noche, no en la sesión regular.
- Eso descarta la versión intradía y deja una sola forma compatible con prop, a probar en datos no mirados.

## Adenda — C2VZ_GLOBEX: la señal dentro de la sesión CME (18:00 → 09:30 ET), sólo meses REP (pre-registro `PREREGISTRO_GLOBEX.md`, 1 prueba)
- **Neto +0,034 R** por operación (n 563; t 0,67; IC 95 % −0,065 a +0,133; efecto mínimo detectable 0,126): **NO_CONCLUYENTE**.
- **Bruto +0,084 R** (p 0,049): la fricción se come ≈ 60 %. Con stop 0,5 × ATR, la fricción pesa ≈ 0,05 R.
- **Por índice** (neto, todos positivos y ninguno significativo): NQ +0,028, ES +0,006, YM +0,050, RTY +0,068.
- **Episodios:** 41 % de meses positivos, peor mes −5,3 R. Positiva cada año desde 2023 (+10,0 / +7,9 / +6,8 / +6,2 R); negativa en
  2013, 2017 y 2020.
- **Lectura:**
  - Es la única forma compatible con prop de la lógica de C2_VZ, y en datos no mirados apunta en la dirección esperada, sin potencia para
    confirmar.
  - **No se ajusta el stop mirando estos datos.** Con un stop más ancho la fricción pesaría menos en R, pero eso sería una regla nueva,
    pre-registrada y probada en forward.
  - Queda como pista para forward en papel, sin pasar a candidata.

Aporte al referente: hay una versión de la lógica de C2_VZ que respeta el plano diario de las props y apunta bien en datos no mirados.
Falta potencia: decide el forward.
