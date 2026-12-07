import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nosql import (
    EXPECTED_FIELDS,
    parse_products,
    print_products,
    query_products,
    test_round_trip as check_round_trip,
)


@pytest.fixture
def sample_products():
    return [
        {
            "product_id": "2001",
            "category": "moda",
            "brand": "Acme",
            "price": "99.90",
            "title": "Camiseta",
        },
        {
            "product_id": "2002",
            "category": "livros",
            "brand": "Globex",
            "price": "49.50",
            "title": "Livro",
        },
        {
            "product_id": "2003",
            "category": "moda",
            "brand": "Acme",
            "price": "79.90",
            "title": "Calça",
        },
    ]


def test_parse_normalizes_types(sample_products):
    products = parse_products(sample_products)

    assert isinstance(products[0]["product_id"], int)
    assert isinstance(products[0]["price"], float)
    assert products[0]["product_id"] == 2001
    assert products[0]["price"] == 99.90


def test_parse_preserves_field_order(sample_products):
    products = parse_products(sample_products)

    assert list(products[0].keys()) == EXPECTED_FIELDS


def test_round_trip_property(sample_products):
    products = parse_products(sample_products)

    serialized = print_products(products)
    reparsed = parse_products(json.loads(serialized))

    assert reparsed == products
    assert check_round_trip(products) is True


def test_query_counts_products_by_category(sample_products):
    products = parse_products(sample_products)

    result = query_products(products)

    assert result == {
        "livros": 1,
        "moda": 2,
    }


def test_query_orders_categories_alphabetically(sample_products):
    products = parse_products(sample_products)

    result = query_products(products)

    assert list(result.keys()) == ["livros", "moda"]


def test_parse_rejects_non_list():
    with pytest.raises(ValueError):
        parse_products({"product_id": 2001})


def test_parse_rejects_non_object_product():
    with pytest.raises(ValueError, match="não é um objeto JSON"):
        parse_products(["produto inválido"])


def test_parse_rejects_missing_fields():
    with pytest.raises(ValueError, match="Campos ausentes"):
        parse_products([
            {
                "product_id": "2001",
                "category": "moda",
            }
        ])
