# REV-EXTREMOS-MC — exploración fuera de la cadena (2026-12-03)

Estado: VIGENTE — clasificación de la campaña `rev-extremos-mc/exploracion_20261202` (45 pruebas, 6 futuros M1NT8).

- Se corrió con un `PREREGISTRO.md` que no cumple `preflight.validar_preregistro` (sin hash del North Star, sin «Antecedentes:» y otras
  líneas obligatorias) y se contó en el registro global con una nota que no era el pre-registro.
- Completar el pre-registro después de correr sería retocarlo a posteriori. Decisión (Nico la delegó en la sesión en la nube): **opción A**.
  Las 45 pruebas siguen contadas; `EXPLORACION.md` es sólo exploración y **no puede promover nada** ni abrir la réplica o el holdout.
- Si alguna pista vale, se relanza como campaña nueva con pre-registro válido, contado antes de correr y sólo sobre datos no mirados
  (meses REP una vez por familia).
- Registro: `config/registro_global_fuera_de_cadena.json` (lista cerrada; la leen las guardas K30/K32).
