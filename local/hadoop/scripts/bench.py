"""Chạy và kiểm tra lưới E6 trên một máy YARN."""

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

JAR = "/work/jars/instacart-mr-1.0.jar"
MIB = 1024**2
PLATFORMS = {"mr": "local_mapreduce", "spark_df": "local_spark_yarn", "spark_rdd": "local_spark_yarn"}
# Cùng thứ tự với RUN_KEY_FIELDS trong src/ml/plan_grid.py. Container client chỉ mount local/.
KEY_FIELDS = (
    "experiment",
    "platform",
    "algo",
    "grain",
    "scale_pct",
    "top_n",
    "min_support",
    "min_confidence",
    "max_k",
    "cores",
    "rep",
    "data_version",
    "algo_version",
)


def plan() -> dict:
    sweeps = [("sizeup", scale, 8) for scale in (10, 25, 50, 100, 200)]
    sweeps += [("speedup", 100, cores) for cores in (1, 2, 4, 8)]
    runs = {}
    for rep in (1, 2, 3):
        for sweep, scale, cores in sweeps:
            for impl, platform in PLATFORMS.items():
                # Hai phép đo tại 100%/8 core độc lập, cùng thuật toán và khác nhánh.
                row = dict(
                    experiment="E6",
                    platform=platform,
                    algo=f"pair_count_{impl}",
                    grain="product",
                    scale_pct=scale,
                    top_n=None,
                    min_support=0.001,
                    min_confidence=None,
                    max_k=2,
                    cores=cores,
                    rep=rep,
                    data_version="v1",
                    algo_version=f"v1-{sweep}",
                    sweep=sweep,
                )
                payload = "|".join(json.dumps(row[key], sort_keys=True, separators=(",", ":")) for key in KEY_FIELDS)
                key = hashlib.sha1(payload.encode()).hexdigest()
                runs[key] = {**row, "run_key": key}
    return runs


def read_results(path: Path, planned: dict) -> dict:
    rows = {}
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        key = row["run_key"]
        if key in rows or key not in planned or row["status"] != "ok":
            raise ValueError(f"Kết quả trùng hoặc ngoài lưới: {key}")
        if any(row[name] != value for name, value in planned[key].items()):
            raise ValueError(f"Cấu hình khác với lưới: {key}")
        rows[key] = row
    return rows


def verify_comparable(rows) -> None:
    machines = {row["machine"] for row in rows}
    if len(machines) > 1:
        raise ValueError("Lưới E6 phải được đo trên cùng một máy")
    counts = {}
    for row in rows:
        result = (row["n_tx"], row["n_result"], row["pair_count_sum"], row["pair_sha256"])
        if counts.setdefault(row["scale_pct"], result) != result:
            raise ValueError(f"Kết quả đếm cặp khác nhau tại scale {row['scale_pct']}: {row['run_key']}")


def history_json(url: str, is_ready=lambda _: True):
    for _ in range(30):
        try:
            with urlopen(url, timeout=5) as response:
                data = json.load(response)
            if is_ready(data):
                return data
        except HTTPError as error:
            if error.code != 404:
                raise
        except URLError:
            pass
        time.sleep(2)
    raise RuntimeError(f"History chưa có dữ liệu hoàn tất: {url}")


def mr_metrics(job_ids: list[str]) -> tuple:
    elapsed, peak, intermediate = 0.0, 0, 0
    for index, job_id in enumerate(job_ids):
        url = f"http://historyserver:19888/ws/v1/history/mapreduce/jobs/{job_id}"
        job = history_json(url)["job"]
        elapsed += (job["finishTime"] - job["startTime"]) / 1000
        groups = history_json(f"{url}/counters")["jobCounters"]["counterGroup"]
        counters = {counter["name"]: counter["totalCounterValue"] for group in groups for counter in group["counter"]}
        peak = max(
            peak, counters.get("MAP_PHYSICAL_MEMORY_BYTES_MAX", 0), counters.get("REDUCE_PHYSICAL_MEMORY_BYTES_MAX", 0)
        )
        if index == 0:
            intermediate = counters.get("FILE_BYTES_WRITTEN", 0) + counters.get("HDFS_BYTES_WRITTEN", 0)
    return elapsed, peak / MIB if peak else None, intermediate / MIB


