#!/usr/bin/env bash
# Borra del remoto las ramas listadas en el archivo que se pasa como argumento,
# solo si la etiqueta archivo/20261125/<rama> existe y apunta a la punta actual.
# Uso: bash borrar.sh borrar_sin_pr.txt
set -euo pipefail
lista="$1"
git fetch --quiet origin
while read -r b; do
  [ -z "$b" ] && continue
  punta=$(git ls-remote origin "refs/heads/$b" | cut -f1)
  [ -z "$punta" ] && { echo "ya no existe: $b"; continue; }
  tag=$(git ls-remote origin "refs/tags/archivo/20261125/$b^{}" "refs/tags/archivo/20261125/$b" | head -1 | cut -f1)
  tag_peel=$(git ls-remote origin "refs/tags/archivo/20261125/$b^{}" | cut -f1)
  [ -n "$tag_peel" ] && tag="$tag_peel"
  if [ "$punta" != "$tag" ]; then echo "SALTEADA (etiqueta no coincide): $b"; continue; fi
  git push origin --delete "$b"
done < "$lista"
