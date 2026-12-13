"""Đếm cặp phổ biến theo hai pha bằng Spark DataFrame."""

import argparse

from pyspark import StorageLevel
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F


def write_pairs(lines: DataFrame, output: str, min_count: int) -> None:
    if min_count < 1:
        raise ValueError("min_count phải >= 1")
    normalized = F.regexp_replace(F.col("value"), r"^\s+|\s+$", "")
    baskets = (
        lines.select(normalized.alias("value"))
        .where(F.col("value") != "")
        .select(
            F.when(
                F.col("value").rlike(r"^[0-9]+(?:\s+[0-9]+)*$"),
                F.array_distinct(F.split("value", r"\s+").cast("array<int>")),
            )
            .otherwise(F.raise_error("idx phải là số nguyên không âm"))
            .alias("items")
        )
        .persist(StorageLevel.MEMORY_AND_DISK)
    )
    try:
        frequent = [
            row.item
            for row in baskets.select(F.explode("items").alias("item"))
            .groupBy("item")
            .count()
            .where(F.col("count") >= min_count)
            .select("item")
            .collect()
        ]
        selected = baskets.select(
            F.array_sort(F.array_intersect("items", F.lit(frequent).cast("array<int>"))).alias("items")
        )
        pairs = selected.select("items", F.posexplode("items").alias("position", "p1")).select(
            "p1", F.explode(F.slice("items", F.col("position") + 2, F.size("items"))).alias("p2")
        )
        pairs.groupBy("p1", "p2").count().where(F.col("count") >= min_count).write.mode("error").csv(output)
    finally:
        baskets.unpersist()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("min_count", type=int)
    args = parser.parse_args()
    spark = SparkSession.builder.appName("pair-count-df").config("spark.sql.ansi.enabled", "true").getOrCreate()
    try:
        write_pairs(spark.read.text(args.input), args.output, args.min_count)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