def spark_metrics(app_id: str) -> tuple:
    url = f"http://sparkhistory:18080/api/v1/applications/{app_id}"
    result = history_json(url, lambda obj: any(attempt["completed"] for attempt in obj["attempts"]))
    attempt = next(attempt for attempt in result["attempts"] if attempt["completed"])
    if attempt.get("attemptId"):
        url += f"/{attempt['attemptId']}"
    memory = [executor.get("peakMemoryMetrics") or {} for executor in history_json(f"{url}/allexecutors")]
    peak = max(
        (m.get("ProcessTreeJVMRSSMemory", 0) + m.get("ProcessTreePythonRSSMemory", 0) for m in memory), default=0
    )
    stages = history_json(f"{url}/stages")
    shuffle = sum(stage["shuffleWriteBytes"] for stage in stages if stage["status"] == "COMPLETE")
    return attempt["duration"] / 1000, peak / MIB if peak else None, shuffle / MIB


def command(args: list[str], *, logs: bool = False) -> str:
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if result.returncode:
        raise RuntimeError(f"Lệnh {args[:2]} thất bại ({result.returncode})\n{result.stderr[-8000:]}")
    return result.stdout + result.stderr if logs else result.stdout


def read_pairs(lines, is_mr: bool) -> dict:
    pairs = {}
    for line in lines:
        if is_mr:
            packed, count = map(int, line.split("\t"))
            pair = (packed >> 32, packed & 0xFFFFFFFF)
        else:
            left, right, count = map(int, line.split(","))
            pair = (left, right)
        if pair in pairs or not 0 <= pair[0] < pair[1] or count < 1:
            raise ValueError(f"Kết quả cặp không hợp lệ: {line.strip()}")
        pairs[pair] = count
    return pairs


