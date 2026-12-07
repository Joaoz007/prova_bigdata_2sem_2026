# Fundamentos de Big Data — MercadoFacil

## 1. Caracterização do problema como Big Data

A MercadoFacil reúne dados de navegação, interação com produtos, compras,
catálogo e avaliações de clientes. A análise integrada dessas informações
permite compreender o comportamento dos consumidores, acompanhar o desempenho
comercial e apoiar decisões de negócio.

O problema apresenta características associadas aos cinco Vs de Big Data:
volume, velocidade, variedade, veracidade e valor. A amostra utilizada neste
projeto é pequena, mas permite demonstrar a estrutura e as características
dos dados que podem crescer significativamente com a operação da plataforma.

### 1.1 Volume

A amostra contém:

| Fonte | Registros | Tamanho |
|---|---:|---:|
| Eventos (`events.jsonl`) | 60 | 7.730 bytes |
| Produtos (`products.json`) | 10 | 1.416 bytes |
| Avaliações (`reviews.jsonl`) | 15 | 1.772 bytes |
| Eventos em Parquet | 60 | 5.798 bytes |
| Produtos em Parquet | 10 | 4.068 bytes |
| Features em Parquet | Conforme arquivo | 6.009 bytes |

O arquivo de eventos possui 7.730 bytes e representa uma amostra reduzida.
Em uma operação real, cada navegação, visualização, adição ao carrinho e compra
pode gerar novos registros. O crescimento contínuo do histórico pode resultar
em milhões ou bilhões de eventos.

Portanto, o volume é uma característica relevante principalmente pela
perspectiva de crescimento e retenção histórica, e não porque a amostra atual
já seja grande.

### 1.2 Velocidade

Os 60 eventos da amostra estão distribuídos em um intervalo de aproximadamente
uma hora, entre 00:00 e 00:59 de 01/01/2024.

A distribuição por tipo é:

| Tipo de evento | Quantidade |
|---|---:|
| view | 40 |
| add_to_cart | 14 |
| purchase | 6 |
| **Total** | **60** |

Isso representa uma média aproximada de um evento por minuto na amostra.
Em produção, diferentes usuários podem gerar eventos simultaneamente, exigindo
a capacidade de receber, processar e disponibilizar informações continuamente.

A velocidade é importante para identificar tendências de navegação, acompanhar
o volume de compras e detectar mudanças no comportamento dos consumidores.

### 1.3 Variedade

O projeto trabalha com diferentes estruturas e formatos:

- **JSONL:** eventos e avaliações, organizados em registros independentes por
  linha.
- **JSON:** catálogo de produtos estruturado como uma lista de objetos.
- **Parquet:** dados tabulares e colunarizados para processamento analítico.
- **CSV:** resultados de agregações, métricas e relatórios.
- **Texto livre:** conteúdo das avaliações dos clientes.

Os eventos possuem seis campos: `event_id`, `event_type`, `price`,
`product_id`, `ts` e `user_id`.

O catálogo possui cinco campos: `product_id`, `category`, `brand`, `price` e
`title`.

As avaliações possuem quatro campos: `product_id`, `rating`, `review_id` e
`text`.

Essa combinação exige técnicas capazes de trabalhar com dados estruturados,
semiestruturados e textuais.

### 1.4 Veracidade

A qualidade dos dados influencia diretamente a confiabilidade dos resultados.
O projeto considera validações como:

- Verificar a presença dos campos obrigatórios.
- Converter identificadores e valores numéricos para os tipos esperados.
- Rejeitar registros com estrutura inválida.
- Verificar valores de preço e tipos de eventos permitidos.
- Identificar registros duplicados por identificador de evento.
- Tratar valores ausentes ou inconsistentes.
- Validar as relações entre eventos e produtos.

Em uma implantação de maior escala, registros inválidos devem ser separados
em uma área de quarentena, acompanhados do motivo da rejeição. Dessa forma,
eles não contaminam as tabelas analíticas e podem ser investigados
posteriormente.

### 1.5 Valor

O valor está na transformação dos dados em informações úteis para a operação.
Entre os resultados produzidos pelo projeto estão:

- Contagem de eventos por tipo.
- Receita agrupada por usuário.
- Receita agrupada por categoria.
- Identificação das categorias com maior faturamento.
- Métricas de classificação de conversão.
- Classificação de sentimento das avaliações.
- Conjunto de dados preparado para visualização.

