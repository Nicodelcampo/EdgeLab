# CARRIL2_MULTICLASE: Carril 2 no se transfiere fuera de acciones (EN_CONTRA, Sharpe −0,32); en Tesoros la señal bruta existe (0,43 en exceso, t 2,1) pero la decide el costo (resultado, 2026-11-30)

Estado: RESULTADO — EF3, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (1 prueba, `CARRIL2_MULTICLASE`).
- Herramienta: `python tools/carril2_multiclase_20261130.py` → `RESULTADO.json` y `OPS.csv.gz` (11.003 operaciones, 290 meses).
- Datos: Yahoo con OHLC ajustado por dividendos, sha256 en `PROCEDENCIA.json`.
- Una primera corrida se cortó por un error de código (fechas repetidas en el cruce con la tasa) antes de calcular resultados; se arregló y se
  relanzó.

## Primario (canasta, 3 pb y exceso de caja)
- **Resultado:** Sharpe **−0,32** (t −1,57; IC95 −0,72 a 0,08; efecto mínimo detectable 0,51). **EN_CONTRA.**
- Con costo de estrés (6 pb): −0,66.
- Desde 2009: −0,35.

## Descriptivo
| Clase | Bruto | Neto (3 pb + exceso) | Fricción media |
|---|---|---|---|
| Tasas (TLT, IEF, IEI) | **0,68 (t 3,36)** | 0,13 | 0,041 R |
| Materias primas (SLV, USO, DBC) | 0,09 | −0,06 | 0,010 R |
| FX (FXE, FXY, FXA, FXB, UUP) | −0,02 | **−0,82 (t −3,72)** | 0,032 R |

- **Tasas, sensibilidad del costo (descriptiva):**

  | Medida | Sharpe | t |
  |---|---|---|
  | Bruto | 0,68 | 3,36 |
  | Bruto en exceso de caja | 0,43 | 2,10 |
  | 1,5 pb + exceso (costo de futuros ZN/ZF) | 0,28 | 1,37 |
  | 3 pb + exceso (primario) | 0,13 | 0,65 |

- **Tasas, por regla (bruto → neto):** IBS 0,68 → 0,16; TOM 0,52 → 0,23; TT 0,49 → 0,04; D7 0,29 → −0,14.

## Lectura
- **La ventaja de Carril 2 es propia de los índices de acciones.** En FX no hay señal: el bruto es ≈ 0 y el costo la vuelve negativa. En
  materias primas, tampoco.
- **En Tesoros hay una señal bruta real que sobrevive al exceso de caja (0,43, t 2,1).** Es coherente con el fin de mes de
  `tesoros_fin_de_mes_20261130`: el mismo flujo de liquidez y calendario en bonos.
  - Con stops chicos, el costo la decide: ≈ 0,28 con costo de futuros y ≈ 0,13 con 3 pb.
  - Elegir «tasas» después de ver esta tabla sería selección. Queda como pista, para medir con el costo real de ZN/ZF y en forward junto con la
    regla de fin de mes.
- Esto acota a Carril 2: no gana N transfiriéndose a otras clases. Su N extra está en más índices de acciones (8 extranjeros ya medidos) y en
  el forward.

Diagnóstico de grilla: sin grilla. Cuatro reglas congeladas y 11 ETF declarados; dos costos.
Episodios: FX negativo en la mayoría de los años; tasas con bruto positivo en 59 % de los meses.

Aporte al referente: descarta con datos la transferencia de Carril 2 fuera de acciones, para no invertir en esa vía. Encuentra que en Tesoros
la señal bruta existe y lo que decide es el costo de ejecución.
