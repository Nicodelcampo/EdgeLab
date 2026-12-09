# Carril 2: sensibilidad al roll de NT8 (K68/K72), DESC+REP

Estado: VERIFICACIÓN (2026-12-09). No abre el holdout ni agrega pruebas al contador: re-mide las mismas 20 reglas pre-registradas
(lotes 1 y 2) con `m1_largo.cargar` ajustado por suma (`edgelab.metasimu.roll_nt8`) contra el continuo sin ajustar.

Por qué: `tools/carril2.py` arma D1 con `m1_largo.cargar` (continuo `MergeNonBackAdjusted`) y sus reglas mantienen la posición varios
días. La guarda vieja no lo veía (lectura indirecta, K72).

| Lote | Bloque | Regla | n sin ajuste → ajustado | R/op sin ajuste → ajustado | p |
|---|---|---|---|---|---|
| 1 | REP | IBS | 153 → 153 | 0,193 → 0,193 | 0,065 → 0,065 |
| 1 | REP | Double Seven | 163 → 166 | 0,171 → 0,195 | 0,043 → 0,025 |
| 1 | REP | Turnaround Tuesday | 170 → 171 | 0,213 → 0,210 | 0,017 → 0,018 |
| 1 | REP | TOM | 101 → 101 | 0,065 → 0,065 | 0,30 → 0,30 |
| 2 | REP | EVRP | 90 → 90 | 0,317 → 0,367 | 0,003 → 0,002 |
| 2 | REP | VZ | 145 → 145 | 0,239 → 0,238 | 0,0008 → 0,0008 |
| 2 | REP | VBB | 83 → 83 | −0,137 → −0,137 | — |
| 2 | REP | ROT (ES/GC mensual) | 17 → 19 | 0,477 → 0,143 | 0,027 → 0,278 |
| 2 | DESC | ROT | 68 → 69 | 0,080 → −0,069 | 0,27 → 0,71 |

Las demás reglas (DESC de ambos lotes, P80, DBO) se mueven menos de 0,05 R; detalle en el log de la corrida.

Lectura: las reglas de la canasta de Carril 2 no dependen del roll (confirma K68: «efecto chico»). **C2_ROT sí**: su ventaja en REP era en
buena parte el salto de GC al cambiar de contrato. ROT no está en la canasta operativa; queda marcada como no citable sin ajuste.

Diagnóstico de grilla: no aplica — misma regla congelada, sólo cambia el lector.
Episodios: no aplica (verificación de integridad, sin selección).
