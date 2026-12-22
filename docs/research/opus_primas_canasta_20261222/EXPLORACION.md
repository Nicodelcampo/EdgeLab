# PRIMAS_CANASTA: concentrar la prima en pocas sesiones (2026-12-22)

Estado: EXPLORACION (sólo DESC, 660 variantes; nada confirmado)

**Resumen.** Intradía no aparece nada: el bruto sigue sin cubrir el costo. En swing sí hay una mejora con motivo económico: bonos, oro y materias
primas en tendencia pagan sobre todo después de un retroceso de una semana.

## Qué se miró
| Bloque | Variantes | Resultado |
|---|---:|---|
| M1 intradía: 4 familias × 9 condiciones × 6 ventanas (caída previa, dato, volatilidad alta…) | 216 | 0 con p < 0,05; 11 con neto > 0. Mejor: DUAL en días CPI/NFP/FOMC 18:30–15:55, bruto +0,119, neto +0,063 R, Sharpe 0,33, p placebo 0,23 |
| M2 swing: neteo, bandas, frecuencia, vol objetivo, riesgo por familia, retroceso, régimen | 48 | Neteo, bandas y vol objetivo no mejoran (la rotación ya es baja: costo 0,2 % anual). Riesgo por familia sube a 1,10 sólo porque pesa calendario, que en su HOLDOUT ya leído dio −0,44 |
| M3 retroceso en tendencia, swing e intradía; M4 días de CPI/NFP/FOMC por clase | 288 | Swing sí (abajo). Intradía sin acciones, el conjunto es negativo; sólo asoman bonos (126 operaciones) y CL (61) con caída de 1,5 desvíos, p 0,10 o más |
| M5 y M6: vecinos, demora, costos, futuros, FOMC cortado 13:55 | 108 | Ver abajo |

## Lo que queda: RETROCESO_EN_TENDENCIA sin acciones (swing)
Comprar GLD, TLT, IEF, LQD y DBC con exceso de 126 ruedas sobre SHY > 0, si en 5 ruedas cayó más de 1 desvío; mantener 10 ruedas (se renueva).

| Medida (DESC 2008–2026, 130 meses) | Regla | Siempre en tendencia | Canasta original |
|---|---:|---:|---:|
| Sharpe neto (sin los 3 mejores meses) | 0,98 (0,83) | 0,71 (0,53) | 0,84 (0,66) |
| Sharpe 2022+ | 0,48 | −0,17 | −0,03 |

- ETF: bruto 4,0 pb y costo 0,26 pb por día expuesto. Costo ×4: Sharpe 0,79. Entrar un día después: 1,19. IC 90 % 0,52 a 1,41; p 0,0005; q 0,017 sobre 659.
- Placebo que conserva la tendencia y corre los retrocesos: 0,44 (p 0,008). El promedio de los 81 vecinos da 0,76 contra 0,40 (p 0,008), sin elegir.
- Controles: con tendencia bajista −0,18; tras una suba de 5 ruedas 0,22.
- Contra «siempre en tendencia», mejora +0,27 con p 0,115; contra la canasta, +0,14 con p 0,33. Mezcla canasta + regla: 1,15, mejora +0,30 (p 0,038).
- Futuros ZN, ZB, GC, CL, HG con entrada 18:30: +0,25 R/mes neto, Sharpe 0,71, p 0,014, q 0,065; 2022+ 0,33; «siempre» 0,25 (p 0,04). Peor mes −2,6 R, caída máxima −9,9 R.
- Correlación mensual con IBS10: 0,16 (ETF) y 0,22 (futuros).

## Dudas
- Contra el mejor de 81 elegido al azar, la regla no destaca (p 0,17): lo que sostiene la idea es el promedio, no esta celda.
- 2022 y 2023 pierden; LQD casi no aporta (0,10) y en futuros HG tampoco (0,04).
- Con sólo DESC, el precio de hace 126 ruedas es la última fila DESC anterior a esa fecha: a veces mira más atrás que en vivo. Por lo mismo, la canasta de acá no es idéntica a la oficial.
- La versión en futuros está en R sin stop y cruza noches y fines de semana: sirve para capital propio o prop swing, no para prop intradía.

## Se descarta
- Filtrar las 5 familias por caída previa, día de dato o volatilidad alta para operar intradía.
- El rebote de índices tras retroceso (+0,18 R por sesión, Sharpe 0,59): 2022+ −0,47 y es pariente de `CAIDA_FUERTE`, que no replicó en REP.
- FOMC en metales y petróleo hasta 13:55: bruto +0,17, neto +0,11 R, p placebo 0,012 a 0,027, pero Sharpe 0,45 o menos y 0,6 días por mes.

Orden de corrida: `datos.py`, `m1_sesiones.py`, `m2_swing.py`, `m3_retroceso.py`, `m5_contraste.py`, `m6_candidato.py`.
