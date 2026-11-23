#!/usr/bin/env bash
# Generic installer for Active AI Memory (Linux / macOS / Git Bash).
# Usage: bash ./instalar.sh /path/to/project
set -euo pipefail
DEST="${1:?Provide the target project path}"
DEST_ABS="$(cd "$DEST" && pwd)"
ORIG="$(cd "$(dirname "$0")" && pwd)"

mkdir -p "$DEST_ABS/.fenix/memoria" "$DEST_ABS/ferramentas/memoria-ativa"
if [ ! -f "$DEST_ABS/.fenix/ESTADO.md" ]; then
  printf "# Project State\n\n## DO NOT\n- (add critical project constraints here)\n" > "$DEST_ABS/.fenix/ESTADO.md"
fi

for f in memoria_ativa.py autoaprendizado.py mcp_memoria.py benchmark.py; do
  if [ -f "$ORIG/$f" ]; then
    cp -f "$ORIG/$f" "$DEST_ABS/ferramentas/memoria-ativa/$f"
  fi
done

python3 "$DEST_ABS/ferramentas/memoria-ativa/memoria_ativa.py" --raiz "$DEST_ABS" instalar-hooks
python3 "$DEST_ABS/ferramentas/memoria-ativa/memoria_ativa.py" --raiz "$DEST_ABS" gerar-arvore
python3 "$DEST_ABS/ferramentas/memoria-ativa/memoria_ativa.py" --raiz "$DEST_ABS" indexar --forcar
echo "Active AI Memory v3.0 installed in: $DEST_ABS"