Na amostra, por exemplo, a categoria `livros` apresenta o maior faturamento,
com R$ 885,52, seguida por `eletronicos`, com R$ 679,58, e `moda`, com
R$ 251,16.

Essas informações podem apoiar decisões sobre campanhas, organização do
catálogo, comportamento de compra e prioridades comerciais.

## 2. Estratégia de escalabilidade

A estratégia adotada é baseada em processamento distribuído com Apache Spark,
armazenamento em formatos adequados ao tipo de processamento e separação dos
dados em etapas.

O projeto utiliza:

- **PySpark RDD:** processamento distribuído de texto e agregações de baixo
  nível.
- **Spark Structured Streaming:** consumo de eventos como fluxo.
- **Spark SQL e DataFrames:** junção e agregação de dados estruturados.
- **Parquet:** armazenamento colunar para dados analíticos.
- **Python:** validações, integração das etapas, API e geração de resultados.

### 2.1 Arquitetura proposta para crescimento

Em um cenário de produção, a arquitetura pode evoluir para:

1. Recepção dos eventos por uma plataforma de mensageria, como Apache Kafka.
2. Armazenamento dos dados originais em uma camada Raw.
3. Processamento distribuído com Apache Spark.
4. Validação, tipagem, deduplicação e tratamento de registros inválidos na
   camada Silver.
5. Agregações e tabelas analíticas na camada Gold.
6. Consulta dos dados por ferramentas de análise e visualização.

A separação em camadas permite preservar os dados originais, rastrear
transformações e reconstruir resultados quando regras de negócio forem
alteradas.

### 2.2 Escalabilidade horizontal

Para volumes pequenos, o processamento local é suficiente e reduz custos
operacionais. Conforme o volume aumenta, a execução pode ser distribuída em
múltiplos nós, permitindo dividir os dados e o trabalho entre diferentes
máquinas.

A escalabilidade horizontal é adequada porque o processamento de eventos,
contagens e agregações pode ser particionado. O aumento de recursos permite
tratar mais dados em paralelo, desde que a distribuição das tarefas e dos
dados seja planejada corretamente.

A estratégia também deve considerar:

- Particionamento por data e, quando adequado, por outras dimensões.
- Formato Parquet para consultas analíticas.
- Controle de arquivos pequenos para evitar excesso de metadados.
- Processamento incremental sempre que possível.
- Monitoramento de memória, CPU, armazenamento e duração das tarefas.
- Reprocessamento seguro e idempotência das etapas.

### 2.3 Trade-offs

| Estratégia | Vantagens | Desvantagens |
|---|---|---|
| Processamento local | Simples, barato e fácil de desenvolver | Limitado pelos recursos de uma máquina |
| Processamento distribuído | Permite escalar horizontalmente | Maior complexidade e custo operacional |
| JSONL | Fácil de gerar e consumir sequencialmente | Menos eficiente para consultas analíticas |
| Parquet | Compressão e leitura seletiva de colunas | Exige definição de esquema e conversão |
| Kafka ou ferramenta equivalente | Recepção contínua e desacoplamento | Exige infraestrutura e monitoramento |

A decisão é começar com execução local para desenvolvimento e testes e
adotar processamento distribuído e armazenamento em camadas quando o volume
e a frequência de processamento justificarem a complexidade adicional.

## 3. Riscos éticos e de privacidade

Os dados de navegação e compra podem revelar hábitos, preferências e padrões
de consumo dos usuários. Mesmo quando não contêm diretamente nome ou e-mail,
identificadores persistentes podem permitir associação com uma pessoa.

A principal referência legal é a **Lei Geral de Proteção de Dados Pessoais
(LGPD — Lei nº 13.709/2018)**, que regula o tratamento de dados pessoais no
Brasil.

### 3.1 Dados que exigem cuidado

- `user_id`: identificador que pode permitir relacionar diferentes atividades
  ao mesmo consumidor.
- `event_id`: identificador dos registros, importante para rastreabilidade.
- `ts`: marca temporal que pode revelar horários e padrões de comportamento.
- `product_id`: associado ao histórico de navegação e compras, pode revelar
  interesses e preferências.
- `review_id` e `text`: avaliações podem conter informações pessoais
  voluntariamente inseridas pelo consumidor.
- `rating`: opinião do consumidor sobre um produto ou serviço.

