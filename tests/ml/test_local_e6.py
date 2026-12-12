import importlib.util
from pathlib import Path

import pytest

from ml.plan_grid import make_run_key

SCRIPT = Path(__file__).resolve().parents[2] / "local/hadoop/scripts/bench.py"
BENCH_SPEC = importlib.util.spec_from_file_location("e6_bench", SCRIPT)
assert BENCH_SPEC is not None and BENCH_SPEC.loader is not None
bench = importlib.util.module_from_spec(BENCH_SPEC)
BENCH_SPEC.loader.exec_module(bench)


def test_grid_keeps_both_100_percent_8_core_sweeps():
    planned = bench.plan()
    assert len(planned) == 81
    assert all(key == make_run_key(row) for key, row in planned.items())
    overlap = [row for row in planned.values() if row["scale_pct"] == 100 and row["cores"] == 8]
    assert len(overlap) == 18
    assert {row["sweep"] for row in overlap} == {"sizeup", "speedup"}


def test_resume_and_pair_count_parity(tmp_path):
    mr = bench.read_pairs(["1\t3", "2\t3", "4294967298\t3"], True)
    spark = bench.read_pairs(["0,1,3", "0,2,3", "1,2,3"], False)
    assert mr == spark
    planned = bench.plan()
    rows = [
        {
            **row,
            "status": "ok",
            "machine": "{}",
            "n_tx": 5,
            "n_result": 3,
            "pair_count_sum": 9,
            "pair_sha256": "fixture",
        }
        for row in list(planned.values())[:3]
    ]
    path = tmp_path / "e6.jsonl"
    bench.save_results(path, rows)
    assert list(bench.read_results(path, planned).values()) == rows
    bench.verify_comparable(rows)
    rows[0]["pair_count_sum"] = 8
    with pytest.raises(ValueError, match="Kết quả đếm cặp khác nhau"):
        bench.verify_comparable(rows)
