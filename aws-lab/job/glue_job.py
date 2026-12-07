import argparse
import json
import sys

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    LongType,
    StringType,
    StructField,
    StructType,
)


EVENT_TYPES = ["view", "add_to_cart", "purchase"]

PRODUCT_SCHEMA = StructType([
    StructField("product_id", LongType()),
    StructField("category", StringType()),
    StructField("brand", StringType()),
    StructField("price", DoubleType()),
    StructField("title", StringType()),
    StructField("_corrupt_record", StringType()),
])

EVENT_SCHEMA = StructType([
    StructField("event_id", StringType()),
    StructField("user_id", LongType()),
    StructField("product_id", LongType()),
    StructField("event_type", StringType()),
    StructField("price", DoubleType()),
    StructField("ts", LongType()),
    StructField("_corrupt_record", StringType()),
])

REVIEW_SCHEMA = StructType([
    StructField("review_id", StringType()),
    StructField("product_id", LongType()),
    StructField("rating", IntegerType()),
    StructField("text", StringType()),
    StructField("_corrupt_record", StringType()),
])

QUARANTINE_SCHEMA = StructType([
    StructField("source_file", StringType()),
    StructField("record_number", LongType()),
    StructField("reason", StringType()),
    StructField("raw_record", StringType()),
])


