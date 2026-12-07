
import argparse
import csv
import tempfile
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count
from pyspark.sql.types import StringType, StructField, StructType


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    schema = StructType([
        StructField("event_type", StringType(), True),
    ])

    spark = (
        SparkSession.builder
        .appName("MercadoFacil-StructuredStreaming")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    try:
        # Origem de streaming: lê somente o arquivo informado
        # dentro da pasta, sem incluir outros arquivos JSON.
        events_stream = (
            spark.readStream
            .schema(schema)
            .option("pathGlobFilter", input_file.name)
            .json(str(input_file.parent.resolve()))
        )

        # Agregação contínua por tipo de evento.
        event_counts = (
            events_stream
            .groupBy("event_type")
            .agg(count("*").alias("count"))
        )

        # Diretório temporário para o checkpoint da consulta.
        with tempfile.TemporaryDirectory(
            prefix="mercadofacil_stream_"
        ) as checkpoint_dir:

            query = (
                event_counts.writeStream
                .format("memory")
                .queryName("mercadofacil_event_counts")
                .outputMode("complete")
                .option("checkpointLocation", checkpoint_dir)
                .trigger(availableNow=True)
                .start()
            )

            # Aguarda o consumo de todos os arquivos disponíveis.
            query.awaitTermination()

            # Recupera o resultado acumulado.
            results = (
                spark.table("mercadofacil_event_counts")
                .orderBy(col("event_type").asc())
                .collect()
            )

        output_file.parent.mkdir(parents=True, exist_ok=True)

        with output_file.open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["event_type", "count"])

            for row in results:
                writer.writerow([row["event_type"], row["count"]])

    finally:
        spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio Stream usando Spark Structured Streaming."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
