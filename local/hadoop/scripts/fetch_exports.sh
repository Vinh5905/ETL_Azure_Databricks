#!/usr/bin/env bash
# Tải export v1 trên máy host, dùng phiên az login của người chạy.
set -euo pipefail

: "${LAKE_ACCOUNT:?Đặt LAKE_ACCOUNT theo 10-core}"
[[ "$LAKE_ACCOUNT" =~ ^[a-z0-9]{3,24}$ ]] || { echo 'Tên storage account không hợp lệ' >&2; exit 1; }
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo_root=$(cd -- "$script_dir/../../.." && pwd)
destination="${DS_LOCAL_ROOT:-$repo_root/data/ds}/v1"
python=${PYTHON:-python3}
if [[ -e "$destination" ]]; then
  "$python" "$script_dir/export_manifest.py" "$destination"
  exit
fi

command -v azcopy >/dev/null
export AZCOPY_AUTO_LOGIN_TYPE=AZCLI
endpoint="https://${LAKE_ACCOUNT}.dfs.core.windows.net/ds-data/exports/v1"
mkdir -p -- "$(dirname -- "$destination")"
stage=$(mktemp -d "${destination}.download.XXXXXX")
trap 'rm -rf -- "$stage"' EXIT

azcopy copy "$endpoint/_manifest.json" "$stage/_manifest.json"
for scale in 10 25 50 100; do
  target="$stage/product/scale=$scale"
  mkdir -p -- "$target"
  azcopy copy "$endpoint/product/scale=$scale" "$target" \
    --as-subdir=false --include-pattern='*.txt' --recursive=false
done
azcopy copy "$endpoint/_manifest.json" "$stage/manifest-after.json"
cmp "$stage/_manifest.json" "$stage/manifest-after.json"
rm -- "$stage/manifest-after.json"
"$python" "$script_dir/export_manifest.py" "$stage"
mv -T -- "$stage" "$destination"
