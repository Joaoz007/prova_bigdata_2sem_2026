
import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


FEATURE_COLUMNS = [
    "price",
    "price_ratio",
    "user_bucket",
]

TARGET_COLUMN = "converteu"


def run(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.is_file():
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {input_file}"
        )

    # Leitura dos dados Parquet.
    dataframe = pd.read_parquet(input_file)

    # Verifica se todas as colunas necessárias existem.
    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]
    missing_columns = [
        column for column in required_columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colunas ausentes no arquivo: {missing_columns}"
        )

    # Seleção das variáveis na ordem exigida.
    X = dataframe[FEATURE_COLUMNS]
    y = dataframe[TARGET_COLUMN]

    # Separação entre treino e teste.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.3,
        random_state=42,
        shuffle=True,
    )

    # Treinamento da árvore de decisão.
    model = DecisionTreeClassifier(random_state=42)
    model.fit(X_train, y_train)

    # Predição e cálculo da acurácia.
    predictions = model.predict(X_test)
    accuracy = round(float(accuracy_score(y_test, predictions)), 4)

    # Gravação do resultado em JSON.
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            {"accuracy": accuracy},
            file,
            ensure_ascii=False,
            indent=2,
        )
        file.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estágio ML usando árvore de decisão."
    )
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()
    run(args.input, args.output)
