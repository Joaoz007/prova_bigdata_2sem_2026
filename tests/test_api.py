
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from src.api import APIHandler, load_data


@pytest.fixture
def api_server(tmp_path):
    # Cria os arquivos de entrada necessários para a API.
    (tmp_path / "revenue_by_category.csv").write_text(
        "category,revenue\n"
        "eletronicos,679.58\n"
        "livros,885.52\n"
        "moda,251.16\n",
        encoding="utf-8",
    )

    (tmp_path / "top_categories.csv").write_text(
        "category,revenue,rank\n"
        "livros,885.52,1\n"
        "eletronicos,679.58,2\n"
        "moda,251.16,3\n",
        encoding="utf-8",
    )

    (tmp_path / "dashboard_dataset.csv").write_text(
        "category,revenue,rank,pct_share\n"
        "livros,885.52,1,48.76\n"
        "eletronicos,679.58,2,37.42\n"
        "moda,251.16,3,13.83\n",
        encoding="utf-8",
    )

    summary = {
        "categorias_ranqueadas": ["livros", "eletronicos", "moda"],
        "event_counts": {
            "add_to_cart": 14,
            "purchase": 6,
            "view": 40,
        },
        "ml_accuracy": 0.9444444444444444,
        "products_por_categoria": {
            "eletronicos": 4,
            "livros": 3,
            "moda": 3,
        },
        "sentiment_counts": {
            "neg": 10,
            "neu": 3,
            "pos": 2,
        },
        "top_category": "livros",
        "usuarios_com_receita": 6,
    }

    (tmp_path / "pipeline_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False),
        encoding="utf-8",
    )

    APIHandler.data = load_data(tmp_path)

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        APIHandler,
    )

    thread = threading.Thread(
        target=server.serve_forever,
        daemon=True,
    )
    thread.start()

    host, port = server.server_address
    base_url = f"http://{host}:{port}"

    yield base_url

    server.shutdown()
    server.server_close()
    thread.join(timeout=2)


def request_json(url, method="GET"):
    request = Request(url, method=method)

    try:
        with urlopen(request, timeout=5) as response:
            return response.status, json.loads(
                response.read().decode("utf-8")
            )
    except HTTPError as error:
        return error.code, json.loads(
            error.read().decode("utf-8")
        )


def test_health(api_server):
    status, body = request_json(f"{api_server}/health")

    assert status == 200
    assert body == {"status": "ok"}


def test_receita_por_categoria(api_server):
    status, body = request_json(
        f"{api_server}/receita-por-categoria"
    )

    assert status == 200
    assert len(body) == 3
    assert body[0]["category"] == "eletronicos"
    assert body[1]["category"] == "livros"
    assert body[2]["category"] == "moda"


def test_receita_categoria_especifica(api_server):
    status, body = request_json(
        f"{api_server}/receita-por-categoria/livros"
    )

    assert status == 200
    assert body == {
        "category": "livros",
        "revenue": "885.52",
    }


def test_categoria_inexistente(api_server):
    status, body = request_json(
        f"{api_server}/receita-por-categoria/inexistente"
    )

    assert status == 404
    assert body == {"erro": "Categoria não encontrada"}


def test_top_categorias(api_server):
    status, body = request_json(
        f"{api_server}/top-categorias"
    )

    assert status == 200
    assert body[0]["category"] == "livros"
    assert body[0]["rank"] == 1
    assert body[0]["pct_share"] == "48.76"


def test_resumo(api_server):
    status, body = request_json(f"{api_server}/resumo")

    assert status == 200
    assert body["top_category"] == "livros"
    assert body["usuarios_com_receita"] == 6


def test_metodo_nao_permitido(api_server):
    status, body = request_json(
        f"{api_server}/health",
        method="POST",
    )

    assert status == 405
    assert body == {"erro": "Método não permitido"}


def test_rota_inexistente(api_server):
    status, body = request_json(
        f"{api_server}/rota-inexistente"
    )

    assert status == 404
    assert body == {"erro": "Caminho não encontrado"}


def test_requisicoes_concorrentes(api_server):
    def make_request(_):
        return request_json(f"{api_server}/health")

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(make_request, range(20)))

    assert all(
        status == 200 and body == {"status": "ok"}
        for status, body in results
    )


def test_arquivo_obrigatorio_ausente(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path)
