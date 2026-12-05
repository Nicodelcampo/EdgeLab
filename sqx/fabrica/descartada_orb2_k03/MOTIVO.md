# ORB-V2 K03 — corrida DESCARTADA sin leer (2026-12-01)

Estado: DESCARTADA.
- **Qué se encontró:** la integridad (horas de entrada, sin P&L) mostró que K03 entraba desde la hora de evaluación hasta la de salida, sin
  filtrar minutos. Por ejemplo, en el oro de 08:21 a 15:59.
- **Lo que se había declarado:** «apertura + 1 h → cierre − 2 h» (PROPUESTA_SQX_ORB_V2 §2, ADENDA_ORB_V2).
- **Corrección:** `tools/sqx_plantillas_orb_v2.py::k03`. Re-corrida en `sqx/fabrica/ORB2K03_<INST>`.
