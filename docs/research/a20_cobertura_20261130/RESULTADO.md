# A20_COBERTURA: A20 cubre a Carril 2 (correlación −0,38, t −2,37): con 20 % del riesgo, igual Sharpe y 38 % menos de caída máxima (resultado, 2026-11-30)

Estado: RESULTADO — EF2, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (1 prueba, `A20_COBERTURA`).
- Herramienta: `python tools/a20_cobertura_20261130.py` → `RESULTADO.json`.
- Sólo meses enteramente DESC o REP: quedan **38** (2018-01 → 2025-07). El pre-registro estimaba 70 porque contaba los meses DESC+REP del
  calendario; la regla de excluir todo mes con un día de HOLDOUT o EMBARGO, declarada en el mismo pre-registro, deja 38. Se aplica la regla.

| Medida | Valor |
|---|---|
| Correlación mensual A20–Carril 2 | **−0,38** (IC90 −0,59 a −0,12; t de Fisher −2,37) → **CUBRE** |
| A20 en el peor quintil de meses de Carril 2 (8 meses) | +0,76 desvíos en promedio |
| A20 sola en estos meses | Sharpe −0,10 |

| Cartera (a volatilidad igual) | Sharpe | Peor mes (desvíos) | Caída máxima (desvíos) |
|---|---|---|---|
| Carril 2 sola | 0,40 | −2,21 | −3,34 |
| Carril 2 con 20 % del riesgo en A20 | 0,40 | **−1,42** | **−2,07** |

## Lectura
- **A20 es una cobertura de Carril 2, no un edge.** Gana cuando Carril 2 pierde (caídas que siguen, donde la reversión compra demasiado temprano).
  Con 20 % del riesgo no cuesta Sharpe y recorta la cola un 36–38 %.
- Su ventaja propia sigue sin demostrar: −0,10 en estos meses, vista por el vendedor y n 29 en el terminal.
- **Dónde sirve:** en una cuenta con Carril 2 en futuros, si la caída tolerable es la restricción, por ejemplo una prop swing de futuros o una
  cuenta propia con freno de caída.
- **Salvedad operativa:** A20 es un módulo del producto con licencia FundedSync. Corre sólo con su DLL en NT8; EdgeLab no lo porta
  (`CLAUDE.md`, estado al 2026-11-20). Para usarlo hace falta tener ese producto en la misma plataforma que Carril 2.
- **Muestra chica (38 meses):** el IC de la correlación va de −0,59 a −0,12; el signo es firme y el tamaño no.

Diagnóstico de grilla: sin grilla. Una correlación y un peso fijado de antemano (20 %).
Episodios: 8 meses del peor quintil de Carril 2; A20 positiva en la mayoría de ellos.

Aporte al referente: encuentra una cobertura medida para la pata confirmada (Carril 2) que baja la caída máxima sin costar Sharpe.
