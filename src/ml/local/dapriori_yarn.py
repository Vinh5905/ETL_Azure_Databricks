"""Chạy DApriori k ≤ 3 trên cùng giỏ HDFS với AprioriMR."""

import argparse

from pyspark.sql import SparkSession

from ml.fim.dapriori import dapriori


def parse_basket(line: str) -> tuple[int, ...]:
    items = {int(token) for token in line.split()}
    if any(item < 0 or item > 2**31 - 1 for item in items):
        raise ValueError("idx phải là số nguyên 32 bit không âm")
    return tuple(sorted(items))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("min_count", type=int)
    parser.add_argument("max_k", type=int, choices=(1, 2, 3))
    args = parser.parse_args()
    spark = SparkSession.builder.appName("dapriori-yarn").getOrCreate()
    try:
        sc = spark.sparkContext
        baskets = sc.textFile(args.input).map(parse_basket).filter(bool)
        result = dapriori(baskets, args.min_count, args.max_k)
        records = [f"{','.join(map(str, items))}\t{count}" for items, count in sorted(result.items())]
        sc.parallelize(records).saveAsTextFile(args.output)
        print(f"application_id={sc.applicationId} n_itemsets={len(records)}", flush=True)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
