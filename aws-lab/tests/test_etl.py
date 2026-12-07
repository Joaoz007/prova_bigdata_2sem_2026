import json
import shutil
import sys
from pathlib import Path

import pyarrow.parquet as pq

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "job")
)

from etl import run_pipeline


BASE = Path(__file__).resolve().parents[2] / "data" / "amostra"


def preparar_amostra(tmp_path):
    destino = tmp_path / "entrada"
    shutil.copytree(BASE, destino)
    return destino


def ler_jsonl(path):
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def ler_parquet(path):
    return pq.read_table(path).to_pylist()


def test_amostra_valida_sem_rejeicoes(tmp_path):
    entrada = preparar_amostra(tmp_path)
    saida = tmp_path / "saida"

    resumo = run_pipeline(entrada, saida)

    assert resumo["silver"] == {
        "products": 10,
        "events": 60,
        "reviews": 15,
    }

    assert resumo["quarantine"]["total_rejected"] == 0

    assert len(ler_parquet(
        saida / "gold" / "revenue_by_category.parquet"
    )) == 3


def test_registros_invalidos_sao_enviados_a_quarentena(tmp_path):
    entrada = preparar_amostra(tmp_path)
    saida = tmp_path / "saida"

    # Produto duplicado e produto com preço inválido.
    produtos = json.loads(
        (entrada / "products.json").read_text(encoding="utf-8")
    )
    produtos.append(dict(produtos[0]))
    produto_invalido = dict(produtos[1])
    produto_invalido["product_id"] = 9999
    produto_invalido["price"] = -10
    produtos.append(produto_invalido)

    (entrada / "products.json").write_text(
        json.dumps(produtos, ensure_ascii=False),
        encoding="utf-8"
    )

    # Evento com tipo desconhecido, preço zero e produto inexistente.
    eventos = ler_jsonl(entrada / "events.jsonl")

    evento_tipo = dict(eventos[0])
    evento_tipo["event_id"] = "evt-invalid-type"
    evento_tipo["event_type"] = "refund"

    evento_preco = dict(eventos[0])
    evento_preco["event_id"] = "evt-invalid-price"
    evento_preco["price"] = 0

    evento_produto = dict(eventos[0])
    evento_produto["event_id"] = "evt-invalid-product"
    evento_produto["product_id"] = 99999

    with (entrada / "events.jsonl").open("a", encoding="utf-8") as file:
        for evento in [evento_tipo, evento_preco, evento_produto]:
            file.write(json.dumps(evento) + "\n")

    # Avaliação com nota fora do intervalo e produto inexistente.
    reviews = ler_jsonl(entrada / "reviews.jsonl")

    review_nota = dict(reviews[0])
    review_nota["review_id"] = "rev-invalid-rating"
    review_nota["rating"] = 6

    review_produto = dict(reviews[0])
    review_produto["review_id"] = "rev-invalid-product"
    review_produto["product_id"] = 99999

    with (entrada / "reviews.jsonl").open("a", encoding="utf-8") as file:
        for review in [review_nota, review_produto]:
            file.write(json.dumps(review) + "\n")

    resumo = run_pipeline(entrada, saida)

    rejeitados = ler_parquet(
        saida / "quarantine" / "rejected_records.parquet"
    )

    motivos = [registro["reason"] for registro in rejeitados]

    assert resumo["quarantine"]["products"] == 2
    assert resumo["quarantine"]["events"] == 3
    assert resumo["quarantine"]["reviews"] == 2
    assert resumo["quarantine"]["total_rejected"] == 7

    assert any("duplicado" in motivo for motivo in motivos)
    assert any("price inválido" in motivo for motivo in motivos)
    assert any("event_type" in motivo for motivo in motivos)
    assert any("rating" in motivo for motivo in motivos)
    assert any("product_id não encontrado" in motivo for motivo in motivos)


def test_jsonl_malformado_vai_para_quarentena(tmp_path):
    entrada = preparar_amostra(tmp_path)
    saida = tmp_path / "saida"

    with (entrada / "events.jsonl").open("a", encoding="utf-8") as file:
        file.write('{"event_id": "quebrado"\n')

    resumo = run_pipeline(entrada, saida)

    rejeitados = ler_parquet(
        saida / "quarantine" / "rejected_records.parquet"
    )

    assert resumo["quarantine"]["events"] == 1
    assert resumo["quarantine"]["total_rejected"] == 1
    assert any(
        registro["source_file"] == "events.jsonl"
        and "JSON inválido" in registro["reason"]
        for registro in rejeitados
    )
