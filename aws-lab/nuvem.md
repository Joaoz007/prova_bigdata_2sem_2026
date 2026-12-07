# Laboratório AWS — Mercado Fácil

## 1. Arquitetura

A solução utiliza Amazon S3, AWS Glue, Glue Data Catalog e Amazon Athena.

O fluxo de processamento segue estas etapas:

1. Os arquivos originais são armazenados na camada Raw do S3.
2. O AWS Glue Job processa os dados utilizando PySpark.
3. Os registros válidos são tipados e validados na camada Silver.
4. Os registros inválidos são separados na camada Quarantine, acompanhados de seus motivos.
5. A camada Gold contém tabelas agregadas para análise.
6. O Glue Crawler identifica as tabelas Gold e atualiza o Data Catalog.
7. O Athena consulta os dados catalogados utilizando SQL.

### Estrutura no S3

- `raw/`: arquivos originais preservados.
- `silver/`: produtos, eventos e avaliações validados.
- `quarantine/`: registros rejeitados.
- `gold/`: agregações analíticas.
- `scripts/`: código do Glue Job.
- `athena-results/`: resultados das consultas Athena.

### Tabelas Gold

- `revenue_by_category`: quantidade de compras e receita por categoria.
- `event_counts_by_type`: quantidade de eventos por tipo.
- `top_products`: produtos com maior volume de eventos.

## 2. Execução local

Na raiz do projeto, construir a imagem Docker:

```powershell
docker build -t mercadofacil-bigdata:local .
```

Executar o Glue Job localmente:

```powershell
docker run --rm --network none --hostname localhost `
    -v "${PWD}/aws-lab:/app/aws-lab" `
    mercadofacil-bigdata:local `
    python /app/aws-lab/job/glue_job.py `
    --input /app/data/amostra `
    --output /app/aws-lab/saida-glue-local
```

A execução local utiliza os arquivos de amostra e grava os resultados em `aws-lab/saida-glue-local`.

O processamento local foi validado com os seguintes resultados:

| Camada | Tabela | Registros |
|---|---|---:|
| Silver | products | 10 |
| Silver | events | 60 |
| Silver | reviews | 15 |
| Gold | revenue_by_category | 3 |
| Gold | event_counts_by_type | 3 |
| Gold | top_products | 5 |
| Quarantine | Total rejeitado | 0 |

## 3. Configuração da infraestrutura AWS

A infraestrutura é definida com Terraform, utilizando:

- Região: `us-east-1`.
- Role preexistente: `LabRole`.
- AWS Provider: versão `5.31.0`.
- AWS Cloud Control Provider: utilizado para criação do bucket S3.

O recurso `awscc_s3_bucket` foi adotado porque a criação do bucket pelo recurso nativo `aws_s3_bucket` foi bloqueada pelas restrições de Service Control Policy do AWS Academy Learner Lab.

O Terraform cria:

- Bucket S3 privado, com bloqueio de acesso público.
- Objeto contendo o script do Glue Job.
- Banco de dados no Glue Data Catalog.
- Glue Job utilizando Glue 4.0.
- Glue Crawler direcionado à camada Gold.

### Inicialização e validação

Executar na raiz do projeto:

```powershell
terraform -chdir=aws-lab/infra init
terraform -chdir=aws-lab/infra fmt -check
terraform -chdir=aws-lab/infra validate
terraform -chdir=aws-lab/infra plan
```

As variáveis são definidas localmente em `aws-lab/infra/terraform.tfvars`.

Exemplo de configuração:

```hcl
bucket_name   = "NOME_DO_BUCKET"
glue_role_arn = "ARN_DA_LABROLE"
```

O arquivo `terraform.tfvars`, as credenciais temporárias e os arquivos de estado do Terraform não devem ser versionados.

A role `LabRole` já existe no ambiente AWS Academy e não é criada pelo Terraform.

## 4. Envio dos arquivos Raw

Após a criação do bucket, enviar os arquivos originais utilizando o script:

```powershell
.\aws-lab\scripts\upload_raw.ps1 -BucketName "NOME_DO_BUCKET"
```

O script envia os seguintes arquivos:

- `products.json`
- `events.jsonl`
- `reviews.jsonl`

Os arquivos são armazenados no prefixo `raw/`.

A camada Raw deve permanecer preservada durante o processamento. O Job não deve apagar nem sobrescrever os arquivos originais.

## 5. Execução do Glue Job na AWS

Após provisionar a infraestrutura e enviar os arquivos Raw, executar o Glue Job:

```powershell
$jobRunId = aws glue start-job-run `
    --job-name mercadofacil-etl `
    --query JobRunId `
    --output text

aws glue get-job-run `
    --job-name mercadofacil-etl `
    --run-id $jobRunId
```

