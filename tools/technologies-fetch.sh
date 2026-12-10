#!/bin/sh
# Download the inputs of tools/technologies.py into $1 (not committed).
set -eu
d=${1:?usage: technologies-fetch.sh <dir>}
mkdir -p "$d"
for i in rust go py ts js dart kotlin swift kubernetes grafana prometheus postgres nix tauri react flutter; do
  for t in light dark; do curl -sSf -o "$d/sk-$i-$t.svg" "https://skillicons.dev/icons?i=$i&theme=$t"; done
done
for i in argo clickhouse duckdb; do
  curl -sSf -o "$d/si-$i.svg" "https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/$i.svg"
done
for i in claude codex gemini; do
  curl -sSf -o "$d/$i-color.svg" "https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@latest/icons/$i-color.svg"
done
curl -sSfL -o "$d/gochi.ttf" "https://github.com/google/fonts/raw/main/ofl/gochihand/GochiHand-Regular.ttf"
