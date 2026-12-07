# DecisÃµes tÃ©cnicas

Documento das decisÃµes tÃ©cnicas adotadas na implementaÃ§Ã£o da MercadoFacil.

## wordcount

- **Problema:** contar a frequÃªncia das palavras presentes em `titles.txt`, preservando maiÃºsculas e minÃºsculas e aplicando os critÃ©rios de ordenaÃ§Ã£o definidos.
- **Escolha:** utilizar PySpark RDD com `textFile`, `flatMap`, `reduceByKey` e `sortBy`. A separaÃ§Ã£o das palavras Ã© feita por espaÃ§os em branco com `split()`. A ordenaÃ§Ã£o utiliza frequÃªncia decrescente e palavra crescente nos empates.
- **Alternativas consideradas:** processamento local com `collections.Counter` ou Spark DataFrame com funÃ§Ãµes de agrupamento.
- **Por que a escolha:** o requisito envolve processamento distribuÃ­do e demonstraÃ§Ã£o do paradigma MapReduce. O RDD permite explicitar as etapas de leitura, mapeamento, agregaÃ§Ã£o e ordenaÃ§Ã£o. A execuÃ§Ã£o na amostra produziu 14 palavras distintas no CSV.
- **LimitaÃ§Ãµes e riscos:** a implementaÃ§Ã£o coleta o resultado final com `collect()` para escrever um Ãºnico CSV. Isso pode consumir muita memÃ³ria se a quantidade de palavras distintas crescer significativamente.
- **O que mudaria em outro cenÃ¡rio:** para grandes volumes, gravaria o resultado diretamente em armazenamento distribuÃ­do, evitando concentrar todas as palavras no processo principal.

## stream

- **Problema:** consumir os eventos de `events.jsonl` como fluxo e produzir a contagem acumulada por tipo de evento.
- **Escolha:** utilizar Spark Structured Streaming com `readStream`, schema explÃ­cito, `groupBy` e `count`. A execuÃ§Ã£o usa o gatilho `availableNow`, que processa os arquivos disponÃ­veis como fluxo atÃ© esgotÃ¡-los. O resultado Ã© mantido em memÃ³ria e exportado para CSV apÃ³s a conclusÃ£o.
- **Alternativas consideradas:** leitura em lote com Spark DataFrame ou processamento linha a linha com Python.
- **Por que a escolha:** o uso de `readStream` demonstra consumo por streaming, em vez de tratar diretamente o arquivo como lote. Na amostra de 60 eventos, foram contabilizados 14 `add_to_cart`, 6 `purchase` e 40 `view`.
- **LimitaÃ§Ãµes e riscos:** o gatilho `availableNow` processa os dados disponÃ­veis e encerra a consulta; nÃ£o Ã© um serviÃ§o continuamente ativo aguardando novos eventos. O resultado em memÃ³ria tambÃ©m Ã© limitado pela capacidade do processo.
- **O que mudaria em outro cenÃ¡rio:** para ingestÃ£o contÃ­nua, utilizaria uma fonte persistente de eventos, como Kafka, checkpoint durÃ¡vel e armazenamento de resultados em Parquet.

## NoSQL

- **Problema:** interpretar o catÃ¡logo de produtos recebido em JSON, normalizar seus campos e calcular a quantidade de produtos por categoria.
- **Escolha:** modelo orientado a documentos, no qual cada produto Ã© representado por um documento JSON independente. Os documentos sÃ£o carregados como dicionÃ¡rios Python, com os campos `product_id`, `category`, `brand`, `price` e `title`. Os tipos `product_id` e `price` sÃ£o normalizados para inteiro e ponto flutuante. A consulta de agregaÃ§Ã£o percorre a coleÃ§Ã£o de documentos e contabiliza os produtos por categoria, ordenando as categorias alfabeticamente.
- **Alternativas consideradas:** modelo relacional, com uma tabela de produtos e uma consulta SQL com `GROUP BY`; utilizaÃ§Ã£o de um banco documental como MongoDB, com uma operaÃ§Ã£o de agregaÃ§Ã£o por categoria.
- **Por que a escolha:** o catÃ¡logo de entrada jÃ¡ estÃ¡ estruturado como uma lista de objetos JSON, o que permite representar cada produto diretamente como documento, sem conversÃ£o para tabelas relacionais. A amostra contÃ©m 10 produtos distribuÃ­dos em 3 categorias. A implementaÃ§Ã£o mantÃ©m a estrutura dos documentos e realiza a agregaÃ§Ã£o com `Counter`. Foram criados 8 testes automatizados, incluindo normalizaÃ§Ã£o de tipos, ordem dos campos, contagem por categoria e round-trip.
- **LimitaÃ§Ãµes e riscos:** a coleÃ§Ã£o fica armazenada em memÃ³ria e nÃ£o utiliza um servidor NoSQL real. Portanto, nÃ£o oferece persistÃªncia prÃ³pria, concorrÃªncia de escrita, Ã­ndices ou escalabilidade horizontal. A agregaÃ§Ã£o tambÃ©m depende da memÃ³ria disponÃ­vel no processo.
- **O que mudaria em outro cenÃ¡rio:** para um catÃ¡logo maior, com atualizaÃ§Ãµes frequentes, mÃºltiplos usuÃ¡rios ou necessidade de persistÃªncia e consultas concorrentes, seria avaliado um banco documental como MongoDB, utilizando uma coleÃ§Ã£o de produtos e um pipeline de agregaÃ§Ã£o com `$group` e `$sort`.