O estado esperado ao final do processamento é `SUCCEEDED`.

O Job processa os dados Raw e grava os resultados nas camadas Silver, Gold e Quarantine.

A execução utiliza dois workers do tipo `G.1X`, conforme a configuração do Terraform.

## 6. Glue Crawler e Data Catalog

Após a conclusão do Glue Job, executar o Crawler:

```powershell
aws glue start-crawler --name mercadofacil-gold-crawler
```

Consultar o estado:

```powershell
aws glue get-crawler `
    --name mercadofacil-gold-crawler `
    --query 'Crawler.State' `
    --output text
```

Quando o Crawler retornar para `READY`, consultar as tabelas catalogadas:

```powershell
aws glue get-tables `
    --database-name mercadofacil_db `
    --query 'TableList[].Name'
```

As tabelas esperadas são:

- `revenue_by_category`
- `event_counts_by_type`
- `top_products`

## 7. Consulta no Amazon Athena

O Athena utiliza o banco `mercadofacil_db`.

O local de armazenamento dos resultados das consultas é:

```text
s3://NOME_DO_BUCKET/athena-results/
```

Consulta SQL para verificar a receita por categoria:

```sql
SELECT category, purchase_count, revenue
FROM revenue_by_category
ORDER BY revenue DESC;
```

Na execução realizada com os dados de amostra, o resultado foi:

| Categoria | Compras | Receita |
|---|---:|---:|
| livros | 2 | 885,52 |
| eletronicos | 2 | 679,58 |
| moda | 2 | 251,16 |
| **Total** | **6** | **1.816,26** |

A consulta foi executada com sucesso no Athena.

## 8. Evidências da execução

As evidências da execução na AWS estão armazenadas em `aws-lab/evidencias/`.

Arquivos registrados:

- `identidade-aws.json`: identidade utilizada na AWS.
- `glue-job.json`: informações da execução do Glue Job.
- `glue-crawler.json`: estado do Crawler.
- `athena-execution.json`: informações da execução da consulta.
- `athena-resultados.json`: resultado da consulta.
- `data-execucao.txt`: data e horário do registro.

Esses arquivos documentam a execução realizada no AWS Academy Learner Lab.

Credenciais, tokens temporários e chaves de acesso não devem ser incluídos nas evidências ou no repositório.

## 9. Limpeza dos recursos AWS

Após salvar as evidências necessárias, os recursos podem ser removidos utilizando:

```powershell
.\aws-lab\scripts\destroy_aws.ps1 -BucketName "NOME_DO_BUCKET"
```

O script executa duas operações:

1. Remove os objetos armazenados no bucket S3.
2. Executa `terraform destroy` para remover a infraestrutura gerenciada pelo Terraform.

**Atenção:** essa operação é destrutiva. Todos os objetos do bucket serão removidos. Executar somente após confirmar que os resultados e as evidências importantes foram preservados.

## 10. Custos e dimensionamento

**Data de referência:** 07/12/2026.
**Região:** `us-east-1`.
**Moeda:** dólar americano (USD).

Os valores apresentados são estimativas de referência, não uma cobrança final. Os preços podem variar conforme região, volume, duração, solicitações e recursos adicionais.

### Premissas

- Volume de entrada estimado: 1 TB, considerando eventos, produtos, avaliações e features.
- Armazenamento inicial considerado: 1 TB no S3 Standard.
- Processamento com AWS Glue Spark.
- Configuração do projeto: 2 workers G.1X, equivalentes a 2 DPUs.
- Consultas SQL sob demanda no Athena.

O volume de 1 TB é uma premissa de dimensionamento, não o volume efetivamente processado no laboratório. O Job validado processa os arquivos de produtos, eventos e avaliações da amostra.

### Preços de referência utilizados

| Serviço | Preço utilizado |
|---|---:|
| AWS Glue ETL | US$ 0,44 por DPU-hora |
| Amazon Athena | US$ 5,00 por TB consultado |
| Amazon S3 Standard | US$ 0,023 por GB-mês |

Os valores devem ser conferidos na página oficial de preços ou na AWS Pricing Calculator antes de uma implantação real.

### Exemplos de estimativa

**Glue com 2 DPUs durante 2 horas:**

2 × 2 × US$ 0,44 = US$ 1,76.

**Glue com 20 DPUs durante 2 horas:**

20 × 2 × US$ 0,44 = US$ 17,60.

**Armazenamento de 1 TB decimal (1.000 GB) no S3 Standard:**

1.000 × US$ 0,023 = US$ 23,00 por mês.

**Athena consultando 100 GB:**

0,1 TB × US$ 5,00 = US$ 0,50.

**Athena consultando 1 TB:**

1 TB × US$ 5,00 = US$ 5,00.

Os cálculos não incluem requisições S3, CloudWatch, transferência de dados, impostos, armazenamento adicional das camadas Silver e Gold ou custos de outros serviços.

### Estratégias de otimização

- Utilizar Parquet e compressão para reduzir armazenamento e leitura.
- Evitar executar o Glue sem necessidade.
- Dimensionar os workers conforme o volume e o tempo de processamento.
- Consultar somente as colunas necessárias no Athena.
- Aplicar filtros e partições para reduzir os dados lidos.
- Remover os recursos de laboratório após os testes.

## 11. Organização física dos dados

Foram consideradas duas estratégias para armazenar os dados analíticos.

### Layout A — Parquet sem particionamento

Os arquivos são armazenados por tabela, sem divisão em diretórios de partição.

Exemplo:

```text
gold/events/
gold/products/
gold/revenue_by_category/
```

**Vantagem:** estrutura simples e menor complexidade de manutenção.

**Desvantagem:** consultas que selecionam períodos específicos podem precisar ler uma quantidade maior de dados.

### Layout B — Parquet particionado por data

Os dados são organizados por ano e mês.

Exemplo:

```text
gold/events/year=2026/month=12/
gold/events/year=2027/month=01/
```

**Vantagem:** consultas com filtros de período podem ler somente as partições necessárias.

**Desvantagem:** exige manutenção das partições e cuidado para evitar muitos arquivos pequenos.

### Comparação experimental

Para comparar os layouts, deve-se executar a mesma consulta no Athena sobre os dois conjuntos de dados.

Registrar:

- Layout utilizado.
- Consulta SQL.
- Quantidade de dados verificados.
- Tempo de execução.
- Resultado obtido.

A comparação deve utilizar o mesmo volume e os mesmos filtros. Não foram atribuídos ganhos de desempenho sem medição experimental.

## 12. Permissões IAM mínimas

A role `LabRole` utilizada no AWS Academy já existe e não é criada pelo Terraform.

Em um ambiente de produção, a política da role deve ser limitada às operações necessárias.

### Amazon S3

- `ListBucket` no bucket de dados.
- `GetObject` nos arquivos Raw e no script do Glue.
- `PutObject` nos prefixos Silver, Gold, Quarantine e Summary.
- `DeleteObject` somente nos prefixos de saída que precisam ser sobrescritos.

### AWS Glue

- Permissões para executar o Job.
- Leitura e atualização do Glue Data Catalog.
- Permissões necessárias para execução do Crawler.

### Amazon CloudWatch

- Criar grupos e streams de log quando necessário.
- Gravar logs e métricas da execução.

As permissões devem ser restritas aos recursos e prefixos utilizados. A permissão de exclusão não deve alcançar a camada Raw.

A política efetivamente disponível no Learner Lab pode ser mais ampla ou restrita que esse modelo. A configuração de laboratório não representa, necessariamente, uma política de produção.

## 13. Referências oficiais

- AWS Glue Pricing: https://aws.amazon.com/glue/pricing/
- Amazon Athena Pricing: https://aws.amazon.com/athena/pricing/
- Amazon S3 Pricing: https://aws.amazon.com/s3/pricing/
- AWS Pricing Calculator: https://calculator.aws/