def get_arguments():
    if "--JOB_NAME" in sys.argv:
        from awsglue.utils import getResolvedOptions

        args = getResolvedOptions(
            sys.argv,
            ["JOB_NAME", "INPUT_PATH", "OUTPUT_PATH"],
        )
        return args["INPUT_PATH"], args["OUTPUT_PATH"]

    parser = argparse.ArgumentParser(
        description="ETL distribuído para as camadas raw, silver e gold"
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    return args.input, args.output


def copy_raw_files(spark, input_path, output_path):
    jvm = spark._jvm
    conf = spark._jsc.hadoopConfiguration()

    source = jvm.org.apache.hadoop.fs.Path(input_path)
    destination = jvm.org.apache.hadoop.fs.Path(
        output_path.rstrip("/") + "/raw"
    )

    if source.toString().rstrip("/") == destination.toString().rstrip("/"):
        return

    source_fs = source.getFileSystem(conf)
    destination_fs = destination.getFileSystem(conf)

    destination_fs.mkdirs(destination)

    for status in source_fs.listStatus(source):
        if status.isFile():
            target = jvm.org.apache.hadoop.fs.Path(
                destination,
                status.getPath().getName(),
            )

            jvm.org.apache.hadoop.fs.FileUtil.copy(
                source_fs,
                status.getPath(),
                destination_fs,
                target,
                False,
                conf,
            )


def raw_record(df):
    columns = [
        F.col(column)
        for column in df.columns
        if column != "_corrupt_record"
    ]

    return F.coalesce(
        F.col("_corrupt_record"),
        F.to_json(F.struct(*columns)),
    )


def add_metadata(df, source_name):
    return (
        df.withColumn("source_file", F.input_file_name())
        .withColumn(
            "record_number",
            F.monotonically_increasing_id() + F.lit(1),
        )
        .withColumn("raw_record", raw_record(df))
    )


def validate_products(spark, input_path):
    path = input_path.rstrip("/") + "/products.json"

    df = (
        spark.read
        .option("multiLine", True)
        .schema(PRODUCT_SCHEMA)
        .json(path)
    )

    df = add_metadata(df, "products.json")

    window = Window.partitionBy("product_id").orderBy("record_number")

    df = df.withColumn(
        "duplicate_number",
        F.row_number().over(window),
    )

    reason = (
        F.when(
            F.col("_corrupt_record").isNotNull(),
            "JSON inválido",
        )
        .when(
            F.col("product_id").isNull() | (F.col("product_id") <= 0),
            "product_id inválido: deve ser inteiro positivo",
        )
        .when(
            F.col("duplicate_number") > 1,
            "product_id duplicado",
        )
        .when(
            F.col("category").isNull()
            | (F.length(F.trim("category")) == 0),
            "category ausente ou inválida",
        )
        .when(
            F.col("brand").isNull()
            | (F.length(F.trim("brand")) == 0),
            "brand ausente ou inválida",
        )
        .when(
            F.col("title").isNull()
            | (F.length(F.trim("title")) == 0),
            "title ausente ou inválido",
        )
        .when(
            F.col("price").isNull()
            | F.isnan("price")
            | (F.col("price") <= 0)
            | (F.abs(F.col("price")) == float("inf")),
            "price inválido: deve ser número positivo e finito",
        )
    )

    checked = df.withColumn("reason", reason)

    valid = (
        checked.filter(F.col("reason").isNull())
        .select(
            "product_id",
            F.trim("category").alias("category"),
            F.trim("brand").alias("brand"),
            "price",
            F.trim("title").alias("title"),
        )
    )

    rejected = checked.filter(F.col("reason").isNotNull()).select(
        "source_file",
        "record_number",
        "reason",
        "raw_record",
    )

    return valid, rejected


def validate_events(spark, input_path, product_ids):
    path = input_path.rstrip("/") + "/events.jsonl"

    df = (
        spark.read
        .schema(EVENT_SCHEMA)
        .json(path)
    )

    df = add_metadata(df, "events.jsonl")

    window = Window.partitionBy("event_id").orderBy("record_number")

    df = df.withColumn(
        "duplicate_number",
        F.row_number().over(window),
    )

    df = df.join(
        product_ids.withColumn("_product_exists", F.lit(True)),
        "product_id",
        "left",
    )

    reason = (
        F.when(
            F.col("_corrupt_record").isNotNull(),
            "JSON inválido",
        )
        .when(
            F.col("event_id").isNull()
            | (F.length(F.trim("event_id")) == 0),
            "event_id ausente ou inválido",
        )
        .when(
            F.col("duplicate_number") > 1,
            "event_id duplicado",
        )
        .when(
            F.col("user_id").isNull() | (F.col("user_id") <= 0),
            "user_id inválido: deve ser inteiro positivo",
        )
        .when(
            F.col("product_id").isNull() | (F.col("product_id") <= 0),
            "product_id inválido: deve ser inteiro positivo",
        )
        .when(
            F.col("_product_exists").isNull(),
            "product_id não encontrado na camada silver de produtos",
        )
        .when(
            ~F.col("event_type").isin(EVENT_TYPES)
            | F.col("event_type").isNull(),
            "event_type fora do domínio permitido",
        )
        .when(
            F.col("price").isNull()
            | F.isnan("price")
            | (F.col("price") <= 0)
            | (F.abs(F.col("price")) == float("inf")),
            "price inválido: deve ser número positivo e finito",
        )
        .when(
            F.col("ts").isNull() | (F.col("ts") <= 0),
            "ts inválido: deve ser timestamp inteiro positivo",
        )
    )

    checked = df.withColumn("reason", reason)

    valid = checked.filter(F.col("reason").isNull()).select(
        "event_id",
        "user_id",
        "product_id",
        "event_type",
        "price",
        "ts",
    )

    rejected = checked.filter(F.col("reason").isNotNull()).select(
        "source_file",
        "record_number",
        "reason",
        "raw_record",
    )

    return valid, rejected


def validate_reviews(spark, input_path, product_ids):
    path = input_path.rstrip("/") + "/reviews.jsonl"

    df = (
        spark.read
        .schema(REVIEW_SCHEMA)
        .json(path)
    )

    df = add_metadata(df, "reviews.jsonl")

    window = Window.partitionBy("review_id").orderBy("record_number")

    df = df.withColumn(
        "duplicate_number",
        F.row_number().over(window),
    )

    df = df.join(
        product_ids.withColumn("_product_exists", F.lit(True)),
        "product_id",
        "left",
    )

    reason = (
        F.when(
            F.col("_corrupt_record").isNotNull(),
            "JSON inválido",
        )
        .when(
            F.col("review_id").isNull()
            | (F.length(F.trim("review_id")) == 0),
            "review_id ausente ou inválido",
        )
        .when(
            F.col("duplicate_number") > 1,
            "review_id duplicado",
        )
        .when(
            F.col("product_id").isNull() | (F.col("product_id") <= 0),
            "product_id inválido: deve ser inteiro positivo",
        )
        .when(
            F.col("_product_exists").isNull(),
            "product_id não encontrado na camada silver de produtos",
        )
        .when(
            F.col("rating").isNull()
            | (F.col("rating") < 1)
            | (F.col("rating") > 5),
            "rating fora do domínio permitido (1 a 5)",
        )
        .when(
            F.col("text").isNull()
            | (F.length(F.trim("text")) == 0),
            "text ausente ou inválido",
        )
    )

    checked = df.withColumn("reason", reason)

    valid = checked.filter(F.col("reason").isNull()).select(
        "review_id",
        "product_id",
        "rating",
        F.trim("text").alias("text"),
    )

    rejected = checked.filter(F.col("reason").isNotNull()).select(
        "source_file",
        "record_number",
        "reason",
        "raw_record",
    )

    return valid, rejected


def run_pipeline(spark, input_path, output_path):
    # No S3, Raw j? deve estar carregado e nunca pode ser apagado.
    # Localmente, a sa?da pode ser recriada para testes reproduz?veis.
    if not input_path.startswith("s3://"):
        output_fs_path = spark._jvm.org.apache.hadoop.fs.Path(output_path)
        output_fs = output_fs_path.getFileSystem(
            spark._jsc.hadoopConfiguration()
        )

        if output_fs.exists(output_fs_path):
            output_fs.delete(output_fs_path, True)

        copy_raw_files(spark, input_path, output_path)

    products, rejected_products = validate_products(spark, input_path)

    product_ids = products.select("product_id").distinct()

    events, rejected_events = validate_events(
        spark, input_path, product_ids
    )

    reviews, rejected_reviews = validate_reviews(
        spark, input_path, product_ids
    )

    silver = output_path.rstrip("/") + "/silver"
    gold = output_path.rstrip("/") + "/gold"
    quarantine = output_path.rstrip("/") + "/quarantine"

    products.write.mode("overwrite").parquet(silver + "/products")
    events.write.mode("overwrite").parquet(silver + "/events")
    reviews.write.mode("overwrite").parquet(silver + "/reviews")

    revenue = (
        events.filter(F.col("event_type") == "purchase")
        .join(products.select("product_id", "category"), "product_id")
        .groupBy("category")
        .agg(
            F.count("*").cast("long").alias("purchase_count"),
            F.round(F.sum("price"), 2).alias("revenue"),
        )
    )

    event_counts = (
        events.groupBy("event_type")
        .agg(F.count("*").cast("long").alias("event_count"))
    )

    top_products = (
        events.filter(F.col("event_type") == "purchase")
        .groupBy("product_id")
        .agg(
            F.count("*").cast("long").alias("purchase_count"),
            F.round(F.sum("price"), 2).alias("revenue"),
        )
        .join(
            products.select("product_id", "title", "category"),
            "product_id",
        )
        .select(
            "product_id",
            "title",
            "category",
            "purchase_count",
            "revenue",
        )
        .orderBy(F.desc("revenue"), F.asc("product_id"))
    )

    revenue.write.mode("overwrite").parquet(
        gold + "/revenue_by_category"
    )
    event_counts.write.mode("overwrite").parquet(
        gold + "/event_counts_by_type"
    )
    top_products.write.mode("overwrite").parquet(
        gold + "/top_products"
    )

    rejected = (
        rejected_products
        .unionByName(rejected_events)
        .unionByName(rejected_reviews)
    )

    rejected.write.mode("overwrite").parquet(
        quarantine + "/rejected_records"
    )

    summary = {
        "silver": {
            "products": products.count(),
            "events": events.count(),
            "reviews": reviews.count(),
        },
        "gold": {
            "revenue_by_category": revenue.count(),
            "event_counts_by_type": event_counts.count(),
            "top_products": top_products.count(),
        },
        "quarantine": {
            "total_rejected": rejected.count(),
        },
    }

    summary_path = output_path.rstrip("/") + "/summary.json"

    summary_df = spark.createDataFrame(
        [(json.dumps(summary, ensure_ascii=False),)],
        ["summary"],
    )

    summary_df.coalesce(1).write.mode("overwrite").text(
        summary_path
    )

    return summary


def main():
    input_path, output_path = get_arguments()

    spark = (
        SparkSession.builder
        .appName("MercadoFacil-Glue-ETL")
        .getOrCreate()
    )

    try:
        summary = run_pipeline(spark, input_path, output_path)
        print("ETL concluída:")
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