## RDD

- **Problema:** calcular o faturamento total das compras por usuÃ¡rio a partir dos eventos registrados em JSONL.
- **Escolha:** utilizar PySpark RDD. O arquivo Ã© lido com `textFile`, cada linha Ã© interpretada como JSON, eventos diferentes de `purchase` sÃ£o filtrados, e `reduceByKey` soma os preÃ§os por `user_id`. O resultado Ã© ordenado numericamente com `sortByKey`.
- **Alternativas consideradas:** Spark DataFrame com agrupamento; processamento local com Python e `Counter`.
- **Por que a escolha:** o requisito exige a API de baixo nÃ­vel do Spark. A implementaÃ§Ã£o utiliza operaÃ§Ãµes distribuÃ­das de transformaÃ§Ã£o e agregaÃ§Ã£o. Na amostra de 60 eventos, foram identificados 6 usuÃ¡rios com compras, totalizando R$ 1.816,26.
- **LimitaÃ§Ãµes e riscos:** `collect()` reÃºne o resultado no processo principal para gerar um Ãºnico CSV. Isso Ã© adequado para a saÃ­da pequena da atividade, mas pode consumir muita memÃ³ria se houver milhÃµes de usuÃ¡rios distintos. A leitura tambÃ©m pressupÃµe linhas JSON vÃ¡lidas e campos `user_id` e `price` utilizÃ¡veis.
- **O que mudaria em outro cenÃ¡rio:** para saÃ­das muito grandes, gravaria os resultados distribuÃ­dos em Parquet ou em mÃºltiplas partes, evitando concentrar tudo na memÃ³ria do processo principal.

## SQL

- **Problema:** calcular o faturamento das compras por categoria de produto, relacionando os eventos ao catÃ¡logo.
- **Escolha:** utilizar Spark DataFrame para ler `events.parquet` e `products.parquet`, registrar ambos como views temporÃ¡rias e executar uma consulta SQL com `INNER JOIN`, filtro `event_type = 'purchase'`, `SUM(price)` e `GROUP BY category`.
- **Alternativas consideradas:** realizar a junÃ§Ã£o e a agregaÃ§Ã£o diretamente com operaÃ§Ãµes de DataFrame; processar os arquivos localmente com pandas.
- **Por que a escolha:** o requisito pede que a agregaÃ§Ã£o seja expressa em SQL. Os dois arquivos possuem 60 eventos e 10 produtos na amostra. O campo `product_id` Ã© `long` nos dois esquemas, permitindo a junÃ§Ã£o sem conversÃ£o. O resultado apresenta trÃªs categorias e faturamento total de R$ 1.816,26.
- **LimitaÃ§Ãµes e riscos:** a implementaÃ§Ã£o coleta o resultado final no processo principal para gerar um Ãºnico CSV. TambÃ©m depende de os arquivos Parquet possuÃ­rem os campos e tipos esperados. Categorias sem compras nÃ£o aparecem no resultado, pois a consulta utiliza `INNER JOIN` e filtra compras.
- **O que mudaria em outro cenÃ¡rio:** para grandes volumes, manteria o processamento distribuÃ­do e gravaria o resultado em Parquet particionado. Se fosse necessÃ¡rio exibir categorias sem compras, avaliaria uma junÃ§Ã£o externa a partir do catÃ¡logo.

