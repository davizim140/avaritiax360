#!/usr/bin/env bash
set -euo pipefail
JAR="${1:-Avaritia.jar}"
OUT="output/bytecode-machines"
GUI_OUT="output/gui-assets"
mkdir -p "$OUT/classes" "$GUI_OUT"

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
  BaseContainerScreen
  CompressorScreen
  CollectorScreen
  ExtremeTableScreen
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

# Preserve the original GUI textures instead of recreating them from guesses.
gui_entries=()
for entry in "${jar_entries[@]}"; do
  if [[ "$entry" == assets/avaritia/textures/gui/*.png ]]; then
    gui_entries+=("$entry")
  fi
done
for entry in "${gui_entries[@]}"; do
  mkdir -p "$GUI_OUT/$(dirname "$entry")"
  unzip -p "$JAR" "$entry" > "$GUI_OUT/$entry"
done
printf '%s\n' "${gui_entries[@]}" > "$GUI_OUT/GUI-ASSET-LIST.txt"

{
  echo "# Machine and GUI bytecode extraction"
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
