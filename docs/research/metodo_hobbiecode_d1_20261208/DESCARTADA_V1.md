# METODO_HOBBIECODE_D1 — corrida v1 descartada (2026-12-08)

Estado: DESCARTADA — error de construcción, no un resultado.

La v1 dio 0 meses fuera de muestra en el proceso real, en todos los placebos y en la referencia. Además mostraba 111 elegibles y el
puntaje 6 en todos los orígenes.
- Causa: el D1 ajustado llega con `datetime64[us]`. `asi8` devolvía microsegundos, y el módulo los comparaba contra cortes en
  nanosegundos.
- Consecuencias: el calendario de días quedó en otra escala y todas las operaciones parecían anteriores a 2010.
- Corrección: `as_unit("ns")` en `operaciones_instrumento_d1`. Regla, pre-registro y conteo sin cambios.
- No hubo retornos que mirar: todo daba 0. Se relanza la misma especificación (GUIA_GRILLA_MASIVA: una corrida con código corregido
  no se mira, se relanza).
