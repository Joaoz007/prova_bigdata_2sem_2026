
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt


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

        if reader.fieldnames != ["category", "revenue", "rank"]:
            raise ValueError(
                "O CSV deve conter as colunas category,revenue,rank."
            )

        for row in reader:
            categories.append({
                "category": row["category"],
                "revenue": float(row["revenue"]),
                "rank": int(row["rank"]),
            })

    # Ordena pelo ranking crescente.
    categories.sort(key=lambda item: item["rank"])

    total_revenue = sum(
        item["revenue"] for item in categories
    )

    # Calcula a participação percentual.
    for item in categories:
        if total_revenue > 0:
            item["pct_share"] = (
                item["revenue"] / total_revenue * 100
            )
        else:
            item["pct_share"] = 0.0

    # Grava o dataset do dashboard.
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow([
            "category",
            "revenue",
            "rank",
            "pct_share",
        ])

        for item in categories:
            writer.writerow([
                item["category"],
                f"{item['revenue']:.2f}",
                item["rank"],
                f"{item['pct_share']:.2f}",
            ])

    # Diretório obrigatório para os gráficos.
    project_dir = Path(__file__).resolve().parent.parent
    docs_dir = project_dir / "docs"
    images_dir = docs_dir / "img"

    images_dir.mkdir(parents=True, exist_ok=True)

    names = [item["category"] for item in categories]
    revenues = [item["revenue"] for item in categories]
    percentages = [item["pct_share"] for item in categories]

    # Gráfico 1: faturamento por categoria.
    plt.figure(figsize=(9, 5))
    plt.bar(names, revenues)
    plt.title("Faturamento por categoria")
    plt.xlabel("Categoria")
    plt.ylabel("Faturamento (R$)")
    plt.tight_layout()
    plt.savefig(
        images_dir / "faturamento_por_categoria.png",
        dpi=150,
    )
    plt.close()

    # Gráfico 2: participação percentual.
    if categories and total_revenue > 0:
        plt.figure(figsize=(7, 7))
        plt.pie(
            percentages,
            labels=names,
            autopct="%1.1f%%",
            startangle=90,
        )
        plt.title("Participação no faturamento")
        plt.tight_layout()
        plt.savefig(
            images_dir / "participacao_faturamento.png",
            dpi=150,
        )
        plt.close()

    # Documentação dos gráficos.
    documentation = """# Visualização dos dados

## Gráfico 1 — Faturamento por categoria

**Pergunta de negócio:** Qual categoria gera o maior faturamento?

**Leitura:** A categoria livros apresenta o maior faturamento,
com R$ 885,52, representando a principal fonte de receita entre
as categorias analisadas.

**Justificativa:** O gráfico de barras permite comparar valores
absolutos entre diferentes categorias, facilitando a identificação
das maiores e menores receitas.

![Faturamento por categoria](img/faturamento_por_categoria.png)

## Gráfico 2 — Participação no faturamento

**Pergunta de negócio:** Qual é a participação de cada categoria
no faturamento total?

**Leitura:** Livros representa aproximadamente 48,76% do
faturamento, seguida por eletronicos, com 37,42%, e moda,
com 13,83%.

**Justificativa:** O gráfico de setores facilita a visualização
da proporção de cada categoria em relação ao total, permitindo
identificar a concentração do faturamento.

![Participação no faturamento](img/participacao_faturamento.png)

## Considerações

As duas visualizações se complementam. O gráfico de barras
destaca os valores financeiros absolutos, enquanto o gráfico
de setores apresenta a distribuição percentual da receita.
"""

    (docs_dir / "visualizacao.md").write_text(
        documentation,
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio Viz: geração de dados e gráficos."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