def measure(row: dict, n_tx: int, machine: str) -> dict:
    impl = row["algo"].removeprefix("pair_count_")
    cores = row["cores"]
    out = f"hdfs:///out/e6/{row['run_key']}"
    src = f"hdfs:///ds/v1/product/scale={row['scale_pct']}"
    threshold = str((n_tx + 999) // 1000)
    command(["hdfs", "dfs", "-rm", "-r", "-f", "-skipTrash", out])
    start = time.monotonic()
    if impl == "mr":
        limits = [f"-Dmapreduce.job.running.{task}.limit={cores}" for task in ("map", "reduce")]
        # NodeManager có 12 GiB. Chừa đủ RAM cho ApplicationMaster khi 8 task cùng chạy.
        limits += [
            "-Dmapreduce.map.memory.mb=1280",
            "-Dmapreduce.reduce.memory.mb=1280",
            "-Dmapreduce.map.java.opts=-Xmx1024m",
            "-Dmapreduce.reduce.java.opts=-Xmx1024m",
        ]
        item_log = command(
            [
                "hadoop",
                "jar",
                JAR,
                "instacart.mr.ItemCount",
                *limits,
                "-Dmapreduce.job.reduces=1",
                src,
                f"{out}/items",
                threshold,
            ],
            logs=True,
        )
        pair_log = command(
            [
                "hadoop",
                "jar",
                JAR,
                "instacart.mr.PairCount",
                *limits,
                f"-Dmapreduce.job.reduces={cores}",
                src,
                f"{out}/pairs",
                threshold,
                f"{out}/items/part-r-00000",
            ],
            logs=True,
        )
        wall = time.monotonic() - start
        ids = re.findall(r"Running job: (job_\d+_\d+)", item_log + "\n" + pair_log)
        if len(ids) != 2:
            raise RuntimeError(f"Cần hai job ID MapReduce, nhận được {ids}")
        job_s, peak_mb, spill_mb = mr_metrics(ids)
    else:
        log = command(
            [
                "spark-submit",
                "--master",
                "yarn",
                "--num-executors",
                "1",
                "--executor-cores",
                str(cores),
                "--executor-memory",
                f"{1200 * cores}m",
                "--conf",
                f"spark.default.parallelism={cores}",
                "--conf",
                f"spark.sql.shuffle.partitions={cores}",
                "--conf",
                "spark.eventLog.logStageExecutorMetrics=true",
                f"/work/spark/pair_count_{impl[6:]}.py",
                src,
                f"{out}/pairs",
                threshold,
            ],
            logs=True,
        )
        wall = time.monotonic() - start
        ids = sorted(set(re.findall(r"application_\d+_\d+", log)))
        if len(ids) != 1:
            raise RuntimeError(f"Cần một YARN application ID, nhận được {ids}")
        job_s, peak_mb, spill_mb = spark_metrics(ids[0])
    pairs = read_pairs(command(["hdfs", "dfs", "-cat", f"{out}/pairs/part-*"]).splitlines(), impl == "mr")
    digest = hashlib.sha256()
    for (left, right), count in sorted(pairs.items()):
        digest.update(f"{left},{right},{count}\n".encode())
    return {
        **row,
        "status": "ok",
        "n_tx": n_tx,
        "wall_s": wall,
        "job_s": job_s,
        "peak_mem_mb": peak_mb,
        "spill_mb": spill_mb,
        "n_result": len(pairs),
        "pair_count_sum": sum(pairs.values()),
        "pair_sha256": digest.hexdigest(),
        "job_ids": ids,
        "machine": machine,
        "measured_at": datetime.now(timezone.utc).isoformat(),  # noqa: UP017 - Python 3.10 của Docker image.
    }


def save_results(path: Path, rows) -> None:
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    temp.replace(path)


def run(args, planned: dict) -> None:
    import fcntl  # Chỉ phần chạy benchmark cần Linux. --verify chạy được trên máy host.

    machine = json.dumps(
        {
            field: getattr(args, field)
            for field in ("machine", "cpu", "ram_gib", "disk", "docker_cpus", "docker_ram_gib")
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    volumes = json.loads(args.manifest.read_text(encoding="utf-8"))
    if volumes["data_version"] != "v1":
        raise ValueError("Benchmark yêu cầu export v1")
    expected = {scale: int(volumes["product"][str(scale)]) for scale in (10, 25, 50, 100)}
    expected[200] = 2 * expected[100]
    if min(expected.values()) <= 0:
        raise ValueError("Manifest có scale không chứa giao dịch")

    args.results.parent.mkdir(parents=True, exist_ok=True)
    with args.results.with_suffix(".lock").open("a", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        done = read_results(args.results, planned)
        verify_comparable(done.values())
        if any(row["machine"] != machine or row["n_tx"] != expected[row["scale_pct"]] for row in done.values()):
            raise ValueError("Máy hoặc manifest khác lượt đã ghi")
        for key, row in planned.items():
            if key in done:
                continue
            print(
                f"Bắt đầu {len(done) + 1}/{len(planned)} {key} {row['sweep']} {row['algo']} "
                f"scale={row['scale_pct']} cores={row['cores']} rep={row['rep']}",
                flush=True,
            )
            result = measure(row, expected[row["scale_pct"]], machine)
            verify_comparable([*done.values(), result])
            done[key] = result
            save_results(args.results, done.values())
            print(f"Xong {key} jobs={result['job_ids']} n_result={result['n_result']}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path("/work/results/e6.jsonl"))
    parser.add_argument("--manifest", type=Path, default=Path("/data/ds/v1/_manifest.json"))
    parser.add_argument("--verify", action="store_true", help="Chỉ xác minh một file hoàn tất, không chạy YARN")
    parser.add_argument("--machine")
    parser.add_argument("--cpu")
    parser.add_argument("--ram-gib", type=float)
    parser.add_argument("--disk")
    parser.add_argument("--docker-cpus", type=int)
    parser.add_argument("--docker-ram-gib", type=float)
    args = parser.parse_args()
    planned = plan()
    if args.verify:
        done = read_results(args.results, planned)
        if len(done) != len(planned):
            parser.error(f"Chỉ có {len(done)}/{len(planned)} kết quả")
        verify_comparable(done.values())
        print(f"{len(done)}/{len(planned)} kết quả khớp theo scale")
        return
    if not (args.machine and args.cpu and args.ram_gib and args.disk and args.docker_cpus and args.docker_ram_gib):
        parser.error("Cần đủ --machine, --cpu, --ram-gib, --disk, --docker-cpus, --docker-ram-gib")
    if args.docker_cpus < 8 or not 16 <= args.docker_ram_gib <= args.ram_gib:
        parser.error("Lưới chuẩn cần cấp ít nhất 8 core và 16 GiB RAM cho Docker")
    run(args, planned)


if __name__ == "__main__":
    main()
