import csv

from src.dw import run


def read_csv(path):
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_ranking_por_receita(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue\n"
        "moda,100.00\n"
        "livros,300.00\n"
        "eletronicos,200.00\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert [row["category"] for row in rows] == [
        "livros", "eletronicos", "moda"
    ]
    assert [row["rank"] for row in rows] == ["1", "2", "3"]


def test_desempate_por_categoria(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue\n"
        "moda,100.00\n"
        "livros,100.00\n"
        "eletronicos,100.00\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert [row["category"] for row in rows] == [
        "eletronicos", "livros", "moda"
    ]


def test_limita_a_cinco_categorias(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue\n"
        "a,10\nb,20\nc,30\nd,40\ne,50\nf,60\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert len(rows) == 5
    assert rows[0]["category"] == "f"
    assert rows[-1]["category"] == "b"


def test_aceita_menos_de_cinco_categorias(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue\n"
        "moda,100\nlivros,200\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert len(rows) == 2
    assert rows[0]["revenue"] == "200.00"
    assert rows[1]["revenue"] == "100.00"