## ML

- **Problema:** estimar a conversÃ£o a partir das caracterÃ­sticas disponÃ­veis nos registros de features.
- **Escolha:** utilizar `DecisionTreeClassifier` do scikit-learn, com `price`, `price_ratio` e `user_bucket` como variÃ¡veis de entrada e `converteu` como variÃ¡vel-alvo. A divisÃ£o utiliza `train_test_split` com `test_size=0.3`, `random_state=42` e `shuffle=True`. O classificador utiliza `random_state=42`.
- **Alternativas consideradas:** regressÃ£o logÃ­stica e modelos de ensemble, como Random Forest.
- **Por que a escolha:** a Ã¡rvore de decisÃ£o atende ao objetivo de classificaÃ§Ã£o binÃ¡ria e permite uma implementaÃ§Ã£o simples e reproduzÃ­vel. A acurÃ¡cia medida na amostra foi `0.9444`, com arredondamento para quatro casas decimais.
- **LimitaÃ§Ãµes e riscos:** a amostra Ã© pequena e a acurÃ¡cia isolada nÃ£o garante generalizaÃ§Ã£o. Ãrvores podem se ajustar excessivamente aos dados de treinamento, e uma divisÃ£o Ãºnica pode produzir resultados diferentes em outras amostras.
- **O que mudaria em outro cenÃ¡rio:** com mais dados, avaliaria validaÃ§Ã£o cruzada, matriz de confusÃ£o, precisÃ£o, recall, F1-score e comparaÃ§Ã£o com modelos alternativos. TambÃ©m verificaria o balanceamento das classes.

## NLP

- **Problema:** classificar o sentimento das avaliaÃ§Ãµes de produtos em positivo, negativo ou neutro.
- **Escolha:** utilizar uma abordagem lexical baseada nas listas de palavras positivas e negativas definidas no projeto. O texto Ã© convertido para minÃºsculas, separado por espaÃ§os e comparado com os dois vocabulÃ¡rios. A classe com mais ocorrÃªncias vence; empates, inclusive quando nÃ£o hÃ¡ correspondÃªncias, sÃ£o classificados como neutros.
- **Alternativas consideradas:** anÃ¡lise de sentimento com modelos prÃ©-treinados ou classificaÃ§Ã£o supervisionada com avaliaÃ§Ãµes previamente rotuladas.
- **Por que a escolha:** o mÃ©todo Ã© determinÃ­stico, simples de testar e nÃ£o exige treinamento ou dependÃªncias adicionais de modelos de linguagem. Na amostra de 15 avaliaÃ§Ãµes, o resultado foi de 2 positivas, 10 negativas e 3 neutras. A quantidade de tokens Ã© calculada pela separaÃ§Ã£o por espaÃ§os.
- **LimitaÃ§Ãµes e riscos:** o mÃ©todo nÃ£o compreende contexto, ironia, negaÃ§Ã£o composta ou variaÃ§Ãµes morfolÃ³gicas. Palavras fora do vocabulÃ¡rio nÃ£o contribuem para a classificaÃ§Ã£o.
- **O que mudaria em outro cenÃ¡rio:** com um conjunto maior de avaliaÃ§Ãµes rotuladas, avaliaria um modelo treinado em portuguÃªs e mÃ©tricas especÃ­ficas por classe, comparando seus resultados com o mÃ©todo lexical.

## DW

- **Problema:** transformar o faturamento por categoria em um ranking que facilite a identificaÃ§Ã£o das categorias de maior resultado.
- **Escolha:** utilizar o CSV `revenue_by_category.csv` como origem e gerar `top_categories.csv`, ordenando o faturamento de forma decrescente e usando o nome da categoria em ordem alfabÃ©tica como desempate. O ranking recebe posiÃ§Ãµes iniciadas em 1 e Ã© limitado Ã s cinco primeiras categorias, ou a todas quando houver menos de cinco.
- **Alternativas consideradas:** ordenar os dados diretamente na consulta SQL anterior ou utilizar uma tabela de dimensÃ£o e uma tabela fato em um banco analÃ­tico.
- **Por que a escolha:** a etapa recebe apenas o resultado agregado por categoria, reduzindo o volume a processar. A amostra possui trÃªs categorias: livros (R$ 885,52), eletrÃ´nicos (R$ 679,58) e moda (R$ 251,16).
- **LimitaÃ§Ãµes e riscos:** o ranking depende da correÃ§Ã£o do CSV de entrada e nÃ£o mantÃ©m histÃ³rico de faturamento por perÃ­odo. A saÃ­da Ã© um arquivo analÃ­tico simples, nÃ£o um data warehouse persistente.
- **O que mudaria em outro cenÃ¡rio:** com dados histÃ³ricos, criaria dimensÃµes de tempo e produto e uma tabela fato de vendas para permitir anÃ¡lises por perÃ­odo, categoria e outras dimensÃµes.

