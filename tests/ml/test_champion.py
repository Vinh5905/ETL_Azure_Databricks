"""Kiểm quy tắc chọn champion bằng các dòng bảng holdout/rules đồ chơi."""

from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest

from ml import champion as champion_job
from ml.champion import _write_local_parquet, select_champion


def test_write_local_parquet_is_readable_by_pyfunc(tmp_path):
    class SparkFrame:
        def toPandas(self):
            return pd.DataFrame({"antecedent": [[1, 2]], "item": [3], "confidence": [0.8], "lift": [1.5]})

    artifact = tmp_path / "rules.parquet"
    _write_local_parquet(SparkFrame(), str(artifact))

    restored = pd.read_parquet(artifact)

    assert restored.iloc[0]["antecedent"].tolist() == [1, 2]
    assert restored.iloc[0]["item"] == 3
    assert restored.iloc[0]["confidence"] == 0.8
    assert restored.iloc[0]["lift"] == 1.5


def test_select_champion_filters_then_uses_hit_rate_and_rule_count():
    toy_metrics = [
        {
            "experiment": "E7",
            "eval_part": "val",
            "k": 10,
            "run_key": "low-coverage",
            "min_confidence": 0.1,
            "order_coverage": 0.49,
            "hit_rate_at_k": 0.99,
            "rule_count": 1,
        },
        {
            "experiment": "E7",
            "eval_part": "val",
            "k": 10,
            "run_key": "few-rules",
            "min_confidence": 0.3,
            "order_coverage": 0.6,
            "hit_rate_at_k": 0.75,
            "rule_count": 12,
        },
        {
            "experiment": "E7",
            "eval_part": "val",
            "k": 10,
            "run_key": "more-rules",
            "min_confidence": 0.2,
            "order_coverage": 0.8,
            "hit_rate_at_k": 0.75,
            "rule_count": 20,
        },
        {
            "experiment": "E7",
            "eval_part": "test",
            "k": 10,
            "run_key": "test-only",
            "min_confidence": 0.1,
            "order_coverage": 1.0,
            "hit_rate_at_k": 1.0,
            "rule_count": 0,
        },
        {
            "experiment": "E1",
            "eval_part": "val",
            "k": 10,
            "run_key": "not-e7",
            "min_confidence": 0.1,
            "order_coverage": 1.0,
            "hit_rate_at_k": 1.0,
            "rule_count": 0,
        },
    ]

    champion = select_champion(toy_metrics)

    assert champion["run_key"] == "few-rules"


def test_select_champion_rejects_when_no_e7_reaches_coverage():
    with pytest.raises(ValueError, match="order_coverage >= 0.5"):
        select_champion(
            [
                {
                    "experiment": "E7",
                    "eval_part": "val",
                    "k": 10,
                    "run_key": "under-covered",
                    "order_coverage": 0.1,
                    "hit_rate_at_k": 1.0,
                    "rule_count": 1,
                }
            ]
        )


@pytest.mark.parametrize("smoke", ["success", "predict_error", "duplicate_products"])
def test_run_preserves_active_champion_until_new_version_passes_smoke(monkeypatch, smoke):
    selected = {
        "experiment": "E7",
        "eval_part": "val",
        "k": 10,
        "order_coverage": 0.7,
        "rule_count": 20,
        "run_key": "new-run",
        "min_confidence": 0.1,
        "hit_rate_at_k": 0.25,
    }
    spark = object()
    alias = {"champion": "1"}
    merge = Mock()

    def set_alias(name, label, model_version):
        assert name == champion_job.MODEL
        merge.assert_called_once_with(spark, selected, "2", 0.22)
        alias[label] = model_version

    def predict(example, *, params):
        assert example["product_ids"].tolist() == [[24852, 13176]]
        assert params == {"k": 10}
        assert alias["champion"] == "1"
        merge.assert_not_called()
        if smoke == "predict_error":
            raise RuntimeError("predict failed")
        return pd.DataFrame({"product_id": list(range(10)) if smoke == "success" else [1] * 10})

    load = Mock(return_value=SimpleNamespace(predict=predict))
    client = Mock(return_value=SimpleNamespace(set_registered_model_alias=set_alias))
    monkeypatch.setattr(champion_job, "_candidate_rows", Mock(return_value=[selected]))
    monkeypatch.setattr(champion_job, "_baseline_hit_rate", Mock(return_value=0.22))
    monkeypatch.setattr(champion_job, "evaluate_run", Mock(return_value={"hit_rate_at_k": 0.24, "order_coverage": 0.7}))
    monkeypatch.setattr(champion_job, "_export_artifacts", Mock(return_value=("rules", "items")))
    monkeypatch.setattr(champion_job, "_merge_champion", merge)
    monkeypatch.setattr(champion_job, "BasketRules", Mock())
    monkeypatch.setattr(champion_job, "infer_signature", Mock())
    monkeypatch.setattr(champion_job, "MlflowClient", client)
    monkeypatch.setattr(champion_job.mlflow, "set_registry_uri", Mock())
    monkeypatch.setattr(champion_job.mlflow, "set_experiment", Mock())
    monkeypatch.setattr(champion_job.mlflow, "start_run", Mock(return_value=nullcontext()))
    monkeypatch.setattr(champion_job.mlflow, "log_params", Mock())
    monkeypatch.setattr(champion_job.mlflow, "log_metrics", Mock())
    monkeypatch.setattr(champion_job.mlflow, "set_tags", Mock())
    monkeypatch.setattr(
        champion_job.mlflow.pyfunc, "log_model", Mock(return_value=SimpleNamespace(registered_model_version=2))
    )
    monkeypatch.setattr(champion_job.mlflow.pyfunc, "load_model", load)

    if smoke == "success":
        assert champion_job.run(spark)["model_version"] == "2"
        assert alias["champion"] == "2"
    else:
        error = RuntimeError if smoke == "predict_error" else ValueError
        message = "predict failed" if smoke == "predict_error" else "10 sản phẩm khác nhau"
        with pytest.raises(error, match=message):
            champion_job.run(spark)
        assert alias["champion"] == "1"
        client.assert_not_called()
        merge.assert_not_called()

    load.assert_called_once_with(f"models:/{champion_job.MODEL}/2")
