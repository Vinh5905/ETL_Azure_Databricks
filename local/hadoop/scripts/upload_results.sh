#!/usr/bin/env bash
# Chạy trên máy host bằng phiên Azure CLI có quyền ghi ds-data/inbox/local.
set -euo pipefail

: "${LAKE_ACCOUNT:?Đặt LAKE_ACCOUNT theo 10-core}"
[[ "$LAKE_ACCOUNT" =~ ^[a-z0-9]{3,24}$ ]] || { echo 'Tên storage account không hợp lệ' >&2; exit 1; }
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
result="${1:-$script_dir/../results/e6.jsonl}"
python=${PYTHON:-python3}
"$python" "$script_dir/bench.py" --verify --results "$result"
digest=$("$python" -c 'import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' "$result")

export AZCOPY_AUTO_LOGIN_TYPE=AZCLI
azcopy copy "$result" "https://${LAKE_ACCOUNT}.blob.core.windows.net/ds-data/inbox/local/e6_${digest}.jsonl" --overwrite=false
