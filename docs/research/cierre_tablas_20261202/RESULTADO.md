# Cierre de las cinco tablas del 2026-12-02 (2026-12-16)

Estado: RESULTADO. Lectura de tablas que ya habían corrido y nadie había cerrado. No hubo corrida ni pruebas nuevas: las 371 se contaron en su momento.

**Veredicto: ninguna se vuelve a correr. Dos quedan refutadas (ORB 30 min a 1:1 y ruptura de la sesión europea) y tres quedan sin nada aprovechable.**

Lectura en dos preguntas: ¿gana? No: ninguna celda supera el máximo que da el azar de su propia búsqueda, ni en el total ni por mercado. ¿De dónde? No hay ventaja que explicar; en las dos refutadas el resultado bruto es casi cero y la pérdida es el costo.

Frecuencia: las dos refutadas operan unas 20 veces por mes y mercado. Las celdas que parecen mejores en las otras tienen entre 31 y 119 operaciones en todo el período.

Datos: DESC de 6E, CL, ES, GC y NQ. REP y HOLDOUT sin usar por este cierre. R neto por operación, con los costos de cada tabla.

| Campaña | Pruebas | Regla amplia | Mejor celda | Lectura |
|---|---|---|---|---|
| [ORB 30 min 1:1](../orb_30m_rr1_20261202/PREREGISTRO.md) | 30 | 16.474 operaciones: −0,072 (t −8,2) y −0,065 (t −8,0) según el stop | CL +0,007, t 0,41 | Refutada |
| [Ruptura de la sesión europea](../europe_session_break_20261202/PREREGISTRO.md) | 45 | 16.842 operaciones: −0,034 (t −6,0) | 6E +0,004, t 0,22 | Refutada |
| [Campaña EMA/POC](../campana_ema_poc_20261202/PREREGISTRO.md) | 51 | EMA20/50: 794 operaciones, −0,018 (t −0,8) | NQ cruce lejos del VWAP: 92 operaciones, +0,153, t 2,31; azar p95 2,77 | Sin potencia para ventajas menores a 0,055 R |
| [Impulso, esfuerzo y picos](../impulso_esfuerzo_picos_20261202/PREREGISTRO.md) | 85 | Continuación con distancia media: 5.102 operaciones, +0,002 (t 0,2) | 32 operaciones, +0,185, t 1,09 | Nada |
| [ORB v3 mecánica](../orb_v3_mecanica_20261202/PREREGISTRO.md) | 160 | Consolidación tras día en rango: 2.250 operaciones, +0,013 (t 0,84) | CL consolidación con VWAP: 76 operaciones, +0,178, t 2,36; azar p95 3,15 | Nada; su lección de diseño ya estaba en `F-ORB-CONSOL-VWAP-PREV-RANGE` |

Tablas completas: [ORB-30M-RR1](../tablas/ORB-30M-RR1/EXPLORACION.md), [EUROPE-BREAK](../tablas/EUROPE-BREAK/EXPLORACION.md), [CAMPANA-EMA-POC](../tablas/CAMPANA-EMA-POC/EXPLORACION.md), [IMP-ESF-PICOS](../tablas/IMP-ESF-PICOS/EXPLORACION.md), [ORB-V3-MEC](../tablas/ORB-V3-MEC/EXPLORACION.md).

## Por qué no repetirlas
- Las celdas amplias tienen muestra de sobra y dan cero o menos. Correr más no cambia eso.
- Las celdas chicas se eligieron mirando entre decenas y no pasan el azar de esa búsqueda. Confirmarlas pediría años de datos nuevos.

## Límites
- El código de la cadena cambió después de estas corridas, así que las tablas no son citables como medición vigente (K41). Alcanzan para decidir no seguir, no para afirmar un tamaño de efecto.
- Dice algo de estas reglas, no de todo ORB ni de toda media móvil.

## Aporte al referente
Cierra cinco frentes intradía que figuraban como pendientes y evita volver a gastar corridas en ellos. `python -m edgelab inicio` ahora reconoce las tablas corridas fuera de la carpeta de la campaña.
