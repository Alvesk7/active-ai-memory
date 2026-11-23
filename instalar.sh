#!/usr/bin/env bash
# Instalador genérico do Active AI Memory (Linux / macOS / Git Bash).
# Uso: bash ./instalar.sh /caminho/do/projeto
set -euo pipefail
DEST="${1:?Informe o caminho do projeto}"
DEST_ABS="$(cd "$DEST" && pwd)"
ORIG="$(cd "$(dirname "$0")" && pwd)"

mkdir -p "$DEST_ABS/.fenix/memoria" "$DEST_ABS/ferramentas/memoria-ativa"
if [ ! -f "$DEST_ABS/.fenix/ESTADO.md" ]; then
  printf "# Onde paramos\n\n## NÃO FAZER\n- (registre aqui regras críticas do projeto)\n" > "$DEST_ABS/.fenix/ESTADO.md"
fi

for f in memoria_ativa.py autoaprendizado.py mcp_memoria.py benchmark.py; do
  if [ -f "$ORIG/$f" ]; then
    cp -f "$ORIG/$f" "$DEST_ABS/ferramentas/memoria-ativa/$f"
  fi
done

python3 "$DEST_ABS/ferramentas/memoria-ativa/memoria_ativa.py" --raiz "$DEST_ABS" instalar-hooks
python3 "$DEST_ABS/ferramentas/memoria-ativa/memoria_ativa.py" --raiz "$DEST_ABS" gerar-arvore
python3 "$DEST_ABS/ferramentas/memoria-ativa/memoria_ativa.py" --raiz "$DEST_ABS" indexar --forcar
echo "Active AI Memory v3.0 instalado em: $DEST_ABS"
