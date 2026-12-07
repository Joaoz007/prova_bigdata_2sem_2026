
import argparse
import json
from collections import Counter
from pathlib import Path


EXPECTED_FIELDS = [
    "product_id",
    "category",
    "brand",
    "price",
    "title",
]


def parse_products(data):
    """
    Converte os dados JSON para uma estrutura normalizada.

    Normalizações:
    - product_id para int;
    - price para float;
    - mantém a ordem dos campos exigidos.
    """
    if not isinstance(data, list):
        raise ValueError("O JSON de produtos deve conter uma lista.")

    products = []

    for index, product in enumerate(data):
        if not isinstance(product, dict):
            raise ValueError(
                f"Produto na posição {index} não é um objeto JSON."
            )

        missing_fields = [
            field for field in EXPECTED_FIELDS
            if field not in product
        ]

        if missing_fields:
            raise ValueError(
                f"Campos ausentes no produto {index}: {missing_fields}"
            )

        normalized = {
            "product_id": int(product["product_id"]),
            "category": product["category"],
            "brand": product["brand"],
            "price": float(product["price"]),
            "title": product["title"],
        }

        products.append(normalized)

    return products


def print_products(products):
    """
    Serializa os produtos em JSON preservando a ordem dos campos.
    """
    return json.dumps(
        products,
        ensure_ascii=False,
        indent=2,
    )


def test_round_trip(products):
    """
    Verifica a propriedade:
    parse(print(parse(x))) == parse(x)
    """
    serialized = print_products(products)
    reparsed = parse_products(json.loads(serialized))

    if reparsed != products:
        raise AssertionError("Falha no teste de round-trip.")

    return True


def query_products(products):
    """
    Agrega a quantidade de produtos por categoria.
    """
    counts = Counter(
        product["category"] for product in products
    )

    return {
        category: counts[category]
        for category in sorted(counts)
    }


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    with input_file.open("r", encoding="utf-8") as file:
        raw_data = json.load(file)

    products = parse_products(raw_data)

    # Teste obrigatório de serialização e leitura.
    test_round_trip(products)

    result = query_products(products)

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            ensure_ascii=False,
            indent=2,
        )
        file.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio NoSQL: normalização e agregação de produtos."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
