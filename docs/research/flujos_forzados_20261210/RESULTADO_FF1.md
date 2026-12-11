# FF1 — rebalanceo de ETF apalancados al cierre (resultado DESC, 2026-12-11)

Estado: RESULTADO. Pre-registro `PREREGISTRO_FF1.md`, 4 pruebas. **Ninguna nominada** (media neta negativa) → no se corre REP.

| Prueba | n | Bruto (pb) | Neto (pb) | MDE (pb) | vs placebo de signo | Pendiente dosis-respuesta (t) |
|---|---|---|---|---|---|---|
| NQ E1 (todos los días) | 2.892 | +1,1 | −3,1 | 1,9 | p 0,08 | 0,026 (t 3,5) |
| NQ E2 (tercil alto de \|r_dia\|) | 951 | **+3,3** | −0,7 | 4,9 | p 0,046 | — |
| ES E1 | 2.895 | +1,1 | −3,4 | 1,9 | p 0,07 | 0,026 (t 3,0) |
| ES E2 | 943 | **+4,0** | −0,4 | 4,7 | p 0,018 | — |

- **El mecanismo existe:** la última media hora continúa el día y crece con su tamaño (pendiente t 3,0–3,5, el canal no direccional), y en
  días grandes el bruto le gana al placebo. Es lo que predice el rebalanceo forzado.
- **No paga como operación aislada:** el viaje cuesta ≈ 4,2 pb y el bruto de días grandes es 3–4 pb. SIN EDGE NETO en este estimando.
- Uso que queda abierto (no medido): como **regla de salida/timing** de otras posiciones intradía de índices (no agregar costo: sostener una
  posición a favor del día hasta las 16:00 en vez de cerrarla antes), o con costo menor que el canónico.
