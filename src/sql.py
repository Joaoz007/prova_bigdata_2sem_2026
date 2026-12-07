
import argparse
import csv
from pathlib import Path

from pyspark.sql import SparkSession


def run(input_path: str, output_path: str) -> None:
    input_dir = Path(input_path)
    output_file = Path(output_path)

    events_file = input_dir / "events.parquet"
    products_file = input_dir / "products.parquet"

    if not input_dir.is_dir():
        raise FileNotFoundError(
            f"Diretório de entrada não encontrado: {input_dir}"
        )

    if not events_file.is_file():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {events_file}"
        )

    if not products_file.is_file():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {products_file}"
        )

    spark = (
        SparkSession.builder
        .appName("MercadoFacil-SQL")
        .master("local[*]")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    try:
        # Leitura dos arquivos Parquet.
        events_df = spark.read.parquet(str(events_file.resolve()))
        products_df = spark.read.parquet(str(products_file.resolve()))

        # Disponibiliza os DataFrames para consulta SQL.
        events_df.createOrReplaceTempView("events")
        products_df.createOrReplaceTempView("products")

        # Consulta SQL: compras, junção e faturamento por categoria.
        query = """
            SELECT
                p.category AS category,
                SUM(e.price) AS revenue
            FROM events e
            INNER JOIN products p
                ON e.product_id = p.product_id
            WHERE e.event_type = 'purchase'
            GROUP BY p.category
            ORDER BY p.category ASC
        """

        result_df = spark.sql(query)

        # Coleta o resultado para gerar um único arquivo CSV.
        results = result_df.collect()

        output_file.parent.mkdir(parents=True, exist_ok=True)

        with output_file.open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["category", "revenue"])

            for row in results:
                writer.writerow([
                    row["category"],
                    f"{float(row['revenue']):.2f}",
                ])

    finally:
        spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio SQL usando Spark DataFrame e SQL."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
