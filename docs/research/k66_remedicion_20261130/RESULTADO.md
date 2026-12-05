# K66: Macro RP y MVC1 medidos en exceso de caja (corrección de medida, 2026-11-30)

Estado: RESULTADO — corrección de medida de pruebas ya contadas: no suma pruebas ni cambia reglas. Declarada en
`metasimu_v2_holdout_20261129/ADENDA_K66_FINANCIACION.md` §«Auditoría de alcance».
- Herramienta: `python tools/k66_remedicion_etf_20261130.py` → `RESULTADO.json`. Envuelve `_eval_weights` y resta la exposición neta
  ejecutada × la tasa a 13 semanas del día anterior.
- Holdout: sólo el de `MACRO_RISK_PREMIA`, abierto el 2026-11-27. Los meses HOLDOUT de MVC1 siguen sellados.

| Familia | Bloque | Retorno total (como se midió) | **Exceso de caja** | IC95 (exceso) |
|---|---|---|---|---|
| Macro RP (RP4, rotación curva/crédito) | DESC+REP 186 m | 0,37 (t 1,44) | **0,28** (t 1,10) | −0,22 a 0,78 |
| Macro RP (RP4) | HOLDOUT 63 m | 0,38 (t 0,87) | **0,29** (t 0,67) | −0,56 a 1,15 |
| MVC1 (tendencia CTA no-equity) | DESC+REP 186 m | 0,43 (t 1,68) | **0,24** (t 0,93) | −0,26 a 0,74 |

- **Macro RP pierde 0,09.** La canasta es RP4 sola, casi neutral en exposición: compra y vende el mismo peso, salvo en estrés de crédito. La
  quita estimada de 0,2 del 29-nov era demasiado dura. En el libro: P(>0) 0,89, sigue PROBABLE.
- **MVC1 pierde 0,19.** Su exposición neta media es mayor, porque compra la tendencia en bonos y oro. Sigue POSIBLE.
- **FXF3:** exposición neta ≈ 0 (compra y vende los mismos días). No se corrige; su pre-muestra ya está en exceso.
- **Motor V2:** corregido el 29-nov.
- **Cripto:** incluye funding real.
- **Carril 2, T+R, RQ5, SOM y Franklin:** son futuros, ya en exceso.

Diagnóstico de grilla: sin grilla; misma regla y mismos pesos, sólo cambia la medida (exceso de caja).
Episodios: la diferencia total − exceso es proporcional a la tasa. Pesa sobre todo en 2006–2008 y 2023–2026, con tasas de 4–5 %.

Aporte al referente: cierra la medición K66 de todas las familias en ETF. Macro RP queda mejor de lo que había estimado a mano, y MVC1 baja
lo esperado.
