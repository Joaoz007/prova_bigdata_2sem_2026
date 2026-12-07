
import argparse
import csv
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


def load_csv(path):
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def load_data(input_dir):
    directory = Path(input_dir)

    required_files = [
        "revenue_by_category.csv",
        "top_categories.csv",
        "dashboard_dataset.csv",
        "pipeline_summary.json",
    ]

    for filename in required_files:
        path = directory / filename
        if not path.is_file():
            raise FileNotFoundError(
                f"Arquivo obrigatório não encontrado: {filename}"
            )

    revenue_rows = load_csv(directory / "revenue_by_category.csv")
    top_rows = load_csv(directory / "top_categories.csv")
    dashboard_rows = load_csv(directory / "dashboard_dataset.csv")

    with (directory / "pipeline_summary.json").open(
        "r", encoding="utf-8"
    ) as file:
        summary = json.load(file)

    revenue = [
        {
            "category": row["category"],
            "revenue": f"{Decimal(row['revenue']):.2f}",
        }
        for row in revenue_rows
    ]

    revenue.sort(key=lambda row: row["category"])

    top_categories = [
        {
            "category": row["category"],
            "revenue": f"{Decimal(row['revenue']):.2f}",
            "rank": int(row["rank"]),
        }
        for row in top_rows
    ]

    top_categories.sort(key=lambda row: row["rank"])

    dashboard = [
        {
            "category": row["category"],
            "revenue": f"{Decimal(row['revenue']):.2f}",
            "rank": int(row["rank"]),
            "pct_share": f"{Decimal(row['pct_share']):.2f}",
        }
        for row in dashboard_rows
    ]

    dashboard.sort(key=lambda row: row["rank"])

    return {
        "revenue": revenue,
        "top_categories": top_categories,
        "dashboard": dashboard,
        "summary": summary,
    }


class APIHandler(BaseHTTPRequestHandler):
    data = {}

    def send_json(self, status, payload):
        body = json.dumps(
            payload,
            ensure_ascii=False,
            sort_keys=True,
        ).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path

        if path == "/health":
            self.send_json(200, {"status": "ok"})
            return

        if path == "/receita-por-categoria":
            self.send_json(200, self.data["revenue"])
            return

        if path.startswith("/receita-por-categoria/"):
            category = unquote(
                path[len("/receita-por-categoria/"):]
            )

            if not category or "/" in category:
                self.send_json(404, {"erro": "Categoria não encontrada"})
                return

            result = next(
                (
                    row for row in self.data["revenue"]
                    if row["category"] == category
                ),
                None,
            )

            if result is None:
                self.send_json(404, {"erro": "Categoria não encontrada"})
                return

            self.send_json(200, result)
            return

        if path == "/top-categorias":
            self.send_json(200, self.data["dashboard"])
            return

        if path == "/resumo":
            self.send_json(200, self.data["summary"])
            return

        self.send_json(404, {"erro": "Caminho não encontrado"})

    def method_not_allowed(self):
        self.send_json(405, {"erro": "Método não permitido"})

    def do_POST(self):
        self.method_not_allowed()

    def do_PUT(self):
        self.method_not_allowed()

    def do_PATCH(self):
        self.method_not_allowed()

    def do_DELETE(self):
        self.method_not_allowed()

    def do_OPTIONS(self):
        self.method_not_allowed()

    def do_HEAD(self):
        self.method_not_allowed()

    def send_error(self, code, message=None, explain=None):
        if code == 501:
            self.send_json(405, {"erro": "Método não permitido"})
            return

        if code == 404:
            self.send_json(404, {"erro": "Caminho não encontrado"})
            return

        self.send_json(code, {"erro": message or "Erro na requisição"})

    def log_message(self, format, *args):
        print(f"[API] {self.address_string()} - {format % args}")


def run(input_path, port=8000):
    data = load_data(input_path)
    APIHandler.data = data

    server = ThreadingHTTPServer(
        ("0.0.0.0", port),
        APIHandler,
    )

    print(f"API disponível em http://0.0.0.0:{port}")
    print("Endpoints disponíveis:")
    print("GET /health")
    print("GET /receita-por-categoria")
    print("GET /receita-por-categoria/{categoria}")
    print("GET /top-categorias")
    print("GET /resumo")
    print("Pressione CTRL+C para encerrar.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando API...")
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="API local de consulta da MercadoFacil"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        parser.error("A porta deve estar entre 1 e 65535.")

    run(args.input, args.port)
