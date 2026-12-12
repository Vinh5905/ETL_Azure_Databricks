"""Đếm cặp phổ biến theo hai pha bằng Spark RDD."""

import argparse
from itertools import combinations
from operator import add

from pyspark import RDD, StorageLevel
from pyspark.sql import SparkSession


def parse_basket(line: str) -> tuple[int, ...]:
    items = {int(token) for token in line.split()}
    if any(item < 0 or item > 2**31 - 1 for item in items):
        raise ValueError("idx phải là số nguyên 32 bit không âm")
    return tuple(sorted(items))


def write_pairs(lines: RDD, output: str, min_count: int) -> None:
    if min_count < 1:
        raise ValueError("min_count phải >= 1")
    baskets = lines.map(parse_basket).persist(StorageLevel.MEMORY_AND_DISK)
    try:
        frequent = (
            baskets.flatMap(lambda basket: ((item, 1) for item in basket))
            .reduceByKey(add)
            .filter(lambda row: row[1] >= min_count)
            .keys()
            .collect()
        )
        allowed = lines.context.broadcast(frozenset(frequent))
        try:
            (
                baskets.flatMap(
                    lambda basket: ((pair, 1) for pair in combinations((i for i in basket if i in allowed.value), 2))
                )
                .reduceByKey(add)
                .filter(lambda row: row[1] >= min_count)
                .map(lambda row: f"{row[0][0]},{row[0][1]},{row[1]}")
                .saveAsTextFile(output)
            )
        finally:
            allowed.destroy()
    finally:
        baskets.unpersist()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("min_count", type=int)
    args = parser.parse_args()
    spark = SparkSession.builder.appName("pair-count-rdd").getOrCreate()
    try:
        write_pairs(spark.sparkContext.textFile(args.input), args.output, args.min_count)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
