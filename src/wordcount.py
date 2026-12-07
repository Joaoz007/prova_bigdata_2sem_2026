
import argparse
import csv
from pathlib import Path

from pyspark import SparkConf, SparkContext


def map_words(line):
    """
    MAP: transforma cada palavra em um par (palavra, 1).
    """
    return [(word, 1) for word in line.split()]


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    conf = (
        SparkConf()
        .setAppName("MercadoFacil-WordCount")
        .setMaster("local[*]")
    )

    sc = SparkContext.getOrCreate(conf=conf)
    sc.setLogLevel("ERROR")

    try:
        # Leitura distribuída do arquivo.
        lines_rdd = sc.textFile(str(input_file.resolve()))

        # MAP: gera pares (palavra, 1) em cada partição.
        mapped_rdd = lines_rdd.flatMap(map_words)

        # SHUFFLE + REDUCE: agrupa as palavras entre partições
        # e soma suas ocorrências.
        reduced_rdd = mapped_rdd.reduceByKey(
            lambda count1, count2: count1 + count2
        )

        # Ordenação global: quantidade decrescente e palavra crescente.
        ordered_rdd = reduced_rdd.sortBy(
            lambda item: (-item[1], item[0])
        )

        # Coleta apenas o resultado final para gravar um CSV único.
        results = ordered_rdd.collect()

        output_file.parent.mkdir(parents=True, exist_ok=True)

        with output_file.open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(["word", "count"])
            writer.writerows(results)

    finally:
        sc.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="WordCount distribuído usando PySpark RDD."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
