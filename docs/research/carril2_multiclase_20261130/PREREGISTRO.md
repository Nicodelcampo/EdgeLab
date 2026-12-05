# CARRIL2_MULTICLASE: reglas congeladas de Carril 2 en tasas, materias primas y FX (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF3 (transferencia de reglas congeladas a otras clases de activo). Familia nueva `CARRIL2_MULTICLASE` (padre
`CARRIL2_A5`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): «dale con todos los pasos» (paso 6 de `revision_motor_20261130/REVISION.md`).

Cambio respecto a falla previa: Carril 2 se probó en índices de acciones (EE. UU. y 8 extranjeros) y en EMD. Acá se prueba en **otras clases
de activo**, con las mismas reglas y el mismo motor, para sumar N independiente a un mecanismo ya confirmado.

Antecedentes:
- `confianza_sin_forward_20261127` H1: transferencia a 8 índices, Sharpe 0,50 (t 3,02).
- `carril2_emd_20261127`.
- El motor V2 elige TOM en IEI y TIP y Turnaround Tuesday en XLK y SPY (`motor_v3_20261130`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K34: costo estimado y declarado, 3 pb base y 6 pb de estrés, como H1;
- K66: exceso de caja;
- K61: VBB con el VIX de EE. UU. no aplica a estas clases y se excluye.

Potencia previa: con el efecto de H1 (Sharpe 0,50) y ≈ 200 meses de canasta, potencia ≈ 0,9. Con la mitad del efecto, ≈ 0,4.

Diagnóstico de mecanismo: sin grilla.
- Reglas congeladas de `tools/carril2.py`: C2_IBS, C2_D7, C2_TT, C2_TOM. Quedan afuera VBB (necesita una volatilidad implícita propia) y ROT
  (razón ES/GC).
- Motor `sqx_catalogo.simular`, sin cambios.
- Se publican todas las series regla × activo y los años.

**Información compartida que se declara.** El catálogo del motor V2 incluía estas reglas en algunos de estos ETF, y su desarrollo
(DESC+REP) se vio en conjunto: TOM en IEI y TIP fue elegida. Por eso esta prueba no es tan limpia como H1. Su peso en el libro lleva h 0,25.

## Universo y datos (congelados antes de mirar)
- **ETF:**
  - tasas: TLT, IEF, IEI;
  - materias primas: SLV, USO, DBC;
  - FX: FXE, FXY, FXA, FXB, UUP.

  GLD queda afuera porque replica GC, que ya está en Carril 2.
- **Datos:** Yahoo chart v8 diario, desde el inicio de cada ETF hasta 2026-09-30. El OHLC se ajusta por dividendos y splits con el factor
  `adjclose/close` para que el ex-dividendo de los bonos no sesgue TOM. Calidad: `confianza_sin_forward._barras` (barras con rango).
- **R neto:** costo de 3 pb (estrés 6) y **exceso de caja**: a cada operación se le resta la tasa a 13 semanas × días × nocional (compra) o se
  le suma (venta), en R.

## Cómo se lee
- **Prueba:** canasta mensual (promedio entre series con datos, como H1).
  - **CONFIRMA:** t ≥ 1,645.
  - **NO_CONCLUYENTE:** 0 < t < 1,645, con IC y efecto mínimo detectable.
  - **EN_CONTRA:** media ≤ 0.
- **Descriptivo:** por clase (tasas, materias primas, FX), por regla, desde 2009 y con costo de estrés.

## Justificación económica
Las reglas de Carril 2 explotan presión de liquidez de corto plazo (reversión tras caídas, IBS, Double 7), flujo de calendario (cambio de mes)
y comportamiento de lunes y martes. La presión de liquidez y el calendario de flujos institucionales existen también en bonos, materias primas
y monedas.

## Cómo podría refutarse
Media ≤ 0 en la canasta, o positiva sólo en tasas (donde se confunde con el fin de mes ya medido): entonces no hay transferencia general, sino
un efecto propio de los bonos.
