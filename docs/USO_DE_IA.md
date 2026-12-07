# Relatório de uso de Inteligência Artificial

## 1. Ferramenta utilizada

Durante o desenvolvimento da prova, utilizei o ChatGPT, da OpenAI, como ferramenta de apoio para planejamento, esclarecimento de conceitos, implementação, depuração de erros e documentação.

O uso da ferramenta foi auxiliar. As alterações foram aplicadas e executadas no ambiente local do projeto, e as decisões técnicas foram avaliadas de acordo com os requisitos da atividade.

**Modelo:** ChatGPT (modelo disponibilizado na sessão utilizada).
**Período:** desenvolvimento da atividade, com registros recuperáveis de 05/12/2026 a 07/12/2026.

## 2. Usos da IA durante o desenvolvimento

### 2.1. Planejamento e organização do projeto

**Etapa:** planejamento da solução e organização das tarefas.

**Perguntas recuperadas do histórico:**

- "vamos continuar, mas antes o que falta para acabar a atividade?"
- "vamos ser mais diretos"
- "temos que terminar mais rapido possivel"

**Resumo das respostas:** a IA ajudou a dividir o trabalho em etapas, identificar pendências e priorizar as atividades necessárias para concluir a implementação e a documentação.

**O que aproveitei:** a organização por etapas e a priorização das tarefas obrigatórias.

**O que descartei:** explicações extensas e atividades de aperfeiçoamento que não eram essenciais para a entrega imediata.

**Validação:** conferência dos requisitos do README e verificação dos arquivos e resultados existentes no projeto.

### 2.2. Implementação e depuração do pipeline

**Etapa:** desenvolvimento dos estágios de processamento de dados com Python e PySpark.

**Resumo do uso:** a IA foi utilizada como apoio para interpretar erros, revisar trechos de código e orientar a execução dos estágios do pipeline.

**O que aproveitei:** sugestões de correção e orientações para executar e verificar o processamento.

**O que descartei:** soluções que não correspondiam ao contrato de saída da atividade ou que não funcionavam no ambiente configurado.

**Validação:** execução dos estágios, conferência dos arquivos gerados e comparação dos resultados com as regras do enunciado. O pipeline integrado também foi executado no container Docker sem acesso à rede.

**Limitação do registro:** não foi possível recuperar todas as perguntas literais dessa etapa no histórico atualmente disponível. Por isso, não foram reconstruídas ou inventadas perguntas.

### 2.3. Configuração do ambiente Docker

**Etapa:** criação e validação do ambiente reproduzível.

**Resumo do uso:** a IA auxiliou na configuração do Dockerfile, nas dependências de Python, Java e Spark e na investigação de problemas de execução.

**O que aproveitei:** orientações de configuração e comandos para construir e executar o container.

**O que descartei:** ajustes que não eram compatíveis com as versões exigidas pelo enunciado.

**Validação:** construção da imagem e execução do pipeline com a opção `--network none`, confirmando que o processamento funcionava sem acesso à internet.

### 2.4. Infraestrutura AWS e Terraform

**Etapa:** configuração da infraestrutura no AWS Academy Learner Lab.

**Perguntas recuperadas do histórico:**

- "qual o nome do bucket mesmo?"
- "vamos criar manualmente"
- "não a nada configurado"
- "já estou com as credencias, vamos inseri-las"

**Resumo das respostas:** a IA orientou a configuração das credenciais temporárias, a criação dos recursos necessários, a utilização do Terraform e a execução dos comandos da AWS CLI.

**O que aproveitei:** orientações para configurar o ambiente, validar a identidade da sessão e executar o planejamento da infraestrutura.

**O que descartei:** alternativas incompatíveis com as restrições do Learner Lab, especialmente as que dependiam de permissões não disponíveis.

**Validação:** `terraform fmt -check`, `terraform validate`, `terraform plan`, consulta da identidade AWS e verificação dos recursos criados.

### 2.5. Desenvolvimento e validação do AWS Glue Job

**Etapa:** implementação do processamento Raw, Silver, Gold e Quarantine.

**Resumo do uso:** a IA auxiliou na revisão da lógica PySpark, na identificação de problemas de execução local e na preparação do processamento para o AWS Glue.

**O que aproveitei:** sugestões de correção e organização do fluxo de processamento.

**O que descartei:** alterações que poderiam apagar dados da camada Raw ou comprometer a reprodutibilidade dos testes.

**Validação:** execução local do job no Docker, conferência das quantidades processadas e dos resultados Gold. Na AWS, o Glue Job terminou com status `SUCCEEDED`, o Crawler foi executado e as tabelas foram consultadas no Athena.

### 2.6. Documentação técnica

**Etapa:** elaboração e revisão dos documentos do projeto.

**Resumo do uso:** a IA auxiliou na organização e revisão dos documentos de arquitetura, decisões técnicas, análise, modelo dimensional, API e execução na nuvem.

**O que aproveitei:** sugestões de estrutura, clareza e organização das informações.

**O que descartei:** afirmações que não correspondiam às execuções realizadas ou que não tinham comprovação nos resultados disponíveis.

**Validação:** conferência dos documentos com o README, dos comandos com o ambiente executado e dos resultados com os arquivos gerados.

## 3. Resultados e validações

As sugestões utilizadas foram verificadas por meio de execução local, testes, comandos de validação e consultas aos serviços AWS.

Entre as verificações realizadas estão:

- Execução dos estágios e do pipeline integrado.
- Execução do container Docker sem acesso à rede.
- Testes locais do AWS Glue Job com PySpark.
- Validação da configuração Terraform.
- Execução do Glue Job na AWS com status `SUCCEEDED`.
- Execução do Glue Crawler e registro das tabelas no Data Catalog.
- Consulta da tabela `revenue_by_category` no Athena.

Os resultados da consulta de receita por categoria foram:

| Categoria | Compras | Receita |
|---|---:|---:|
| livros | 2 | 885,52 |
| eletronicos | 2 | 679,58 |
| moda | 2 | 251,16 |

## 4. Limitações dos registros

Este relatório foi elaborado com base no histórico de conversas atualmente disponível e nos registros de execução do projeto.

A exportação completa dos dados da conta ChatGPT foi solicitada, mas ainda não estava disponível durante a elaboração deste documento. Portanto, nem todas as perguntas literais das conversas anteriores puderam ser recuperadas.

As perguntas apresentadas nas seções anteriores são transcrições de mensagens recuperáveis. Os resumos das demais etapas foram identificados a partir do histórico disponível e dos resultados efetivamente verificados.

Os registros originais de exportação ou capturas de tela deverão ser acrescentados à pasta `docs/ia/` quando estiverem disponíveis. Este relatório não substitui esses registros.

## 5. Reflexão final

A IA ajudou principalmente a organizar o desenvolvimento, interpretar erros e acelerar a configuração do ambiente e da infraestrutura. Também foi útil para revisar a documentação e estruturar as etapas de validação.

Entretanto, as sugestões nem sempre estavam adequadas ao ambiente ou às restrições do AWS Academy. Foi necessário testar, corrigir e, em alguns casos, descartar orientações. A execução dos comandos e a conferência dos resultados foram fundamentais para evitar aceitar respostas incorretas.

Com esse processo, aprendi a importância de validar soluções tecnicamente, compreender o código implementado e não depender apenas de respostas automatizadas. A responsabilidade pelas decisões, testes e entrega permaneceu comigo.
