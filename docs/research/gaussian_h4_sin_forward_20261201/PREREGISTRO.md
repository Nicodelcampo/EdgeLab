# GAUSSIAN-H4 sin forward: batería de confirmación de las 2 nominadas de EXTERNAS-ESCALA (pre-registro, 2026-12-01)

Estado: PRE-REGISTRO. Se commitea antes de correr y antes de mirar cualquier desenlace de RTY o del control.
- **Pedido de Nico (2026-12-01):** maximizar confirmaciones y robustez sin sumar forward.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `EXTERNAS_ESCALA_A5` (misma familia: el presupuesto es el suyo). **Etapa:** EF4 (confirmación sin forward).
- **Origen:** `externas_escala_a5_20261130/RESULTADO.md`.
  - Nominadas en DESC: E240V136 y E240V137 (EXT-GAUSSIAN-TREND-3R, H4, `sampling` 14, `mult_banda` 1,414 y 2,0).
  - REP quedó `SIN_POTENCIA_PREVIA` (0,06 y 0,07).
- **Antecedente:** misma receta que confirmó Carril 2 sin forward (`confianza_sin_forward_20261127/RESULTADO.md`):
  - transferencia a datos que nadie usó;
  - placebo con la misma exposición;
  - corrección por selección.

## 1. Justificación económica
- Seguimiento de tendencia en H4 en futuros: la prima de tendencia está documentada (Moskowitz-Ooi-Pedersen; Hurst-Ooi-Pedersen).
- Si la ventaja es de la regla:
  - se transfiere a un índice que la selección no tocó;
  - le gana a estar comprado en los mismos momentos y con la misma geometría.

## 2. Población y datos (decididos antes de mirar)
- **Reglas congeladas:** `senales()` y parámetros de V136 y V137 sin tocar; mismas velas, entrada, stop, objetivo y fin (`externas_escala_a5.py`).
- **C1, transferencia:** RTY (M1 NT8).
  - Reservado por el pre-registro original para confirmar fuera de muestra; no entró en fase 0, DESC ni selección.
  - Ventana: 2006-01-06 → 2025-07-31, bloques **DESC + REP** de A5.
  - HOLDOUT A5 y EMBARGO quedan sellados; el terminal A4 no se toca.
- **C2, placebo de exposición en RTY (mismos bloques):** control = las mismas entradas (misma M1 `k`), siempre en compra, con la misma
  distancia de stop y de objetivo y el mismo fin.
  - Estadístico: diferencia regla − control por operación.
  - Mide si la DIRECCIÓN de la regla agrega algo sobre estar comprado.
- **Costos:** sólo `edgelab/costos.py` (canónicos de RTY).

## 3. Pruebas y decisión
- **4 pruebas:** C1 V136, C1 V137, C2 V136 y C2 V137.
  - Unilaterales, t sobre sumas por sesión (agrupado por sesión).
  - C1 sobre el R **neto**; C2 sobre la diferencia en R bruto.
  - BH q 0,10 sobre las 4.
- **Descriptivos (no son pruebas):**
  - R bruto, neto y operable;
  - años positivos;
  - costos ×2;
  - mitades 2006–2015 / 2016–2025;
  - C2 también en los 4 instrumentos originales (DESC ya visto: sólo descriptivo);
  - Sharpe deflactado con N = 198.
- **Lectura:**
  - **SUBE** la confianza si al menos una variante pasa C1 y C2;
  - **BAJA** si C1 da R neto ≤ 0 en las dos;
  - **SIN CAMBIO** en otro caso.
  - Ningún resultado promueve a edge: la confirmación final es la apertura única del HOLDOUT A5 por protocol (`holdout_apertura.py`).

## 4. Cómo podría refutarse
- **C1:** R neto en RTY ≤ 0 → la ventaja de DESC no se transfiere: era de esos 4 instrumentos o de la selección.
- **C2:** diferencia ≤ 0 → lo que gana es estar comprado (deriva alcista), no la señal.
- **Riesgo de sesgo:**
  - RTY está muy correlacionado con ES/NQ/YM, así que C1 es una transferencia «cercana», no independiente. Se declara.
  - Una confirmación acá vale menos que una en un índice extranjero.

## 5. Contador
- **4 pruebas** en `TRIAL_REGISTRY_GLOBAL.jsonl`.
- **Linaje:** hija de `EXTERNAS_ESCALA_A5`.
