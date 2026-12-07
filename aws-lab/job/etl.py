import argparse
import json
import math
import shutil
from collections import defaultdict
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


EVENT_TYPES = {"view", "add_to_cart", "purchase"}

SCHEMAS = {
    "events": pa.schema([
        ("event_id", pa.string()),
        ("user_id", pa.int64()),
        ("product_id", pa.int64()),
        ("event_type", pa.string()),
        ("price", pa.float64()),
        ("ts", pa.int64()),
    ]),
    "products": pa.schema([
        ("product_id", pa.int64()),
        ("category", pa.string()),
        ("brand", pa.string()),
        ("price", pa.float64()),
        ("title", pa.string()),
    ]),
    "reviews": pa.schema([
        ("review_id", pa.string()),
        ("product_id", pa.int64()),
        ("rating", pa.int64()),
        ("text", pa.string()),
    ]),
    "revenue_by_category": pa.schema([
        ("category", pa.string()),
        ("purchase_count", pa.int64()),
        ("revenue", pa.float64()),
    ]),
    "event_counts_by_type": pa.schema([
        ("event_type", pa.string()),
        ("event_count", pa.int64()),
    ]),
    "top_products": pa.schema([
        ("product_id", pa.int64()),
        ("title", pa.string()),
        ("category", pa.string()),
        ("purchase_count", pa.int64()),
        ("revenue", pa.float64()),
    ]),
    "quarantine": pa.schema([
        ("source_file", pa.string()),
        ("record_number", pa.int64()),
        ("reason", pa.string()),
        ("raw_record", pa.string()),
    ]),
}


def is_integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def is_positive_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


def read_jsonl(path):
    records = []
    errors = []

    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError("Registro JSON não é um objeto")
                records.append((number, record, line.strip()))
            except (json.JSONDecodeError, ValueError) as exc:
                errors.append({
                    "source_file": path.name,
                    "record_number": number,
                    "reason": f"JSON inválido: {exc}",
                    "raw_record": line.strip(),
                })

    return records, errors


def reject(source, number, reason, raw):
    return {
        "source_file": source,
        "record_number": number,
        "reason": reason,
        "raw_record": raw,
    }


def validate_products(path):
    data = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(data, list):
        raise ValueError("products.json deve conter uma lista JSON")

    valid = []
    rejected = []
    seen = set()

    for number, record in enumerate(data, start=1):
        raw = json.dumps(record, ensure_ascii=False)

        if not isinstance(record, dict):
            rejected.append(reject(path.name, number, "Registro não é objeto", raw))
            continue

        product_id = record.get("product_id")
        category = record.get("category")
        brand = record.get("brand")
        title = record.get("title")
        price = record.get("price")

        if not is_integer(product_id) or product_id <= 0:
            reason = "product_id inválido: deve ser inteiro positivo"
        elif product_id in seen:
            reason = "product_id duplicado"
        elif not isinstance(category, str) or not category.strip():
            reason = "category ausente ou inválida"
        elif not isinstance(brand, str) or not brand.strip():
            reason = "brand ausente ou inválida"
        elif not isinstance(title, str) or not title.strip():
            reason = "title ausente ou inválido"
        elif not is_positive_number(price):
            reason = "price inválido: deve ser número positivo e finito"
        else:
            reason = None

        if reason:
            rejected.append(reject(path.name, number, reason, raw))
            continue

        seen.add(product_id)
        valid.append({
            "product_id": product_id,
            "category": category.strip(),
            "brand": brand.strip(),
            "price": float(price),
            "title": title.strip(),
        })

    return valid, rejected


def validate_events(path, product_ids):
    records, rejected = read_jsonl(path)
    valid = []
    seen = set()

    for number, record, raw in records:
        event_id = record.get("event_id")
        user_id = record.get("user_id")
        product_id = record.get("product_id")
        event_type = record.get("event_type")
        price = record.get("price")
        ts = record.get("ts")

        if not isinstance(event_id, str) or not event_id.strip():
            reason = "event_id ausente ou inválido"
        elif event_id in seen:
            reason = "event_id duplicado"
        elif not is_integer(user_id) or user_id <= 0:
            reason = "user_id inválido: deve ser inteiro positivo"
        elif not is_integer(product_id) or product_id <= 0:
            reason = "product_id inválido: deve ser inteiro positivo"
        elif product_id not in product_ids:
            reason = "product_id não encontrado na camada silver de produtos"
        elif event_type not in EVENT_TYPES:
            reason = "event_type fora do domínio permitido"
        elif not is_positive_number(price):
            reason = "price inválido: deve ser número positivo e finito"
        elif not is_integer(ts) or ts <= 0:
            reason = "ts inválido: deve ser timestamp inteiro positivo"
        else:
            reason = None

        if reason:
            rejected.append(reject(path.name, number, reason, raw))
            continue

        seen.add(event_id)
        valid.append({
            "event_id": event_id,
            "user_id": user_id,
            "product_id": product_id,
            "event_type": event_type,
            "price": float(price),
            "ts": ts,
        })

    return valid, rejected


