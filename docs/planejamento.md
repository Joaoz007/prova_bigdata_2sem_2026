# Planejamento do Projeto MercadoFacil

## 1. Problema de negócio

O MercadoFacil representa um cenário de comércio eletrônico que precisa transformar dados de navegação, compras, produtos e avaliações em informações úteis para a tomada de decisão.

Os dados estão distribuídos em diferentes formatos e exigem processamento, integração e análise. Sem um fluxo organizado, torna-se difícil acompanhar o comportamento dos usuários, identificar produtos e categorias relevantes, avaliar conversões e compreender a percepção dos clientes.

O projeto foi planejado para construir um fluxo de Big Data capaz de processar essas fontes, gerar indicadores e disponibilizar resultados para consulta.

## 2. Objetivos mensuráveis

Os objetivos técnicos e analíticos são:

- Processar os arquivos de eventos, produtos, avaliações e títulos.
- Contabilizar os tipos de eventos e calcular a receita por usuário.
- Relacionar compras e produtos para calcular a receita por categoria.
- Construir um catálogo organizado por categoria.
- Treinar um modelo de classificação e registrar sua acurácia.
- Classificar avaliações em sentimentos positivos, neutros e negativos.
- Gerar um ranking das cinco categorias com maior receita, ou todas quando houver menos de cinco.
- Produzir uma base consolidada para visualização, com participação percentual no faturamento.
- Disponibilizar os resultados por meio de uma API HTTP.
- Validar as regras de negócio com testes automatizados.

Os resultados devem ser reproduzíveis a partir dos dados de entrada e dos comandos documentados no projeto.

## 3. Fontes de dados

A implementação utiliza os arquivos disponibilizados na atividade e organizados no diretório `data/amostra`.

| Fonte | Formato | Utilização |
|---|---|---|
| titles.txt | Texto | Contagem de palavras |
| events.jsonl | JSON Lines | Eventos, receita por usuário e contagem de eventos |
| products.json | JSON | Catálogo e contagem por categoria |
| events.parquet | Parquet | Análise estruturada dos eventos |
| products.parquet | Parquet | Integração dos eventos com os produtos |
| reviews.jsonl | JSON Lines | Análise de sentimentos |
| features.parquet | Parquet | Treinamento e avaliação do modelo de ML |

A amostra disponibilizada contém 60 eventos, 10 produtos e 15 avaliações. Ela permite validar o funcionamento do fluxo em ambiente local, mas não representa o volume de produção de uma plataforma de comércio eletrônico.

## 4. Ferramentas e justificativas

| Tecnologia | Aplicação | Justificativa |
|---|---|---|
| Python | Implementação dos módulos | Linguagem com bibliotecas adequadas para processamento e análise |
| PySpark RDD | WordCount e receita por usuário | Demonstra processamento distribuído em baixo nível |
| Spark Structured Streaming | Contagem de eventos | Permite consumir dados por uma interface de processamento de fluxo |
| Spark SQL e DataFrame | Receita por categoria | Facilita consultas estruturadas, junções e agregações |
| JSON e estruturas Python | Catálogo NoSQL | Representação documental dos produtos e agregação por categoria |
| scikit-learn | Machine Learning | Treinamento e avaliação de classificador |
| Python e léxico de sentimentos | NLP | Classificação simples e reproduzível das avaliações |
| Matplotlib | Visualizações | Geração de gráficos estáticos |
| CSV, JSON e Parquet | Persistência dos resultados | Formatos adequados às diferentes etapas |
| HTTP e JSON | API | Disponibilização dos indicadores para consulta |
| pytest | Testes automatizados | Verificação das regras implementadas |
| Bash | Execução | Padronização dos comandos por estágio |

## 5. Arquitetura

A arquitetura foi organizada em etapas independentes, integradas por um pipeline central.

Na implementação local, o fluxo é:

