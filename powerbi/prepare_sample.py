"""Tạo bản PBIP mẫu cục bộ từ dự án Instacart."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

PROJECT = Path(__file__).resolve().with_name("instacart")
TABLE_DEFINITION = Path("instacart.SemanticModel/definition/tables")
STREAM_TYPES = [
    ("minute", "type datetime"),
    ("orders", "Int64.Type"),
    ("items", "Int64.Type"),
    ("users", "Int64.Type"),
]
LATENCY_TYPES = [
    ("event_id", "type text"),
    ("replay_run_id", "type text"),
    ("producer_location", "type text"),
    ("produced_at", "type datetime"),
    ("_enqueued_ts", "type datetime"),
    ("_ingest_ts", "type datetime"),
    ("_silver_ts", "type datetime"),
    ("ms_producer_to_eh", "type number"),
    ("ms_eh_to_bronze", "type number"),
    ("ms_end_to_end", "type number"),
    ("eh_region", "type text"),
    ("dbx_region", "type text"),
]


def sample_partition(table: str, columns: list[tuple[str, str]]) -> str:
    types = ", ".join(f'{{"{name}", {kind}}}' for name, kind in columns)
    lines = [
        f"\tpartition {table} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tlet",
        f"\t\t\t    Rows = Csv.Document(Text.ToBinary(SampleCsv[{table}]), "
        '[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "\t\t\t    Sample = Table.PromoteHeaders(Rows, [PromoteAllScalars=true]),",
        f'\t\t\t    Typed = Table.TransformColumnTypes(Sample, {{{types}}}, "en-US")',
    ]
    if table == "stream_kpi_1m":
        lines[-1] += ","
        lines.extend(
            [
                "\t\t\t    UtcNow = DateTimeZone.RemoveZone(DateTimeZone.FixedUtcNow()),",
                "\t\t\t    CurrentMinute = DateTime.FromText(DateTime.ToText(UtcNow, "
                '[Format="yyyy-MM-dd HH:mm:00", Culture="en-US"])),',
                "\t\t\t    Offset = CurrentMinute - #duration(0, 0, 10, 0) - List.Max(Typed[minute]),",
                '\t\t\t    Result = Table.TransformColumns(Typed, {{"minute", each _ + Offset, type datetime}})',
            ]
        )
    result = "Result" if table == "stream_kpi_1m" else "Typed"
    lines.extend(["\t\t\tin", f"\t\t\t    {result}", ""])
    return "\n".join(lines)


def prepare_sample(destination: Path) -> Path:
    source = PROJECT.resolve()
    destination = destination.resolve()
    if destination.is_relative_to(source):
        raise ValueError("Chọn thư mục đích bên ngoài dự án nguồn.")
    changes = {}
    for table, columns in (("stream_kpi_1m", STREAM_TYPES), ("streaming_latency", LATENCY_TYPES)):
        relative_path = TABLE_DEFINITION / f"{table}.tmdl"
        contents = (source / relative_path).read_text(encoding="utf-8-sig")
        header, separator, partition = contents.partition(f"\tpartition {table} = m\n")
        if not separator or not partition.startswith("\t\tmode: directQuery\n"):
            raise ValueError(f"Không tìm thấy partition DirectQuery của {table}.")
        changes[relative_path] = header + sample_partition(table, columns)

    shutil.copytree(source, destination, ignore=shutil.ignore_patterns(".pbi", "cache.abf", "localSettings.json"))
    for relative_path, contents in changes.items():
        (destination / relative_path).write_text(contents, encoding="utf-8")
    return destination / "instacart.pbip"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Thư mục đích chưa tồn tại.")
    args = parser.parse_args()
    print(prepare_sample(args.destination))


if __name__ == "__main__":
    main()
