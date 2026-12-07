
import argparse
import csv
import json
from pathlib import Path

from wordcount import run as run_wordcount
from stream import run as run_stream
from nosql import run as run_nosql
from rdd import run as run_rdd
from sql import run as run_sql
from ml import run as run_ml
from nlp import run as run_nlp
from dw import run as run_dw
from viz import run as run_viz


def read_csv(path: Path) -> list:
    """Lê um CSV e retorna suas linhas como dicionários."""
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def run(input_path: str, output_path: str) -> None:
    input_dir = Path(input_path)
    summary_file = Path(output_path)

    if not input_dir.is_dir():
        raise FileNotFoundError(
            f"Diretório de entrada não encontrado: {input_dir}"
        )

    required_files = [
        "titles.txt",
        "events.jsonl",
        "products.json",
        "events.parquet",
        "products.parquet",
        "reviews.jsonl",
        "features.parquet",
    ]

    for filename in required_files:
        file_path = input_dir / filename

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Arquivo de entrada não encontrado: {file_path}"
            )

    # O diretório de saída será o diretório do arquivo de resumo.
    output_dir = summary_file.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    # Caminhos dos arquivos intermediários.
    wordcount_file = output_dir / "wordcount.csv"
    event_counts_file = output_dir / "event_counts.csv"
    catalog_file = output_dir / "catalog_query.json"
    revenue_user_file = output_dir / "revenue_by_user.csv"
    revenue_category_file = output_dir / "revenue_by_category.csv"
    ml_metrics_file = output_dir / "ml_metrics.json"
    sentiment_file = output_dir / "sentiment.csv"
    top_categories_file = output_dir / "top_categories.csv"
    dashboard_file = output_dir / "dashboard_dataset.csv"

    # 1. WordCount
    run_wordcount(
        str(input_dir / "titles.txt"),
        str(wordcount_file),
    )

    # 2. Stream
    run_stream(
        str(input_dir / "events.jsonl"),
        str(event_counts_file),
    )

    # 3. NoSQL
    run_nosql(
        str(input_dir / "products.json"),
        str(catalog_file),
    )

    # 4. RDD
    run_rdd(
        str(input_dir / "events.jsonl"),
        str(revenue_user_file),
    )

    # 5. SQL
    run_sql(
        str(input_dir),
        str(revenue_category_file),
    )

    # 6. Machine Learning
    run_ml(
        str(input_dir / "features.parquet"),
        str(ml_metrics_file),
    )

    # 7. NLP
    run_nlp(
        str(input_dir / "reviews.jsonl"),
        str(sentiment_file),
    )

    # 8. Data Warehouse
    run_dw(
        str(revenue_category_file),
        str(top_categories_file),
    )

    # 9. Visualização
    run_viz(
        str(top_categories_file),
        str(dashboard_file),
    )

    # Consolidação dos resultados dos estágios.
    event_counts = {
        row["event_type"]: int(row["count"])
        for row in read_csv(event_counts_file)
    }

    with catalog_file.open("r", encoding="utf-8") as file:
        products_por_categoria = json.load(file)

    usuarios_com_receita = len(read_csv(revenue_user_file))

    top_rows = read_csv(top_categories_file)

    categorias_ranqueadas = [
        row["category"]
        for row in sorted(
            top_rows,
            key=lambda row: int(row["rank"]),
        )
    ]

    top_category = (
        categorias_ranqueadas[0]
        if categorias_ranqueadas
        else None
    )

    with ml_metrics_file.open("r", encoding="utf-8") as file:
        ml_accuracy = float(json.load(file)["accuracy"])

    sentiment_counts = {
        "neg": 0,
        "neu": 0,
        "pos": 0,
    }

    for row in read_csv(sentiment_file):
        sentiment = row["sentiment"]

        if sentiment not in sentiment_counts:
            raise ValueError(
                f"Sentimento desconhecido: {sentiment}"
            )

        sentiment_counts[sentiment] += 1

    # Resumo final com exatamente as sete chaves exigidas.
    summary = {
        "event_counts": event_counts,
        "products_por_categoria": products_por_categoria,
        "usuarios_com_receita": usuarios_com_receita,
        "categorias_ranqueadas": categorias_ranqueadas,
        "top_category": top_category,
        "ml_accuracy": ml_accuracy,
        "sentiment_counts": sentiment_counts,
    }

    with summary_file.open("w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        file.write("\n")

    print(f"Pipeline concluído: {summary_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio Pipeline: integração dos estágios do MercadoFacil."
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    run(args.input, args.output)
