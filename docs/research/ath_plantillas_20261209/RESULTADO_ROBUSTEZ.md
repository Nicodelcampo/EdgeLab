# ATH-PLANTILLAS: mesetas, permutaciones y Monte Carlo (resultado, 2026-12-09)

Estado: RESULTADO del diagnóstico pre-registrado en `PREREGISTRO_ROBUSTEZ.md` (51 celdas contadas, ninguna elegida). Datos: `RESULTADO_ROBUSTEZ.json`.

| Candidata | Celdas con R > 0 (DESC) | Mediana / plantilla | Permutación de signo mensual (DESC+REP) | Máximo drawdown en R (p5 / p50) | Ventanas de 12 meses negativas (p50) |
|---|---|---|---|---|---|
| IBS-NQ | **20/20** (+0,12 a +0,31) | +0,18 / +0,18 | p 0,001 | −14,7 / −7,9 | 15 % |
| Donchian-GC | **23/25** | +0,07 / +0,10 | p 0,011 | −22,8 / −12,1 | 24 % |
| TT-NQ | **6/6** (+0,13 a +0,15) | +0,14 / +0,14 | p 0,007 | −22,5 / −12,0 | 23 % |

**Lectura:** las tres son **MESETA**, no pico: la celda de la plantilla está en la mediana de su vecindad. Las salidas más tardías de IBS
(0,6–0,7) dan más que la plantilla; no se adopta (sería elegir en DESC). Donchian-GC tiene una franja débil en canal 140, sin cambio de
signo relevante. El Monte Carlo dimensiona: un drawdown típico de 8–12 R y 1 de cada 4–7 años negativo, que se usa para fijar el tamaño
y el corte de riesgo del forward, no para decidir.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: este documento no decide; mide la forma de tres candidatas cuya lectura está en RESULTADO.md y RESULTADO_LOTE2.md: IBS-NQ `FORWARD_REGLA`, Donchian-GC `FORWARD_REGLA`, TT-NQ `FORWARD_LO_MAS_SIMPLE`.

Frecuencia: IBS-NQ 1.52 ops/mes, +0.277 R/mes, t mensual 1.36, 42 meses; Donchian-GC 2.65 ops/mes, +0.386 R/mes, t 1.43, 40 meses; TT-NQ 2.24 ops/mes, +0.258 R/mes, t 1.28, 42 meses (REP).

Diagnóstico de grilla: IBS-NQ: 20 variantes; operaciones por celda 133/318/487 (mín/mediana/máx); 0 celdas casi vacías (< 48 op.); número efectivo de variantes sin calcular (el JSON guarda R y n por celda, no la serie mensual); perillas inertes: ninguna; Spearman(operaciones, R) -0.779 (las celdas que operan más rinden menos por operación).

Diagnóstico de grilla: DONCH-GC: 25 variantes; operaciones por celda 254/371/609; 0 celdas casi vacías (< 56 op.); número efectivo sin calcular (mismo motivo); perillas inertes: ninguna; Spearman(operaciones, R) -0.236.

Diagnóstico de grilla: TT-NQ: 6 variantes; operaciones por celda 280/320/380; 0 celdas casi vacías (< 48 op.); número efectivo sin calcular (mismo motivo); perillas inertes: ninguna; Spearman(operaciones, R) -0.829.
