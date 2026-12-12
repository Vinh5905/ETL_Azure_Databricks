#!/usr/bin/env bash
# Chạy trong container client. Scale 200 gồm hai bản vật lý của shard scale 100.
set -euo pipefail
shopt -s nullglob

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source_root="${1:-/data/ds/v1}"
target_root=/ds/v1/product
block_size=8388608
manifest=$(python3 "$script_dir/export_manifest.py" "$source_root")
manifest=${manifest//$'\r'/}

put_shard() {
  local source=$1 target=$2
  hdfs dfs -D "dfs.blocksize=$block_size" -put -f "$source" "$target"
}

check_scale() {
  local scale=$1 expected=$2 files=$3 directory="$target_root/scale=$1"
  local listing actual
  listing=$(hdfs dfs -ls -C "$directory")
  if [[ "$(printf '%s\n' "$listing" | wc -l)" -ne "$files" ]]; then
    echo "Scale $scale có shard ngoài bộ export" >&2
    exit 1
  fi
  actual=$(hdfs dfs -cat "$directory/*.txt" | awk 'END {print NR}')
  if [[ "$actual" -ne "$expected" ]]; then
    echo "Scale $scale: HDFS có $actual dòng, kỳ vọng $expected" >&2
    exit 1
  fi
  printf 'scale=%s transactions=%s files=%s\n' "$scale" "$actual" "$files"
}

while read -r scale expected; do
  directory="$target_root/scale=$scale"
  shards=("$source_root/product/scale=$scale/"*.txt)
  hdfs dfs -mkdir -p "$directory"
  for shard in "${shards[@]}"; do
    put_shard "$shard" "$directory/${shard##*/}"
  done
  check_scale "$scale" "$expected" "${#shards[@]}"
done <<< "$manifest"

shards=("$source_root/product/scale=100/"*.txt)
hdfs dfs -mkdir -p "$target_root/scale=200"
for shard in "${shards[@]}"; do
  put_shard "$shard" "$target_root/scale=200/a_${shard##*/}"
  put_shard "$shard" "$target_root/scale=200/b_${shard##*/}"
done
n100=$(awk '$1 == 100 {print $2}' <<< "$manifest")
check_scale 200 "$((2 * n100))" "$((2 * ${#shards[@]}))"
