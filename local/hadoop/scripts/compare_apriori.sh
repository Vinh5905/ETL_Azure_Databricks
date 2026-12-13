#!/usr/bin/env bash
# Chạy trong client. Dùng thư mục output HDFS mới cho mỗi lượt so sánh.
set -euo pipefail

if [[ $# != 4 ]]; then
  echo 'Dùng: compare_apriori.sh <input HDFS> <output HDFS mới> <min_count> <max_k>' >&2
  exit 2
fi
input=$1 output=${2%/} min_count=$3 max_k=$4
if [[ -z "$output" || ! "$min_count" =~ ^[1-9][0-9]*$ || ! "$max_k" =~ ^[1-3]$ ]]; then
  echo 'Cần output HDFS, min_count >= 1 và 1 <= max_k <= 3' >&2
  exit 2
fi
if hdfs dfs -test -e "$output"; then
  echo "Cần thư mục output HDFS mới: $output" >&2
  exit 2
fi
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
python3 - "$work/ml.zip" <<'PY'
from pathlib import Path
from sys import argv
from zipfile import ZipFile

source = Path('/work/source')
with ZipFile(argv[1], 'w') as package:
    for path in [source / 'ml/__init__.py', *sorted((source / 'ml/fim').glob('*.py'))]:
        package.write(path, arcname=path.relative_to(source))
PY

hadoop jar /work/jars/instacart-mr-1.0.jar instacart.mr.AprioriMR \
  "$input" "$output/mr" "$min_count" "$max_k" | tee "$work/mr.log"
spark-submit --master yarn --py-files "$work/ml.zip" /work/spark/dapriori_yarn.py \
  "$input" "$output/spark" "$min_count" "$max_k" | tee "$work/spark.log"

hdfs dfs -cat "$output/mr/k=*/part-r-*" | LC_ALL=C sort > "$work/mr.tsv"
hdfs dfs -cat "$output/spark/part-*" | LC_ALL=C sort > "$work/spark.tsv"
cmp "$work/mr.tsv" "$work/spark.tsv"
printf 'n_itemsets=%s\n' "$(wc -l < "$work/mr.tsv")"
grep '^intermediate_hdfs_bytes=' "$work/mr.log"
application=$(sed -nE 's/^application_id=(application_[0-9_]+) .*/\1/p' "$work/spark.log")
python3 - "$application" <<'PY'
import json
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

app_id = sys.argv[1]
if not app_id:
    raise SystemExit('Thiếu Spark application ID')
url = f'http://sparkhistory:18080/api/v1/applications/{app_id}'

def get(path):
    with urlopen(path, timeout=5) as response:
        return json.load(response)

for _ in range(30):
    try:
        app = get(url)
        attempt = next((row for row in app['attempts'] if row['completed']), None)
        if attempt is not None:
            stages_url = f"{url}/{attempt['attemptId']}/stages" if attempt.get('attemptId') else f'{url}/stages'
            stages = get(stages_url)
            shuffle = sum(row['shuffleWriteBytes'] for row in stages if row['status'] == 'COMPLETE')
            print(f'application_id={app_id} spark_shuffle_write_bytes={shuffle}')
            break
    except HTTPError as error:
        if error.code != 404:
            raise
    except URLError:
        pass
    time.sleep(2)
else:
    raise SystemExit(f'Spark History chưa có application hoàn tất: {app_id}')
PY