## visualizaÃ§Ã£o

- **Problema:** apresentar o desempenho das categorias de forma visual, permitindo comparar faturamento e participaÃ§Ã£o no total.
- **Escolha:** gerar `dashboard_dataset.csv` com faturamento, posiÃ§Ã£o no ranking e participaÃ§Ã£o percentual. Foram produzidos dois grÃ¡ficos: faturamento por categoria e participaÃ§Ã£o percentual no faturamento.
- **Alternativas consideradas:** dashboard interativo em ferramenta de BI, como Power BI, ou grÃ¡ficos exploratÃ³rios em notebook.
- **Por que a escolha:** os dois grÃ¡ficos respondem a perguntas complementares: quais categorias geram mais receita e qual a participaÃ§Ã£o de cada uma no total. O grÃ¡fico de barras facilita comparar valores absolutos; o grÃ¡fico de participaÃ§Ã£o facilita comparar proporÃ§Ãµes. Os arquivos PNG foram gerados em `docs/img/`.
- **LimitaÃ§Ãµes e riscos:** os grÃ¡ficos representam apenas a amostra disponÃ­vel e nÃ£o permitem interaÃ§Ã£o ou filtros. O arredondamento individual dos percentuais pode fazer a soma exibida diferir ligeiramente de 100%.
- **O que mudaria em outro cenÃ¡rio:** com atualizaÃ§Ãµes frequentes e necessidade de exploraÃ§Ã£o pelos gestores, avaliaria um dashboard interativo com filtros por perÃ­odo, produto e categoria.

## pipeline integrado

- **Problema:** executar as etapas de processamento em uma sequÃªncia reproduzÃ­vel e consolidar os principais indicadores em um Ãºnico resumo.
- **Escolha:** implementar `src/pipeline.py` para validar os arquivos de entrada, executar as etapas de wordcount, streaming, NoSQL, RDD, SQL, ML, NLP, DW e visualizaÃ§Ã£o e gerar `pipeline_summary.json` com sete chaves de indicadores.
- **Alternativas consideradas:** executar cada script manualmente ou utilizar um orquestrador de workflows, como Apache Airflow.
- **Por que a escolha:** a integraÃ§Ã£o reduz a necessidade de comandos individuais e padroniza a execuÃ§Ã£o sobre o diretÃ³rio de entrada. Na amostra, o pipeline consolidou 60 eventos, 10 produtos, 6 usuÃ¡rios com receita, trÃªs categorias ranqueadas, acurÃ¡cia de 0.9444 e a distribuiÃ§Ã£o de sentimentos de 10 negativos, 3 neutros e 2 positivos.
- **LimitaÃ§Ãµes e riscos:** as etapas sÃ£o executadas sequencialmente e dependem dos arquivos produzidos pelas etapas anteriores. Uma falha interrompe a execuÃ§Ã£o, e nÃ£o hÃ¡ mecanismo avanÃ§ado de retentativa ou monitoramento.
- **O que mudaria em outro cenÃ¡rio:** para processamento recorrente em produÃ§Ã£o, avaliaria um orquestrador com dependÃªncias explÃ­citas, logs centralizados, retentativas e monitoramento de cada etapa.

## api

