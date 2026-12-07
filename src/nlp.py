
import argparse
import csv
import json
from pathlib import Path


POSITIVE_WORDS = {
    "excelente",
    "adorei",
    "recomendo",
    "otima",
    "rapida",
    "satisfeito",
    "perfeito",
    "funcionou",
    "bem",
    "gostei",
    "muito",
    "bastante",
    "super",
    "qualidade",
}

NEGATIVE_WORDS = {
    "pessimo",
    "quebrou",
    "nao",
    "ruim",
    "defeito",
    "horrivel",
    "decepcionado",
    "fraco",
    "perda",
}


def classify_sentiment(text: str) -> tuple[int, str]:
    """
    Conta palavras positivas e negativas e determina o sentimento.
    """
    words = text.lower().split()

    positive_count = sum(
        word in POSITIVE_WORDS for word in words
    )

    negative_count = sum(
        word in NEGATIVE_WORDS for word in words
    )

    if positive_count > negative_count:
        sentiment = "pos"
    elif negative_count > positive_count:
        sentiment = "neg"
    else:
        sentiment = "neu"

    return len(text.split()), sentiment


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    results = []

    with input_file.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                review = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"JSON inválido na linha {line_number}: {error}"
                ) from error

            if "review_id" not in review or "text" not in review:
                raise ValueError(
                    f"Campos review_id ou text ausentes na linha {line_number}"
                )

            tokens, sentiment = classify_sentiment(review["text"])

            results.append({
                "review_id": str(review["review_id"]),
                "tokens": tokens,
                "sentiment": sentiment,
            })

    # Mantém os IDs como texto e ordena em ordem crescente.
    results.sort(key=lambda item: item["review_id"])

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["review_id", "tokens", "sentiment"])

        for result in results:
            writer.writerow([
                result["review_id"],
                result["tokens"],
                result["sentiment"],
            ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio NLP: análise de sentimentos das avaliações."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
