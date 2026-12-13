"""Dựng giỏ prior từ CSV Instacart bằng Spark on YARN."""

import argparse

from pyspark import StorageLevel
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, LongType, StringType, StructField, StructType

ORDERS = StructType(
    [StructField("order_id", LongType()), StructField("user_id", LongType()), StructField("eval_set", StringType())]
    + [
        StructField(name, StringType())
        for name in ("order_number", "order_dow", "order_hour_of_day", "days_since_prior_order")
    ]
)
ORDER_ITEMS = StructType(
    [StructField("order_id", LongType()), StructField("product_id", IntegerType())]
    + [StructField(name, StringType()) for name in ("add_to_cart_order", "reordered")]
)


def build_baskets(orders: DataFrame, items: DataFrame) -> DataFrame:
    prior = orders.where(F.col("eval_set") == "prior").select("order_id", "user_id")
    products = items.select("order_id", "product_id").where(F.col("product_id") > 0)
    return (
        prior.join(products, "order_id", "inner")
        .groupBy("order_id", "user_id")
        .agg(F.sort_array(F.collect_set("product_id")).alias("items"))
        .withColumn("n_items", F.size("items"))
        .withColumn("split", F.lit("prior"))
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orders", default="hdfs:///raw/instacart/orders.csv")
    parser.add_argument("--items", default="hdfs:///raw/instacart/order_products__prior.csv")
    parser.add_argument("--output", default="hdfs:///ds/demo/prior_baskets")
    parser.add_argument("--expected", type=int, default=3_214_874)
    args = parser.parse_args()
    spark = SparkSession.builder.appName("instacart-build-prior-baskets").getOrCreate()
    try:
        reader = spark.read.option("header", "true").option("mode", "FAILFAST").option("enforceSchema", "false")
        orders = reader.schema(ORDERS).csv(args.orders)
        items = reader.schema(ORDER_ITEMS).csv(args.items)
        baskets = build_baskets(orders, items).persist(StorageLevel.MEMORY_AND_DISK)
        actual = baskets.count()
        if actual != args.expected:
            raise RuntimeError(f"Có {actual} giỏ prior, yêu cầu {args.expected}")
        baskets.write.mode("overwrite").parquet(args.output)
        print(f"prior_baskets={actual} application_id={spark.sparkContext.applicationId}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