- **Problema:** disponibilizar os resultados consolidados da MercadoFacil para consulta HTTP, sem permitir alteraÃ§Ãµes nos dados processados.
- **Escolha:** utilizar `ThreadingHTTPServer`, da biblioteca padrÃ£o `http.server`, com um handler prÃ³prio para os cinco endpoints. Os quatro arquivos de saÃ­da sÃ£o carregados na inicializaÃ§Ã£o e mantidos em memÃ³ria durante a execuÃ§Ã£o. As respostas sÃ£o JSON em UTF-8.
- **Alternativas consideradas:** Flask ou FastAPI, que oferecem roteamento e recursos adicionais; servidor HTTP sÃ­ncrono, que processaria uma requisiÃ§Ã£o por vez.
- **Por que a escolha:** o serviÃ§o possui somente cinco endpoints de leitura e nÃ£o precisa de autenticaÃ§Ã£o, persistÃªncia ou operaÃ§Ãµes de escrita. `ThreadingHTTPServer` atende ao requisito de concorrÃªncia sem adicionar dependÃªncias. Os testes verificaram 20 requisiÃ§Ãµes concorrentes com 10 workers, todas respondidas com HTTP 200 no endpoint de saÃºde. A API tambÃ©m foi testada nos endpoints de consulta e nos cenÃ¡rios de erro.
- **LimitaÃ§Ãµes e riscos:** os dados ficam em memÃ³ria e representam o estado dos arquivos no momento da inicializaÃ§Ã£o. AlteraÃ§Ãµes nos CSVs ou no resumo sÃ³ aparecem apÃ³s reiniciar o serviÃ§o. A implementaÃ§Ã£o nÃ£o oferece autenticaÃ§Ã£o, controle de acesso ou recursos avanÃ§ados de observabilidade.
- **O que mudaria em outro cenÃ¡rio:** para uma API pÃºblica ou com muitos usuÃ¡rios, avaliaria FastAPI, autenticaÃ§Ã£o, logs estruturados, mÃ©tricas e uma camada de cache ou consulta ao armazenamento analÃ­tico.

## Docker

- **Problema:** disponibilizar um ambiente reproduzível para executar o projeto, incluindo PySpark e Java, sem depender das instalações locais e sem exigir acesso à internet durante a execução.
- **Escolha:** criar uma imagem Docker baseada em `python:3.10-slim-bookworm`, com OpenJDK 17, Bash, certificados CA, `libgomp1` e `procps`. As dependências Python são instaladas a partir do `requirements.txt`, que mantém as versões fixadas. O arquivo `.dockerignore` exclui ambientes virtuais, arquivos temporários, cache e dados locais do Terraform.
- **Alternativas consideradas:** utilizar a instalação Python e Java diretamente no sistema operacional; utilizar uma imagem Python sem fixar a distribuição Debian.
- **Por que a escolha:** a imagem Bookworm disponibiliza o pacote `openjdk-17-jdk-headless`, necessário para o PySpark 3.5.1. A variante `python:3.10-slim` sem especificar a distribuição passou a utilizar Debian Trixie, no qual o pacote Java 17 não estava disponível nos repositórios utilizados. A configuração também define `SPARK_LOCAL_IP=127.0.0.1` e `SPARK_LOCAL_HOSTNAME=localhost` para permitir a inicialização do Spark em ambiente sem rede. O comando de execução utiliza `--network none`, mantendo o processamento independente de conectividade externa.
- **Validação:** a imagem foi construída com `docker build --progress=plain -t mercadofacil-bigdata:local .`. Foram verificados Python 3.10, Java 17, compilador `javac` e as versões das bibliotecas PySpark, pandas, PyArrow, scikit-learn e matplotlib. O pipeline completo foi executado com sucesso usando `docker run --rm --network none --hostname localhost`, processando a amostra e gerando o resumo JSON esperado.
- **Limitações e riscos:** a imagem é destinada à execução local e não inclui serviços externos, armazenamento persistente ou credenciais AWS. Os avisos do Spark sobre a biblioteca nativa Hadoop e o endereço MAC não impediram a execução na amostra.
- **O que mudaria em outro cenário:** para execução em produção, avaliaria imagens menores, execução com usuário não privilegiado, armazenamento persistente, monitoramento e configuração específica dos recursos de CPU e memória.
## Nuvem (AWS)
Uma entrada para cada decisÃ£o abaixo, com os mesmos campos:
- Alternativa ao recurso bloqueado para criar o bucket
- DefiniÃ§Ã£o e propÃ³sito de cada camada (`raw`, `silver`, `gold`)
- Regras de validaÃ§Ã£o da silver e tratamento dos rejeitados
- Escolha das tabelas gold
- Tipo e nÃºmero de workers do job
- OrganizaÃ§Ã£o fÃ­sica dos dados comparada no Athena
