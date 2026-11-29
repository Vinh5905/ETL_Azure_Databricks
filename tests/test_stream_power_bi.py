"""Kiểm đăng ký sink tùy chọn của pipeline Gold."""

import runpy
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pyspark.sql import SparkSession

from common import power_bi_push

PIPELINE = Path(__file__).resolve().parents[1] / "src/pipelines/stream/gold_stream.py"


@pytest.fixture
def load_pipeline(monkeypatch):
    def load(**overrides):
        spark = Mock()
        spark.conf.get.side_effect = (
            {"catalog": "instacart", "gold": "p3-dev_gold", "ops": "p3-dev_ops"} | overrides
        ).get
        dp = Mock()
        for decorator in (dp.table, dp.foreach_batch_sink, dp.append_flow):
            decorator.return_value = lambda definition: definition
        monkeypatch.setattr(SparkSession, "active", lambda: spark)
        monkeypatch.setitem(sys.modules, "pyspark.pipelines", dp)
        return runpy.run_path(str(PIPELINE)), spark, dp

    return load


@pytest.mark.parametrize("options", [{}, {"enable_power_bi_push": "false"}])
def test_pipeline_does_not_register_sink_when_disabled(load_pipeline, options):
    _, _, dp = load_pipeline(**options)
    dp.foreach_batch_sink.assert_not_called()
    dp.append_flow.assert_not_called()


def test_sink_reads_new_events_and_loads_secret_at_batch_time(load_pipeline, monkeypatch):
    secrets = Mock()
    push = Mock()
    monkeypatch.setitem(sys.modules, "pyspark.dbutils", SimpleNamespace(DBUtils=Mock(return_value=secrets)))
    monkeypatch.setattr(power_bi_push, "push_kpi_rows", push)
    definitions, spark, dp = load_pipeline(enable_power_bi_push="true")
    dp.foreach_batch_sink.assert_called_once_with(name="pbi_push")
    dp.append_flow.assert_called_once_with(target="pbi_push", name="pbi_events_to_sink")
    secrets.secrets.get.assert_not_called()

    definitions["pbi_events_to_sink"]()

    spark.readStream.option.assert_called_once_with("startingVersion", "latest")
    events_table = "`instacart`.`p3-dev_ops`.`stream_pbi_events`"
    spark.readStream.option.return_value.table.assert_called_once_with(events_table)

    batch = Mock()
    snapshot = batch.sparkSession.table.return_value
    totals = Mock()
    monkeypatch.setitem(definitions["pbi_push"].__globals__, "pbi_minute_totals", totals)
    rows = [(10, 2, 5)]
    totals.return_value.collect.return_value = rows
    definitions["pbi_push"](batch, 3)
    batch.sparkSession.table.assert_called_once_with(events_table)
    totals.assert_called_once_with(batch, snapshot)
    secrets.secrets.get.assert_called_once_with("kv", "pbi-push-url")
    push.assert_called_once_with(rows, secrets.secrets.get.return_value)

    secrets.secrets.get.reset_mock()
    push.reset_mock()
    totals.return_value.collect.return_value = []
    definitions["pbi_push"](batch, 4)
    secrets.secrets.get.assert_not_called()
    push.assert_not_called()


@pytest.mark.parametrize(
    "message",
    ["Power BI trả HTTP 429 khi gửi KPI.", "Chưa xác định được kết quả POST KPI tới Power BI."],
)
def test_sink_warns_and_skips_post_failures(load_pipeline, monkeypatch, caplog, message):
    secrets = Mock()
    secrets.secrets.get.return_value = "private-example"
    monkeypatch.setitem(sys.modules, "pyspark.dbutils", SimpleNamespace(DBUtils=Mock(return_value=secrets)))
    push = Mock(side_effect=power_bi_push.PowerBiPushError(message))
    monkeypatch.setattr(power_bi_push, "push_kpi_rows", push)
    definitions, _, _ = load_pipeline(enable_power_bi_push="true")
    sink = definitions["pbi_push"]
    monkeypatch.setitem(sink.__globals__, "pbi_minute_totals", Mock())

    sink(Mock(), 17)

    push.assert_called_once()
    assert f"Bỏ qua POST Power BI ở batch 17: {message}" in caplog.messages
    assert "private-example" not in caplog.text


def test_late_events_republish_the_latest_minute_last(load_pipeline, spark):
    definitions, _, _ = load_pipeline(enable_power_bi_push="true")
    totals = definitions["pbi_minute_totals"]
    minute = datetime(2026, 11, 29, 7, 5, tzinfo=UTC)
    other_minute = datetime(2026, 11, 29, 7, 6, tzinfo=UTC)
    first = spark.createDataFrame([(minute, 4), (minute, 2), (other_minute, 20)], ["minute", "item_count"])
    next_batch = spark.createDataFrame([(minute, 3), (minute, 1)], first.schema)
    snapshot = first.unionByName(next_batch)

    assert [tuple(row) for row in totals(first, first).collect()] == [
        (int(minute.timestamp()), 2, 6),
        (int(other_minute.timestamp()), 1, 20),
    ]
    expected = [(int(minute.timestamp()), 4, 10), (int(other_minute.timestamp()), 1, 20)]
    assert [tuple(row) for row in totals(next_batch, snapshot).collect()] == expected
    assert [tuple(row) for row in totals(next_batch, snapshot).collect()] == expected
    assert totals(next_batch.limit(0), snapshot).count() == 0
