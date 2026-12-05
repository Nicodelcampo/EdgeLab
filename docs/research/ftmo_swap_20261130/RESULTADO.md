# Swaps de CFD: Carril 2 en FTMO Swing pierde la mayor parte de su ventaja (resultado, 2026-11-30)

Estado: RESULTADO — sensibilidad de cuenta (no es una prueba de edge; no suma pruebas). Paso 5 de `revision_motor_20261130/REVISION.md`.
- Herramienta: `python tools/ftmo_swap_20261130.py` → `RESULTADO.json`. Usa el simulador calibrado `_mc_ftmo_100k` (K28).
- **Costo estimado, declarado (K34).** Financiación nocturna = tasa a 13 semanas + recargo del bróker. El recargo varía por bróker, de ahí la
  tabla de sensibilidad. Cota conservadora: cuenta todas las posiciones de Carril 2 como compradas.

## Arrastre de Sharpe por financiación (nocional abierto medio ≈ USD 126 por unidad de riesgo)
| Recargo | 2006–2026 | 2019–2026 (usado) |
|---|---|---|
| 0 % | 0,09 | 0,15 |
| 1,5 % | 0,17 | 0,23 |
| 2,5 % | 0,23 | 0,28 |
| 3 % | 0,25 | 0,31 |

## FTMO Swing 100K con Carril 2 (Sharpe en vivo base 0,50 en futuros)
| Recargo | Sharpe en CFD | R 300: P(cobrar) / valor esperado / ventaja por mes | R 400: P(cobrar) / valor esperado / ventaja por mes |
|---|---|---|---|
| sin swap (antes) | 0,50 | 0,24 / +559 / +39 | 0,33 / +1.618 / +86 |
| 0 % | 0,35 | 0,16 / +161 / +23 | 0,26 / +1.023 / +54 |
| 1,5 % | 0,27 | 0,13 / +1 / +16 | 0,23 / +760 / +40 |
| **2,5 %** | **0,22** | **0,11 / −92 / +12** | 0,20 / +596 / +31 |
| 3 % | 0,19 | 0,11 / −133 / +11 | 0,19 / +520 / +27 |

## Lectura
- **En CFD, Carril 2 queda en Sharpe ≈ 0,2–0,35:** con tasas de 4–5 %, la financiación se come la mitad o más de la ventaja.
- **FTMO Swing deja de tener sentido** con R de USD 300 (valor esperado ≈ 0 o negativo). Con R de USD 400 queda algo, pero 1 de cada 3 intentos
  muere por el límite diario (`cartera_operativa` §2).
- **Carril 2 se opera en futuros** (sin swap: el costo de llevar está en el precio y lo medido ya es exceso de caja) **o en ETF**: se compra
  con caja, y la caja ociosa cobra la tasa.
- Esto refuerza la elección de una sola cuenta: cuenta propia con futuros o ETF, no FTMO.

Diagnóstico de grilla: sin grilla. Cuatro recargos declarados, tres Sharpes de creencia y dos tamaños.
Episodios: el arrastre es mayor en 2006–2008 y 2023–2026, los años de tasas altas.

Aporte al referente: cuantifica un costo que faltaba (swap) y que cambia la decisión de cuenta: Carril 2 se ejecuta en futuros o ETF, no en
CFD de prop.
