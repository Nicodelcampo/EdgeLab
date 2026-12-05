# EXTERNAS-ESCALA — fase 0 v1 DESCARTADA (2026-11-30)

Estado: DESCARTADA — corrida con código que después se corrigió; no se usa (regla de GUIA_GRILLA_MASIVA: se documenta y se relanza).

- **Qué falló:** el preflight de causalidad de `tablas.preflight` (antes de lanzar ticks a Kaggle) encontró dos cosas en
  `externas_escala_a5.velas/eventos`:
  1. una vela del marco INCOMPLETA (minutos faltantes al final o corte de sesión) se daba por cerrada en su última M1 existente; saber
     que era la última exige ver la M1 siguiente (información futura). Corrección: se decide en esa M1 siguiente si es del mismo tramo,
     si no la señal se descarta; la última vela incompleta de los datos no se usa;
  2. las `senales()` devuelven vacío con menos de N velas (hasta 110): con prefijos cortos la señal de la vela j dependía de cuántas velas
     había. Corrección: calentamiento común de 200 velas del marco.
- **Qué se había mirado:** sólo fricción (riesgo inicial) y conteos, sin desenlaces: 67/198 pasaban. Ningún retorno.
- **Qué se hace:** fase 0 y calibración M1 se rehacen con el código corregido; las definiciones de la campaña salen de la fase 0 nueva.
