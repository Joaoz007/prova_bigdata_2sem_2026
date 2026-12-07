
import argparse
import csv
from pathlib import Path


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    categories = []

    with input_file.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != ["category", "revenue"]:
            raise ValueError(
                "O CSV deve conter as colunas category,revenue."
            )

        for row in reader:
            categories.append({
                "category": row["category"],
                "revenue": float(row["revenue"]),
            })

    # Ordena pela receita decrescente e categoria crescente.
    categories.sort(
        key=lambda item: (-item["revenue"], item["category"])
    )

    # Seleciona as cinco primeiras categorias.
    top_categories = categories[:5]

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["category", "revenue", "rank"])

        for rank, item in enumerate(top_categories, start=1):
            writer.writerow([
                item["category"],
                f"{item['revenue']:.2f}",
                rank,
            ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio DW: ranking das categorias por faturamento."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