O texto livre das avaliações merece atenção especial, pois o usuário pode
inserir informações pessoais que não eram necessárias para a finalidade da
avaliação.

### 3.2 Medidas de proteção

As medidas recomendadas são:

1. **Finalidade:** utilizar os dados somente para objetivos legítimos,
   específicos e informados aos titulares.
2. **Minimização:** coletar e manter apenas os dados necessários para cada
   finalidade.
3. **Pseudonimização:** substituir identificadores diretos por códigos
   controlados, mantendo separadamente qualquer informação de associação.
4. **Controle de acesso:** permitir acesso somente a pessoas autorizadas,
   conforme suas funções.
5. **Criptografia:** proteger dados durante a transmissão e, quando aplicável,
   durante o armazenamento.
6. **Retenção:** definir prazos de armazenamento e descarte seguro.
7. **Auditoria:** registrar acessos e operações relevantes sobre os dados.
8. **Qualidade e segurança:** validar entradas e proteger a API contra acesso
   não autorizado.
9. **Transparência:** informar aos titulares as finalidades e condições do
   tratamento.
10. **Avaliação de risco:** revisar periodicamente os riscos de reidentificação
    e exposição de informações pessoais.

As decisões de tratamento devem observar os princípios da LGPD, especialmente
finalidade, adequação, necessidade, transparência, segurança, prevenção e
responsabilização.

A base legal para cada operação deve ser definida pelo controlador conforme
a finalidade concreta do tratamento. O uso de dados para análise não elimina
a necessidade de identificar uma hipótese legal aplicável.

## 4. HDFS — dimensionamento de armazenamento

Para estimar o armazenamento distribuído, considera-se um cenário hipotético
em que o arquivo de eventos da MercadoFacil alcance **1 TB**, utilizando
blocos HDFS de **128 MiB** e fator de replicação **3**.

O cálculo utiliza unidades binárias para os blocos:

- 1 TB decimal = 1.000.000.000.000 bytes.
- 1 MiB = 1.048.576 bytes.
- Tamanho do bloco = 128 MiB = 134.217.728 bytes.
- Fator de replicação = 3.

### 4.1 Quantidade de blocos

A quantidade de blocos é calculada dividindo o tamanho lógico dos dados pelo
tamanho de cada bloco e arredondando para cima:

```text
Quantidade de blocos = teto(1.000.000.000.000 / 134.217.728)

Quantidade de blocos = teto(7.450,58)

Quantidade de blocos = 7.451 blocos
```

### 4.2 Espaço bruto com replicação

O HDFS mantém três cópias de cada bloco, conforme o fator de replicação
considerado:

```text
Espaço bruto = tamanho lógico × fator de replicação

Espaço bruto = 1 TB × 3

Espaço bruto = 3 TB
```

Considerando a alocação de blocos completos, o espaço reservado será:

```text
Espaço alocado = 7.451 × 128 MiB × 3

Espaço alocado = 2.998.004.121.600 bytes

Espaço alocado ≈ 2,998 TB
```

A diferença entre 3 TB e aproximadamente 2,998 TB ocorre porque o último
bloco não precisa estar completamente preenchido. O valor de 3 TB representa
a estimativa simplificada baseada no tamanho lógico dos dados multiplicado
pelo fator de replicação.

### 4.3 Função dos parâmetros

**Bloco de 128 MiB:** divide arquivos grandes em unidades menores que podem
ser distribuídas entre os nós do cluster. Isso permite processamento paralelo
e distribuição do armazenamento.

**Fator de replicação 3:** mantém três cópias de cada bloco em diferentes
nós, aumentando a tolerância a falhas. Se um nó ficar indisponível, outras
cópias podem continuar disponíveis.

A replicação aumenta a disponibilidade e a resiliência, mas também eleva o
consumo de armazenamento. O cálculo não inclui metadados, espaço reservado
para operação, compressão ou outras sobrecargas do cluster.

### 4.4 Considerações finais

O dimensionamento demonstra que armazenar 1 TB de eventos com replicação
3 exige aproximadamente 3 TB de capacidade bruta, além dos recursos
necessários para processamento e operação do cluster.

A amostra deste projeto possui apenas 7.730 bytes de eventos. Portanto,
o cenário de 1 TB é uma projeção para crescimento futuro, e não o volume
atualmente processado.
