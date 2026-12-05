# MOTOR_MINI_BUILDER_INTRADIA: resultado (2026-12-05)

Estado: RESULTADO — EF4, lectura única de los meses REP de A5 (NQ, ES, YM 2008-01 → 2025-07; RTY desde 2017), 1 prueba (Fisher).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `PREREGISTRO.md`. Datos: `RESULTADO.json` y `RESULTADO_<INST>.json`. Herramienta: `tools/kaggle_mini_builder/motor_intradia.py`.

## Veredicto: REFUTA
| Índice | R/op real (mediana de 6 reglas) | Mediana de 99 nulas | p del motor | Exceso sobre la exposición (mediana) |
|---|---:|---:|---:|---:|
| NQ | −0,019 | −0,038 | 0,25 | +0,003 |
| ES | −0,112 | −0,034 | 0,99 | −0,013 |
| YM | −0,037 | +0,027 | 0,90 | +0,043 |
| RTY | −0,038 | −0,011 | 0,71 | +0,009 |

- **Fisher:** χ² 3,69 con 8 gl, **p 0,88**.
- La real queda por debajo de la mediana de sus nulas en 3 de 4 índices (ES, YM, RTY). Es la regla REFUTA pre-registrada.
- El R neto real es negativo en los 4 índices, así que también falla la condición económica.
- El exceso sobre la exposición es positivo en 3 de 4, pero es chico y no cambia el veredicto.

**Qué significa:**
- Con los mecanismos con señal como bloques, salidas de sesión y selección por t en DESC, el builder **no elige mejor que el mismo builder
  corriendo sobre series sin dependencias**.
- Con esta potencia (≈ 0,45 para +0,04 R/op), lo que queda refutado es un builder que aporte más de ≈ +0,05 R/op.

Diagnóstico de grilla:
- **350 reglas:** 5 contextos × 10 gatillos × 7 salidas. El motor elige 6, con como mucho 2 por mecanismo.
- **Lo que eligió la real:**
  - NQ: Franklin compra, SOM compra y NYO compra, sin filtro.
  - ES: Franklin venta y RQ5 venta en tendencia alcista (SMA 50/200), más NYO compra.
  - YM: NYO compra, IBS venta y SOM venta.
  - RTY: Franklin venta, SOM venta y RQ5 venta.
- **Lo que eligieron las nulas:** las mismas familias con frecuencias parecidas (por ejemplo, NQ: IBS 135, RQ5 127, Franklin 126, NYO 123,
  SOM 83 sobre 594 elecciones). Es decir, el orden por t en DESC elige casi lo mismo sobre ruido que sobre datos reales: el t de DESC de
  estas reglas está dominado por el azar.
- **Combinaciones absurdas:** el motor elige ventas en tendencia alcista en ES, y ventas en RTY, cuya prima es compradora. Es la firma de
  elegir ruido, no un mecanismo.
- **Operaciones en REP:** 43–357 por regla. RTY queda con 43–184, porque sólo tiene datos desde 2017.

Episodios: R neto medio por año de REP de la canasta real (operaciones entre paréntesis).
- NQ:
  - positivo en 2008–2009 y 2020–2023 (+0,11 a +0,24);
  - negativo en 2010, 2012–2013, 2018 y 2024–2025.
- ES: negativo en 12 de 18 años.
- YM: oscila entre −0,25 (2022) y +0,12 (2023).
- RTY: 2 de 9 años positivos.
- No hay un régimen reciente favorable: 2024–2025 da negativo en los 4 índices.

## Lo que sí queda en pie (descriptivo; NO es la prueba ni elige nada)
- **SOM compra en NQ:** +0,07 R/op (357 operaciones, t 1,55) y exceso sobre comprar a las 09:35 de +0,059 (t 1,25). Es coherente con
  F-SOM-QUANTLAB-NQ, pero no significativo.
- **NYO compra en YM:** +0,07 R/op con objetivo 1x y exceso de +0,078 (t 1,79). Es coherente con NYO_RUPTURA («informa en ES y YM»).
- Son las dos reglas que replican lo que ya se sabía de cada mecanismo. El builder no aporta por encima de esa evidencia suelta.

## Lectura para el motor
1. **Ni con buenos bloques un builder rescata mecanismos débiles.** El problema no era la calidad de los bloques: con efectos de
   ≈ 0,04 R/op y un desvío de ≈ 0,9 R por operación, elegir 6 entre 350 por t en DESC es elegir ruido. Lo mismo mostró
   F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO a escala mayor.
2. **El p 0,029 del Mini-Builder H1 venía de la exposición comprada de varios días** (revisión de salidas), no de una capacidad de
   combinar.
3. **Lo que funcionaría en una prop no sale de un builder sino de pocas reglas pre-especificadas**, confirmadas una por una con potencia
   (SOM NQ, NYO YM/ES, RQ5 en régimen, Franklin), y combinadas en canasta por diversificación, no por selección.

## NO MEDIDO
- El builder con selección por un criterio que no sea el t (por ejemplo, estabilidad por años en DESC) o con nulos internos como el
  Mini-Builder H1.
- El HOLDOUT A5 de la familia: no se abre, porque el resultado refuta.
- Las reglas sueltas de arriba como candidatas propias. Necesitan su propio pre-registro; no se eligen de esta tabla.
