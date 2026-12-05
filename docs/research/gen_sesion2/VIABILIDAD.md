# Generador viable (modo agrupado): SESION2

Estado: GENERADO (tools/generador_viable.py). Plantillas: `config/generador/plantillas_sesion_v2.json`. Instrumentos: NQ, ES, YM, RTY.

- **Reglas por instrumento:** 44 (detalle en VIABILIDAD_POR_INSTRUMENTO.csv); **mecanismos-celda:** 11; **elegidos:** 9.
- **Compuertas:**
  - G1 fricción/riesgo, G2 ventaja requerida ≤ 0.07 y G3 N, en TODOS los instrumentos;
  - G4 agrupado: MDE de la lectura REP+HOLDOUT con el N efectivo (correlación de mercado entre instrumentos) ≤ la ventaja creíble.
- **Modo:** EXPLORATORIO (EF3 DESC): se eligen las que pasan G1–G3; G4 es información; REP individual SIN_POTENCIA_PREVIA; la confirmación es de canasta.

| grupo | mecanismo | n_lectura | m_por_dia | rho | n_efectivo | edge_requerido_max | mde_R | ventaja_creible_R | prop_todos | elegida | motivo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AFS | falso_quiebre_manana_sesion | 4596 | 2.67 | 0.87 | 1877 | 0.0666 | 0.0299 | 0.0223 | True | True | falla G4 agrupado (potencia) |
| VCS_u0p8 | compresion_precio_sesion | 1058 | 2.31 | 0.87 | 497 | 0.0597 | 0.0656 | 0.0256 | True | True | falla G4 agrupado (potencia) |
| NDR_u0p4 | noche_vs_dia_reversion | 1468 | 2.41 | 0.87 | 660 | 0.047 | 0.066 | 0.0314 | True | True | falla G4 agrupado (potencia) |
| VCS_u0p7 | compresion_precio_sesion | 430 | 2.02 | 0.87 | 228 | 0.0604 | 0.0895 | 0.0235 | True | True | falla G4 agrupado (potencia) |
| LNR | londres_a_nueva_york_rev | 540 | 2.23 | 0.87 | 261 | 0.0416 | 0.1122 | 0.0339 | True | True | falla G4 agrupado (potencia) |
| NDR_u0p7 | noche_vs_dia_reversion | 383 | 2.25 | 0.87 | 184 | 0.0388 | 0.1346 | 0.0345 | True | True | falla G4 agrupado (potencia) |
| AER | asia_reversion_sesion | 418 | 2.28 | 0.87 | 198 | 0.0301 | 0.1391 | 0.0373 | True | True | falla G4 agrupado (potencia) |
| VIE | viernes_reversion_sesion | 203 | 2.2 | 0.87 | 100 | 0.0626 | 0.1422 | 0.0246 | True | True | falla G4 agrupado (potencia) |
| VIS | vispera_feriado | 212 | 3.45 | 0.87 | 68 | 0.0611 | 0.1814 | 0.0269 | True | True | falla G4 agrupado (potencia) |
| SES_SIEMPRE | control_sesion | 6196 | 3.45 | 0.87 | 1988 | 0.0445 | 0.0399 | 0.0324 | True | False | control de exposición (no se nomina) |
| LUN | lunes_reversion_semana_previa | 109 | 2.12 | 0.87 | 55 | 0.0503 | 0.2334 | 0.0319 | True | False | falla G1/G2/G3 en algún instrumento |
