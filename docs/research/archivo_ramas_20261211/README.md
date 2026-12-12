# Archivo de ramas del 2026-12-11

Punto 10 del plan de Nico (`docs/research/HANDOFF_PLAN_NICO_20261211.md`): archivar las 107 ramas marcadas ARCHIVAR en la
auditoría de ramas del 2026-12-11 y el par `fix/g2-a1-statistical-semantics` / `fix/g2-a1-calibration-hardening`.

Estado: VERIFICADO, BORRADO PENDIENTE. El borrado desde la sesión de Claude Duet fue rechazado por el remoto (HTTP 403 en
`git push --delete`), así que ninguna rama se borró todavía.

## Qué se verificó (2026-12-11, 21:30 UTC)

- Las 109 ramas existen en el remoto y cada una tiene la etiqueta `archivo/20261125/<rama>` apuntando exactamente a su punta
  actual (comparado con `git ls-remote`, dos veces). No hizo falta crear etiquetas nuevas.
- Ninguna punta es posterior al 2026-11-08; ninguna es `main`, `foundation/f0b-compatibility-probe`,
  `claude/revision-20261206` ni una rama de hoy.
- Se conservan: la etiqueta `archive/research/k37-prereg-corredor-hft-20261017` (K36/K37 y todo lo de ORB futuros/CFD),
  la rama `docs/agente-espiral-plan-20261014` (paper y dossiers del agente espiral, no está en la lista) y su etiqueta
  `archivo/20261125/docs/agente-espiral-plan-20261014`. `notion/orb-nq-filtros-20261108` se archiva y queda en su etiqueta.

## Archivos

- `RAMAS_ARCHIVADAS.csv`: rama, punta, etiqueta, fecha de la punta, PR abiertos que la usan y grupo.
- `borrar_sin_pr.txt` (71): ramas que no son cabeza ni base de ningún PR abierto.
- `borrar_con_pr_abierto.txt` (38): borrarlas cierra PR abiertos (36 como cabeza; además #43 y #56 tienen como base una
  de estas ramas). Esperan la decisión de Nico.
- `borrar.sh`: borra las ramas de una lista solo si la etiqueta sigue coincidiendo con la punta.

## Cómo recuperar una rama

```bash
git push origin refs/tags/archivo/20261125/<rama>^{commit}:refs/heads/<rama>
```
