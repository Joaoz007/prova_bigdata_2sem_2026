from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


OUTPUT = Path(__file__).with_name("arquitetura.png")


def add_box(ax, x, y, width, height, title, detail, facecolor):
    box = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.03,rounding_size=0.12",
        linewidth=1.4,
        edgecolor="#536273",
        facecolor=facecolor,
    )
    ax.add_patch(box)
    ax.text(
        x + width / 2,
        y + height * 0.66,
        title,
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
        color="#243447",
    )
    ax.text(
        x + width / 2,
        y + height * 0.32,
        detail,
        ha="center",
        va="center",
        fontsize=8,
        color="#34495e",
        wrap=True,
    )


def add_arrow(ax, start, end, color="#64748b"):
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=14,
        linewidth=1.5,
        color=color,
    )
    ax.add_patch(arrow)


def main():
    fig, ax = plt.subplots(figsize=(15, 8))
    fig.patch.set_facecolor("#f8fafc")
    ax.set_facecolor("#f8fafc")
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 8)
    ax.axis("off")

    ax.text(
        7.5, 7.55,
        "Arquitetura do MercadoFacil",
        ha="center", va="center",
        fontsize=19, fontweight="bold", color="#1e293b",
    )

    ax.text(
        0.5, 6.75,
        "IMPLEMENTAÇÃO LOCAL — DESENVOLVIDA",
        fontsize=11, fontweight="bold", color="#166534",
    )

    local_y = 5.25
    box_w = 2.35
    box_h = 1.05
    xs = [0.5, 3.35, 6.2, 9.05, 11.9]

    local_boxes = [
        ("Dados de entrada", "JSONL • JSON\nParquet • TXT", "#dbeafe"),
        ("Execução", "run.sh\nPython + PySpark", "#e0e7ff"),
        ("Processamento", "9 estágios\nRDD • Stream • SQL", "#dcfce7"),
        ("Resultados", "CSV • JSON\nParquet • Gráficos", "#fef3c7"),
        ("Consumo", "API HTTP\nIndicadores e resumo", "#fce7f3"),
    ]

    for x, (title, detail, color) in zip(xs, local_boxes):
        add_box(ax, x, local_y, box_w, box_h, title, detail, color)

    for i in range(len(xs) - 1):
        add_arrow(ax, (xs[i] + box_w + 0.05, local_y + box_h / 2),
                  (xs[i + 1] - 0.05, local_y + box_h / 2))

    ax.text(
        0.5, 4.35,
        "Evolução planejada — arquitetura em nuvem (não provisionada)",
        fontsize=11, fontweight="bold", color="#92400e",
    )

    cloud_y = 2.65
    cloud_xs = [0.8, 4.3, 7.8, 11.3]
    cloud_w = 2.8
    cloud_h = 1.15

    cloud_boxes = [
        ("Amazon S3 — Raw", "Dados originais\nCamada de entrada", "#dbeafe"),
        ("AWS Glue — Silver", "Validação, tipagem\nTratamento e Parquet", "#dcfce7"),
        ("AWS Glue — Gold", "Agregações e tabelas\nanalíticas", "#fef3c7"),
        ("Amazon Athena", "Consultas SQL\nConsumo analítico", "#fce7f3"),
    ]

    for x, (title, detail, color) in zip(cloud_xs, cloud_boxes):
        add_box(ax, x, cloud_y, cloud_w, cloud_h, title, detail, color)

    for i in range(len(cloud_xs) - 1):
        add_arrow(
            ax,
            (cloud_xs[i] + cloud_w + 0.05, cloud_y + cloud_h / 2),
            (cloud_xs[i + 1] - 0.05, cloud_y + cloud_h / 2),
            color="#b45309",
        )

    ax.text(
        7.5, 1.65,
        "Separação entre dados brutos, dados tratados e dados analíticos",
        ha="center", va="center", fontsize=9, color="#475569",
    )
    ax.text(
        7.5, 0.85,
        "A camada local está implementada e testada. A camada AWS representa a evolução planejada.",
        ha="center", va="center", fontsize=9, color="#475569",
    )

    fig.savefig(OUTPUT, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Diagrama gerado: {OUTPUT}")


if __name__ == "__main__":
    main()
