
#!/usr/bin/env bash

set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CALLER_DIR="$PWD"
SRC_DIR="$ROOT_DIR/src"

absolute_path() {
    if [[ "$1" = /* ]]; then
        printf '%s\n' "$1"
    else
        printf '%s/%s\n' "$CALLER_DIR" "$1"
    fi
}

usage() {
    echo "Uso:"
    echo "  ./run.sh <estagio> --input <caminho> --output <caminho>"
    echo "  ./run.sh api --input <diretorio> [--port <porta>]"
    exit 2
}

if [[ $# -lt 1 ]]; then
    usage
fi

STAGE="$1"
shift

case "$STAGE" in
    wordcount|stream|nosql|rdd|sql|ml|nlp|dw|viz|pipeline)
        MODULE="$SRC_DIR/$STAGE.py"
        ;;
    api)
        MODULE="$SRC_DIR/api.py"
        ;;
    *)
        echo "Erro: estágio desconhecido: $STAGE" >&2
        exit 2
        ;;
esac

if [[ ! -f "$MODULE" ]]; then
    echo "Erro: módulo não encontrado: $MODULE" >&2
    exit 1
fi

if [[ "$STAGE" == "api" ]]; then
    INPUT=""
    PORT="8000"

    while [[ $# -gt 0 ]]; do
        case "$1" in
            --input)
                [[ $# -ge 2 ]] || usage
                INPUT="$2"
                shift 2
                ;;
            --port)
                [[ $# -ge 2 ]] || usage
                PORT="$2"
                shift 2
                ;;
            *)
                echo "Erro: argumento desconhecido: $1" >&2
                usage
                ;;
        esac
    done

    [[ -n "$INPUT" ]] || usage

    INPUT="$(absolute_path "$INPUT")"

    if [[ ! -d "$INPUT" ]]; then
        echo "Erro: diretório de entrada não encontrado: $INPUT" >&2
        exit 1
    fi

    if ! [[ "$PORT" =~ ^[0-9]+$ ]] || (( PORT < 1 || PORT > 65535 )); then
        echo "Erro: porta inválida: $PORT" >&2
        exit 2
    fi

    cd "$ROOT_DIR"
    exec python "$MODULE" --input "$INPUT" --port "$PORT"
fi

INPUT=""
OUTPUT=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --input)
            [[ $# -ge 2 ]] || usage
            INPUT="$2"
            shift 2
            ;;
        --output)
            [[ $# -ge 2 ]] || usage
            OUTPUT="$2"
            shift 2
            ;;
        *)
            echo "Erro: argumento desconhecido: $1" >&2
            usage
            ;;
    esac
done

[[ -n "$INPUT" && -n "$OUTPUT" ]] || usage

INPUT="$(absolute_path "$INPUT")"
OUTPUT="$(absolute_path "$OUTPUT")"

if [[ ! -e "$INPUT" ]]; then
    echo "Erro: entrada não encontrada: $INPUT" >&2
    exit 1
fi

cd "$ROOT_DIR"

exec python "$MODULE" --input "$INPUT" --output "$OUTPUT"