1. Os arquivos de entrada são lidos do diretório de dados.
2. O script `run.sh` padroniza a execução dos módulos.
3. O módulo `pipeline.py` valida as entradas e executa os nove estágios analíticos.
4. Cada estágio gera um arquivo intermediário ou resultado.
5. O pipeline consolida os indicadores em `pipeline_summary.json`.
6. A API disponibiliza os resultados gerados para consulta.
7. Os arquivos de visualização são produzidos para análise dos indicadores.

A arquitetura também considera uma evolução para nuvem, separando os dados em camadas:

- **Raw:** armazenamento dos dados originais.
- **Silver:** dados tipados, validados e tratados.
- **Gold:** tabelas analíticas prontas para consumo.

Nessa evolução, o Amazon S3 seria utilizado para armazenamento, o AWS Glue para catálogo e processamento, e o Amazon Athena para consultas analíticas. Essa arquitetura em nuvem é uma proposta de evolução e não deve ser confundida com recursos já provisionados ou executados.

O diagrama `img/arquitetura.png` apresenta a implementação local e a evolução planejada para nuvem.

## 6. Riscos e estratégias de mitigação

| Risco | Impacto | Estratégia |
|---|---|---|
| Dados ausentes ou inválidos | Falhas no processamento e resultados incorretos | Validar arquivos, campos e tipos antes das operações |
| Duplicidade de eventos | Receita e contagens incorretas | Definir regras de identificação e deduplicação na camada de tratamento |
| Crescimento do volume | Aumento do tempo e do custo de processamento | Utilizar processamento distribuído e formatos colunares |
| Dados inconsistentes entre fontes | Junções incompletas ou incorretas | Validar chaves e tipos antes das junções |
| Classificação de sentimentos limitada | Interpretações incorretas de avaliações | Documentar as limitações do léxico e considerar modelos mais robustos |
| Baixa representatividade da amostra | Resultados pouco generalizáveis | Tratar os resultados como validação técnica, não como conclusão de negócio |
| Falhas na execução de etapas | Pipeline incompleto | Separar módulos, validar entradas e executar testes automatizados |
| Custos e permissões em nuvem | Impossibilidade de executar recursos AWS | Utilizar estimativas, infraestrutura como código e ambiente autorizado |

## 7. Cronograma e acompanhamento

O trabalho foi organizado em etapas sequenciais. O status abaixo diferencia o que foi implementado localmente do que permanece planejado.

| Etapa | Entrega planejada | Situação |
|---|---|---|
| 1. Preparação | Ambiente, dependências e dados de amostra | Concluída |
| 2. Processamento | WordCount, Stream, NoSQL, RDD e SQL | Implementada localmente |
| 3. Análises | ML e NLP | Implementada localmente |
| 4. Camada analítica | Data Warehouse e visualizações | Implementada localmente |
| 5. Integração | Pipeline e consolidação dos resultados | Implementada localmente |
| 6. Disponibilização | API HTTP e documentação | Implementada localmente |
| 7. Qualidade | Testes automatizados e validações | Testes locais executados |
| 8. Documentação | Fundamentos, modelo dimensional, decisões e planejamento | Em desenvolvimento |
| 9. Nuvem | Terraform, processamento Glue, S3 e Athena | Planejada; execução AWS ainda não realizada |

A implementação foi conduzida de forma incremental, validando cada estágio antes da integração. O histórico Git disponível contém o commit inicial do material da atividade; por isso, este documento registra o planejamento e o estado observado do projeto, sem atribuir alterações a commits inexistentes.

## 8. Revisão do planejamento

O desenho inicial previa uma solução capaz de processar diferentes fontes e disponibilizar indicadores para análise. A implementação local concretizou esse objetivo por meio de módulos independentes e de um pipeline sequencial.

Durante o desenvolvimento, a arquitetura foi organizada para permitir a execução isolada dos estágios e também a execução integrada. Os resultados intermediários foram mantidos em arquivos, facilitando a inspeção e a validação.

A evolução para nuvem permanece como uma etapa distinta. A separação entre Raw, Silver e Gold foi considerada no planejamento, mas não é apresentada como funcionalidade já executada. Essa distinção evita confundir a arquitetura proposta com os recursos efetivamente desenvolvidos e testados.
