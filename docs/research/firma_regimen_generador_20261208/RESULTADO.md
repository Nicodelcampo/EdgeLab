# Resultado — Firma de régimen del generador sobre un pool as-of (Pool B)

Estado: VIGENTE — corrida pre-registrada (`PREREGISTRO.md`, commit 44b292f3e; registro global
FIRMA-REGIMEN-GENERADOR-20261208, 3 pruebas). Sólo DESC+REP de A5; ningún holdout leído.

Fecha: 2026-12-08 · Herramienta: `tools/firma_regimen_generador.py` · Datos: `RESULTADOS.json`

## Veredicto

**El generador tiene habilidad de selección, pero es estructural, no de régimen, y no produce estrategias rentables sobre
una grilla genérica.**

- **Habilidad:** S2 (la arquitectura G3) y S3 (las 10 mejores, sin filtros) eligen mejor que el azar del mismo pool:
  +0,023 y +0,032 R por celda-día en los meses 1–3, p < 0,002, BH q < 0,01. S1 (2 etapas) no llega: p 0,08, sólo 12
  folds activos de 89.
- **Forma:** la ventaja es **plana durante 12 meses** (S3: +0,032 en los meses 1–3 y +0,022 en los 10–12; S2: +0,023 y
  +0,020). No hay decaimiento ni vida media. Lo que el selector detecta es que algunas celdas pierden menos que otras de
  forma persistente. Esa es la firma de una diferencia estructural, no la de un régimen de meses.
- **Rentabilidad:** lo elegido queda en ≈ 0 neto. S3 da +0,005 R por celda-día (t 1,58) y S2 −0,005 (t −0,98); el azar,
  −0,027. Los selectores eligen «lo menos malo» de un pool que pierde en promedio, no «lo bueno».

Esto replica `F-REGIMEN-OFFLINE` (le gana al azar y el R neto elegido no es positivo) con un pool distinto y no curado, y
es coherente con `F-VIDA-VENTAJA-DERIVA-LENTA` (las medias derivan lento: lo que persiste es lo estructural).

La refutación pre-registrada se cumple en su segunda rama: hay habilidad relativa, pero el R neto absoluto de lo elegido
no es > 0. La rama de «régimen» (ventaja que decae) no se observa en ningún selector.

## Detalle

| Selector | Folds activos | Elegidas por fold | Celdas distintas (n efectivo) | Ventaja meses 1–3 (p, MDE pot. 0,8) | Ventaja meses 10–12 | Folds con ventaja > 0 | R neto elegido meses 1–3 (t) |
|---|---:|---:|---:|---|---:|---:|---|
| S1 2 etapas | 12/89 | 1,4 | 9 (4,6) | +0,028 (0,082; 0,058) | +0,068 | 75 % | +0,011 (0,55) |
| S2 1 etapa, meseta y decorr. | 87/89 | 3,3 | 116 (75) | +0,023 (< 0,002; 0,017) | +0,020 | 67 % | −0,005 (−0,98) |
| S3 top-10 ingenuo | 89/89 | 10 | 157 (76) | +0,032 (< 0,002; 0,008) | +0,022 | 84 % | +0,005 (1,58) |

Ventaja sobre el azar por horizonte (bloques de 21 sesiones desde la elección):
- S3: +0,032 +0,033 +0,031 +0,026 +0,028 +0,026 +0,027 +0,027 +0,029 +0,024 +0,021 +0,020 (los 12 con p < 0,002)
- S2: +0,025 +0,019 +0,024 +0,018 +0,018 +0,019 +0,028 +0,030 +0,038 +0,016 +0,015 +0,028

Los filtros de meseta y decorrelación (S2) no le agregan nada al top-k ingenuo (S3): tienen menos ventaja, menos
consistencia y R neto peor. La segunda etapa (S1) deja el generador casi siempre en caja y sin potencia (MDE 0,058).

Diagnóstico de grilla: 540 celdas del Pool B (GAP_ATR, ORB, NR_BO y MOM_3D sobre NQ, ES, YM, GC y 6E, con cruces sensor ≠
ejecución). Las elecciones de S2 y S3 se reparten en 116 y 157 celdas distintas (n efectivo ≈ 75), concentradas en NR_BO,
MOM_3D, ORB y GAP_ATR. S1 elige 9 celdas, casi todas GAP_ATR (n efectivo 4,6).

Episodios: 89 folds de 21 sesiones entre 2016 y 2026. La ventaja de S3 es positiva en el 84 % de los folds y la de S2 en
el 67 %: no la sostiene un solo período.

## Qué cambia para el proyecto

1. **Un «generador de estrategias de régimen» sobre grillas genéricas no es una fuente de edges.** La persistencia que
   existe es estructural y se mide mejor con muestras largas (como hace A5 con 18 años) que con ventanas recientes de
   6–9 meses.
2. **La rentabilidad la decide la materia prima, no el selector.** Sobre un pool que pierde en promedio, el mejor selector
   llega a ≈ 0. Los edges confirmados del proyecto vienen de un mecanismo con dirección propia, no de elegir bien dentro de
   una grilla: U1-CRUZADO (zonas de desequilibrio del CFD ejecutadas en NQ), Carril 2 y el combo cripto 4h.
3. **G3 y el motor de 2 etapas** quedan como herramientas de ranking dentro de un pool que ya tiene materia prima con
   dirección, no como fábrica.
4. Para la pregunta de Nico («¿las estrategias de régimen rinden más?»): en este pool, lo elegido por rendimiento reciente
   rinde lo mismo en el mes 1 que en el mes 12. No hay un premio de «régimen reciente» que capturar; si lo hay, está en
   mecanismos específicos, no en la rotación.
