# EXTERNAS-ESCALA: resultado DESC y REP (2026-12-01)

Estado: RESULTADO — campaña pre-registrada en `PREREGISTRO.md` (198 pruebas). Holdout A5 y terminal sin abrir.

- **Fase 0:** 67 de 198 pasan la fricción (H4 63, H1 4, M15 0). **Calibración contra ticks:** 47 de 67 calibran.
- **DESC (BH q 0,10):** 2 nominadas, las dos de **EXT-GAUSSIAN-TREND-3R en H4** (`sampling` 14; `mult_banda` 1,414 y 2,0).
  - E240V136: n 3.638, R bruto +0,065 (p 0,002), 85 % de años positivos, R neto −0,020; operable (fricción ≤ 0,08 R) +0,031.
  - E240V137: n 1.149, R bruto +0,118 (p 0,0008), 85 % de años positivos, R neto +0,032; operable +0,123.
  - Bruto positivo en los 4 instrumentos (NQ, ES, YM, GC). Hay meseta: las vecinas V132–V139 tienen bruto positivo, aunque sin pasar BH.
- **REP (K49):** potencia en días al nivel LORD++ de 0,061 y 0,074, lejos de 0,80. **`SIN_POTENCIA_PREVIA`**: REP no se lee y la
  idea queda VIVA, no confirmada ni refutada.
- **Muertas:** las demás 196 (fase 0, calibración o DESC), con alcance «esta traducción en su escala».

Siguiente paso posible: Gaussian Trend en H4 como familia propia en la fábrica (más instrumentos → más N) y réplica en RTY/EMD, que
quedaron reservados. El neto es chico frente a la fricción: sólo el subconjunto operable tiene margen.

## Actualización 2026-12-01: confirmación sin forward
Ver `../gaussian_h4_sin_forward_20261201/RESULTADO.md`.
- **Transferencia a 8 mercados no accionarios:** el bruto se transfiere y supera al placebo de exposición (t 3,1 / 2,6), pero el neto es
  negativo (−0,03 / −0,06 R). Confianza como estrategia neta multi-activo: **BAJA**.
- **En los índices de EE. UU.** sigue viva y sin potencia.
- **Piso de 0,5 pts** en `emitir_espaciadas`: afecta a toda traducción usada en instrumentos de precio bajo.
- **Corrección 2026-12-01:** la primera lectura de la confirmación usó un reloj equivocado en 5 mercados. Con el reloj corregido: bruto
  +0,085 / +0,045, placebo t 3,15 / 2,13 y neto −0,013 / −0,054. El veredicto (BAJA) no cambia.

## Diagnóstico de mecanismo (agregado el 2026-12-01 para la guarda K55/K56)
Diagnóstico de grilla: familia Gaussian Trend H4, 7 variantes V132–V137 y V139, en DESC (`tools/diagnostico_grilla.py` sobre
`OPS_DESC_REP.csv.gz`, contando sólo las filas con operación). Lectura:
- operaciones por celda 1.150 / 2.228 / 3.639 (mín / mediana / máx), sin celdas casi vacías;
- **número efectivo de variantes 2,21:** la «meseta» de V132–V139 son ≈ 2 reglas distintas, no 7 confirmaciones independientes;
- ninguna perilla inerte.

Episodios: los dos nominados tienen el 85 % de los años con bruto positivo en DESC (detalle por año en `DESC.json`). El archivo de
operaciones guarda la presencia de operación por variante (1/0), no el R: los episodios en R salen de `DESC.json`, no de este diagnóstico.
