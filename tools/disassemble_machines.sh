#!/usr/bin/env bash
set -euo pipefail
JAR="${1:-Avaritia.jar}"
OUT="output/bytecode-machines"
mkdir -p "$OUT/classes"

# Resolve each class from the actual archive path. This avoids assuming that
# every class lives under the same Java package as the tile classes.
class_names=(
  CollectorTile
  CompressorTile
  MachineTile
  BaseItemStackHandler
  CompressorRecipe
  Config
  BaseBlock
  ModTypes
  Compat
  BaseContainer
  CompressorContainer
  CollectorContainer
  ExtremeTableContainer
  ExtremeTableTile
)

mapfile -t jar_entries < <(zipinfo -1 "$JAR")
for simple in "${class_names[@]}"; do
  matches=()
  for entry in "${jar_entries[@]}"; do
    if [[ "$entry" == "$simple.class" || "$entry" == */"$simple.class" ]]; then
      matches+=("$entry")
    fi
  done
  if [[ "${#matches[@]}" -ne 1 ]]; then
    printf 'Expected exactly one %s.class in %s, found %s\n' "$simple" "$JAR" "${#matches[@]}" >&2
    printf 'Matches: %s\n' "${matches[*]:-<none>}" >&2
    exit 1
  fi

  entry="${matches[0]}"
  class_name="${entry%.class}"
  class_name="${class_name//\//.}"
  unzip -p "$JAR" "$entry" > "$OUT/classes/$simple.class"
  test -s "$OUT/classes/$simple.class"
  javap -classpath "$JAR" -p -c -constants -s "$class_name" > "$OUT/$simple.javap.txt"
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
