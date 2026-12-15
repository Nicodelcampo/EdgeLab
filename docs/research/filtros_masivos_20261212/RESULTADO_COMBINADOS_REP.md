# Réplica REP de la combinación de filtros: RQ5 confirma (con matices), ZB-NQ sin peso, TT-NQ refutada (resultado, 2026-12-12)

Estado: RESULTADO de `PREREGISTRO_COMBINADOS_REP.md` (una lectura, pesos congelados de DESC). Tabla: `RESULTADO_COMBINADOS_REP.csv`.

| Serie | ops REP | tomadas | R/op madre → filtrada | Sharpe madre → filtrado | p | Veredicto (regla) |
|---|---|---|---|---|---|---|
| RQ5 | 1.892 | 52 % | +0,005 → +0,053 | 0,09 → 0,59 | 0,063 | CONFIRMA |
| ZB-NQ | 82 | 23 % | +0,34 → +1,43 | 1,03 → 1,10 | 0,051 | CONFIRMA |
| TT-NQ | 94 | 24 % | +0,12 → +0,03 | 0,70 → 0,07 | 0,63 | REFUTA |

- Por la regla pre-registrada (BH q 0,10 sobre 3), RQ5 y ZB-NQ quedan CONFIRMA. Matices que no cambian el veredicto pero sí la lectura:
  - Los p individuales son 0,05–0,06: la confirmación es débil; con un umbral de 0,05 por serie ninguna pasaba.
  - **ZB-NQ no es informativa**: 19 operaciones tomadas en REP; la mejora de Sharpe es 0,07. No se lleva a ningún lado sin más datos.
  - **RQ5 es la lectura real**: en DESC fuera de muestra −0,06 → 0,28; en REP 0,09 → 0,59, con la mitad de las operaciones y los
    pesos congelados. Mismo sentido en las dos muestras.
- TT-NQ: la combinación le saca casi todo el Sharpe en REP: refutada.
- Siguiente paso para RQ5 filtrada: es una regla congelada (26 filtros con voto, lista en el código con semilla y lote). Antes de
  cualquier dinero: forward en papel, y decidir si se gasta el HOLDOUT A5 de RQ5 (decisión pendiente de Nico desde F-RQ5-REGIMEN-ROBUSTO).

Frecuencia: RQ5 1.892 ops en REP (52% tomadas), ZB-NQ 82 ops (19 tomadas), TT-NQ 94 ops (~1–4 ops/mes filtradas).

Lectura en dos preguntas: ¿gana? RQ5 filtrada es positiva en REP (Sharpe 0,59) sin prueba propia contra cero; ¿de dónde? del filtro, contra placebo de igual cobertura (p 0,063, BH q 0,10 de 3); ZB-NQ sin peso y TT-NQ refutada.
