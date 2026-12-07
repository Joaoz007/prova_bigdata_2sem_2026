# API de Consulta — MercadoFacil

## 1. Objetivo

A API disponibiliza os resultados do processamento de Big Data da MercadoFacil por meio de um serviço HTTP local. Ela permite consultar o faturamento por categoria, o ranking de categorias e o resumo consolidado do pipeline.

A API funciona em modo somente leitura. Os arquivos são carregados na inicialização e permanecem disponíveis para consulta durante a execução do serviço.

## 2. Requisitos

- Python 3.10 ou superior.
- Arquivos `revenue_by_category.csv`, `top_categories.csv`, `dashboard_dataset.csv` e `pipeline_summary.json` no diretório de entrada.

## 3. Como iniciar

Na raiz do projeto:

```bash
./run.sh api --input saida
```

A porta padrão é `8000`. Para utilizar outra porta:

```bash
./run.sh api --input saida --port 8080
```

O serviço escuta em `0.0.0.0` e permanece em primeiro plano até receber `CTRL+C`.

## 4. Endpoints

Todas as respostas são JSON codificado em UTF-8, com chaves ordenadas.

### GET /health

Verifica se a API está disponível.

Resposta HTTP 200:

```json
{"status": "ok"}
```

### GET /receita-por-categoria

Retorna o faturamento de todas as categorias, em ordem alfabética.

Resposta HTTP 200:

```json
[
  {"category": "eletronicos", "revenue": "679.58"},
  {"category": "livros", "revenue": "885.52"},
  {"category": "moda", "revenue": "251.16"}
]
```

### GET /receita-por-categoria/{categoria}

Retorna o faturamento de uma categoria específica.

Exemplo:

```http
GET /receita-por-categoria/livros
```

Resposta HTTP 200:

```json
{"category": "livros", "revenue": "885.52"}
```

Se a categoria não existir, retorna HTTP 404:

```json
{"erro": "Categoria não encontrada"}
```

### GET /top-categorias

Retorna o conteúdo de `dashboard_dataset.csv`, ordenado pelo campo `rank`.

Resposta HTTP 200:

```json
[
  {"category": "livros", "pct_share": "48.76", "rank": 1, "revenue": "885.52"},
  {"category": "eletronicos", "pct_share": "37.42", "rank": 2, "revenue": "679.58"},
  {"category": "moda", "pct_share": "13.83", "rank": 3, "revenue": "251.16"}
]
```

### GET /resumo

Retorna o conteúdo consolidado de `pipeline_summary.json`, incluindo contagem de eventos, produtos por categoria, usuários com receita, ranking, categoria líder, acurácia do modelo e distribuição de sentimentos.

Resposta HTTP 200: objeto JSON com as sete chaves do resumo do pipeline.

## 5. Tratamento de erros

| Situação | Status HTTP | Resposta |
|---|---:|---|
| Caminho inexistente | 404 | `{"erro": "Caminho não encontrado"}` |
| Categoria inexistente | 404 | `{"erro": "Categoria não encontrada"}` |
| Método não permitido | 405 | `{"erro": "Método não permitido"}` |

Se um dos quatro arquivos obrigatórios não existir na inicialização, a API informa o arquivo ausente e não inicia o serviço.

## 6. Exemplos de chamada

Com `curl`, em outro terminal:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/receita-por-categoria
curl http://localhost:8000/receita-por-categoria/livros
curl http://localhost:8000/top-categorias
curl http://localhost:8000/resumo
```

Para consultar uma categoria com espaço no nome, codifique o espaço na URL, por exemplo `%20`.

## 7. Concorrência e implementação

A API utiliza `ThreadingHTTPServer`, da biblioteca padrão `http.server`. Esse servidor atende requisições de clientes em threads, permitindo consultas concorrentes.

A implementação utiliza apenas a biblioteca padrão do Python, sem depender de serviços externos, rede ou credenciais AWS. Os dados são carregados na inicialização e não são alterados pelas requisições.