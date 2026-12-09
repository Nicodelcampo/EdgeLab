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
