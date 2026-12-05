# Generador viable (modo agrupado): SESION2

Estado: GENERADO (tools/generador_viable.py). Plantillas: `config/generador/plantillas_sesion_v2.json`. Instrumentos: NQ, ES, YM, RTY, GC.

- **Reglas por instrumento:** 56 (detalle en VIABILIDAD_POR_INSTRUMENTO.csv); **mecanismos-celda:** 12; **elegidos:** 0.
- **Compuertas:**
  - G1 fricción/riesgo, G2 ventaja requerida ≤ 0.07 y G3 N, en TODOS los instrumentos;
  - G4 agrupado: MDE de la lectura REP+HOLDOUT con el N efectivo (correlación de mercado entre instrumentos) ≤ la ventaja creíble.

| grupo | mecanismo | n_lectura | m_por_dia | rho | n_efectivo | edge_requerido_max | mde_R | ventaja_creible_R | prop_todos | elegida | motivo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AFS | falso_quiebre_manana_sesion | 5822 | 3.26 | 0.55 | 2591 | 0.1192 | 0.0241 | 0.0207 | True | False | falla G1/G2/G3 en algún instrumento |
| SES_SIEMPRE | control_sesion | 7943 | 4.35 | 0.55 | 2787 | 0.0526 | 0.0334 | 0.0321 | True | False | control de exposición (no se nomina) |
| NDR_u0p4 | noche_vs_dia_reversion | 2058 | 2.14 | 0.55 | 1261 | 0.0737 | 0.0453 | 0.0293 | True | False | falla G1/G2/G3 en algún instrumento |
| VCS_u0p8 | compresion_precio_sesion | 1264 | 2.24 | 0.55 | 750 | 0.0597 | 0.0544 | 0.0262 | True | False | falla G4 agrupado (potencia) |
| LNR | londres_a_nueva_york_rev | 737 | 1.88 | 0.55 | 497 | 0.0804 | 0.076 | 0.0307 | True | False | falla G1/G2/G3 en algún instrumento |
| VCS_u0p7 | compresion_precio_sesion | 477 | 1.98 | 0.55 | 309 | 0.0604 | 0.0781 | 0.0239 | True | False | falla G4 agrupado (potencia) |
| NDR_u0p7 | noche_vs_dia_reversion | 611 | 1.73 | 0.55 | 435 | 0.0668 | 0.0821 | 0.0316 | True | False | falla G4 agrupado (potencia) |
| GVZ | gvz_compresion_oro_sesion | 402 | 1.0 | 0.0 | 402 | 0.0537 | 0.0825 | 0.0299 | True | False | no cubre todos los instrumentos de la campaña |
| AER | asia_reversion_sesion | 596 | 1.87 | 0.55 | 403 | 0.048 | 0.094 | 0.0354 | True | False | falla G4 agrupado (potencia) |
| VIE | viernes_reversion_sesion | 278 | 1.96 | 0.55 | 182 | 0.1143 | 0.0984 | 0.0225 | True | False | falla G1/G2/G3 en algún instrumento |
| LUN | lunes_reversion_semana_previa | 165 | 1.72 | 0.55 | 118 | 0.0733 | 0.1484 | 0.0294 | True | False | falla G1/G2/G3 en algún instrumento |
| VIS | vispera_feriado | 269 | 4.39 | 0.55 | 94 | 0.0654 | 0.1573 | 0.0273 | True | False | falla G4 agrupado (potencia) |