def validate_reviews(path, product_ids):
    records, rejected = read_jsonl(path)
    valid = []
    seen = set()

    for number, record, raw in records:
        review_id = record.get("review_id")
        product_id = record.get("product_id")
        rating = record.get("rating")
        text = record.get("text")

        if not isinstance(review_id, str) or not review_id.strip():
            reason = "review_id ausente ou inválido"
        elif review_id in seen:
            reason = "review_id duplicado"
        elif not is_integer(product_id) or product_id <= 0:
            reason = "product_id inválido: deve ser inteiro positivo"
        elif product_id not in product_ids:
            reason = "product_id não encontrado na camada silver de produtos"
        elif not is_integer(rating) or rating < 1 or rating > 5:
            reason = "rating fora do domínio permitido (1 a 5)"
        elif not isinstance(text, str) or not text.strip():
            reason = "text ausente ou inválido"
        else:
            reason = None

        if reason:
            rejected.append(reject(path.name, number, reason, raw))
            continue

        seen.add(review_id)
        valid.append({
            "review_id": review_id,
            "product_id": product_id,
            "rating": rating,
            "text": text.strip(),
        })

    return valid, rejected


def write_parquet(records, path, schema):
    path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pylist(records, schema=schema)
    pq.write_table(table, path, compression="snappy")


def build_gold(events, products):
    product_map = {p["product_id"]: p for p in products}

    category_stats = defaultdict(lambda: {"count": 0, "revenue": 0.0})
    product_stats = defaultdict(lambda: {"count": 0, "revenue": 0.0})
    event_counts = defaultdict(int)

    for event in events:
        event_counts[event["event_type"]] += 1

        if event["event_type"] != "purchase":
            continue

        product = product_map[event["product_id"]]
        category = product["category"]
        product_id = event["product_id"]

        category_stats[category]["count"] += 1
        category_stats[category]["revenue"] += event["price"]

        product_stats[product_id]["count"] += 1
        product_stats[product_id]["revenue"] += event["price"]

    revenue_by_category = [
        {
            "category": category,
            "purchase_count": values["count"],
            "revenue": round(values["revenue"], 2),
        }
        for category, values in sorted(category_stats.items())
    ]

    event_counts_by_type = [
        {"event_type": event_type, "event_count": count}
        for event_type, count in sorted(event_counts.items())
    ]

    top_products = [
        {
            "product_id": product_id,
            "title": product_map[product_id]["title"],
            "category": product_map[product_id]["category"],
            "purchase_count": values["count"],
            "revenue": round(values["revenue"], 2),
        }
        for product_id, values in product_stats.items()
    ]

    top_products.sort(
        key=lambda item: (-item["revenue"], item["product_id"])
    )

    return revenue_by_category, event_counts_by_type, top_products


def run_pipeline(input_dir, output_dir):
    input_dir = Path(input_dir).resolve()
    output_dir = Path(output_dir).resolve()

    if not input_dir.is_dir():
        raise FileNotFoundError(f"Diretório de entrada não encontrado: {input_dir}")

    if input_dir == output_dir or input_dir in output_dir.parents:
        raise ValueError("A saída não pode ficar dentro do diretório de entrada")

    required = ["events.jsonl", "products.json", "reviews.jsonl"]
    for name in required:
        if not (input_dir / name).is_file():
            raise FileNotFoundError(f"Arquivo obrigatório ausente: {name}")

    raw_dir = output_dir / "raw"
    silver_dir = output_dir / "silver"
    gold_dir = output_dir / "gold"
    quarantine_dir = output_dir / "quarantine"

    for directory in [raw_dir, silver_dir, gold_dir, quarantine_dir]:
        directory.mkdir(parents=True, exist_ok=True)

    # Preserva cópias dos arquivos originais na camada raw.
    for source in input_dir.iterdir():
        if source.is_file():
            shutil.copy2(source, raw_dir / source.name)

    products, rejected_products = validate_products(
        input_dir / "products.json"
    )
    product_ids = {p["product_id"] for p in products}

    events, rejected_events = validate_events(
        input_dir / "events.jsonl", product_ids
    )
    reviews, rejected_reviews = validate_reviews(
        input_dir / "reviews.jsonl", product_ids
    )

    write_parquet(products, silver_dir / "products.parquet", SCHEMAS["products"])
    write_parquet(events, silver_dir / "events.parquet", SCHEMAS["events"])
    write_parquet(reviews, silver_dir / "reviews.parquet", SCHEMAS["reviews"])

    revenue, event_counts, top_products = build_gold(events, products)

    write_parquet(
        revenue, gold_dir / "revenue_by_category.parquet",
        SCHEMAS["revenue_by_category"]
    )
    write_parquet(
        event_counts, gold_dir / "event_counts_by_type.parquet",
        SCHEMAS["event_counts_by_type"]
    )
    write_parquet(
        top_products, gold_dir / "top_products.parquet",
        SCHEMAS["top_products"]
    )

    rejected = rejected_products + rejected_events + rejected_reviews

    write_parquet(
        rejected,
        quarantine_dir / "rejected_records.parquet",
        SCHEMAS["quarantine"]
    )

    summary = {
        "input": str(input_dir),
        "output": str(output_dir),
        "raw_files_copied": sum(1 for p in raw_dir.iterdir() if p.is_file()),
        "silver": {
            "products": len(products),
            "events": len(events),
            "reviews": len(reviews),
        },
        "gold": {
            "revenue_by_category": len(revenue),
            "event_counts_by_type": len(event_counts),
            "top_products": len(top_products),
        },
        "quarantine": {
            "total_rejected": len(rejected),
            "products": len(rejected_products),
            "events": len(rejected_events),
            "reviews": len(rejected_reviews),
        },
    }

    summary_path = output_dir / "summary.json"
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    return summary


def main():
    parser = argparse.ArgumentParser(
        description="ETL local das camadas raw, silver e gold"
    )
    parser.add_argument("--input", required=True, help="Diretório dos dados brutos")
    parser.add_argument("--output", required=True, help="Diretório de saída")
    args = parser.parse_args()

    summary = run_pipeline(args.input, args.output)
    print("ETL concluída:")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
