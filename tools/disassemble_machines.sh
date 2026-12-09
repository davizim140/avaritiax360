#!/usr/bin/env bash
set -euo pipefail
JAR="${1:-Avaritia.jar}"
OUT="output/bytecode-machines"
mkdir -p "$OUT/classes"
classes=(
  remby.avaritia.tile.CollectorTile
  remby.avaritia.tile.CompressorTile
  remby.avaritia.tile.MachineTile
  remby.avaritia.tile.BaseItemStackHandler
  remby.avaritia.recipe.CompressorRecipe
  remby.avaritia.init.Config
  remby.avaritia.block.BaseBlock
  remby.avaritia.init.ModTypes
)
for cls in "${classes[@]}"; do
  path="${cls//.//}.class"
  unzip -p "$JAR" "$path" > "$OUT/classes/${cls##*.}.class"
  if [[ ! -s "$OUT/classes/${cls##*.}.class" ]]; then
    echo "Missing or empty class in source JAR: $path" >&2
    exit 1
  fi
  javap -classpath "$JAR" -p -c -constants -s "$cls" > "$OUT/${cls##*.}.javap.txt"
done
{
  echo "# Machine bytecode extraction"
  echo
  echo "Input SHA-256:"
  sha256sum "$JAR"
  echo
  for file in "$OUT"/*.javap.txt; do
    echo "## $(basename "$file")"
    echo
    echo '~~~text'
    cat "$file"
    echo '~~~'
    echo
  done
} > "$OUT/MACHINE-BYTECODE.md"
