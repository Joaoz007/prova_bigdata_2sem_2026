import csv

from src.viz import run


def read_csv(path):
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_calcula_participacao_percentual(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue,rank\n"
        "livros,60,1\n"
        "moda,40,2\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert rows[0]["pct_share"] == "60.00"
    assert rows[1]["pct_share"] == "40.00"


def test_ordena_por_rank_crescente(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue,rank\n"
        "moda,40,3\n"
        "livros,60,1\n"
        "eletronicos,50,2\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert [row["category"] for row in rows] == [
        "livros", "eletronicos", "moda"
    ]


def test_formata_valores_com_duas_casas(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue,rank\n"
        "livros,60,1\n"
        "moda,40,2\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert rows[0]["revenue"] == "60.00"
    assert rows[1]["revenue"] == "40.00"
    assert rows[0]["pct_share"] == "60.00"


def test_total_zero_resulta_em_participacao_zero(tmp_path):
    input_file = tmp_path / "entrada.csv"
    output_file = tmp_path / "saida.csv"

    input_file.write_text(
        "category,revenue,rank\n"
        "livros,0,1\n"
        "moda,0,2\n",
        encoding="utf-8",
    )

    run(str(input_file), str(output_file))

    rows = read_csv(output_file)

    assert [row["pct_share"] for row in rows] == ["0.00", "0.00"]
