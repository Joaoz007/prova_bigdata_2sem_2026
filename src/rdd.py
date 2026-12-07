
import argparse
import csv
import os
import sys
from pathlib import Path

from pyspark import SparkConf, SparkContext

# Disponibiliza a pasta src para o processo principal e os workers do Spark.
SRC_DIR = str(Path(__file__).resolve().parent)

os.environ["PYTHONPATH"] = (
    SRC_DIR
    + os.pathsep
    + os.environ.get("PYTHONPATH", "")
)

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

def parse_event(line):
    """
    Converte uma linha JSON em um evento.
    """
    import json

    event = json.loads(line)

    if event.get("event_type") != "purchase":
        return None

    return int(event["user_id"]), float(event["price"])


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    conf = (
        SparkConf()
        .setAppName("MercadoFacil-RDD")
        .setMaster("local[*]")
    )

    sc = SparkContext.getOrCreate(conf=conf)
    sc.setLogLevel("ERROR")

    try:
        # Leitura distribuída do arquivo como RDD.
        events_rdd = sc.textFile(str(input_file.resolve()))

        # MAP: transforma cada compra em (user_id, price).
        purchases_rdd = (
            events_rdd
            .map(parse_event)
            .filter(lambda item: item is not None)
        )

        # REDUCE: soma os valores das compras por usuário.
        revenue_rdd = purchases_rdd.reduceByKey(
            lambda value1, value2: value1 + value2
        )

        # Ordena pelo identificador numérico do usuário.
        ordered_rdd = revenue_rdd.sortByKey()

        # Ação: coleta o resultado final para gravar um único CSV.
        results = ordered_rdd.collect()

        output_file.parent.mkdir(parents=True, exist_ok=True)

        with output_file.open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["user_id", "revenue"])

            for user_id, revenue in results:
                writer.writerow([user_id, f"{revenue:.2f}"])

    finally:
        sc.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio RDD usando PySpark."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
