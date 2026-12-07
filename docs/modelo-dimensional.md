# Modelo Dimensional — MercadoFacil

## 1. Objetivo

O modelo dimensional da MercadoFacil organiza os dados de compras para
permitir análises de faturamento, desempenho de produtos e comportamento
dos consumidores.

Foi adotado o modelo estrela (Star Schema), com uma tabela fato central
relacionada a três dimensões: produto, usuário e tempo.

## 2. Grão da tabela fato

O grão definido é **uma linha para cada evento de compra realizado**.

Cada registro da tabela fato representa a compra de um produto por um
usuário em determinado instante.

Somente eventos cujo `event_type` seja `purchase` são carregados para a
tabela fato. Eventos de visualização e adição ao carrinho não representam
receita realizada e, por isso, não entram nessa tabela.

## 3. Estrutura dimensional

### 3.1 Fato de vendas — `fato_vendas`

Armazena os eventos de compra e suas medidas.

| Campo | Tipo | Descrição |
|---|---|---|
| venda_key | BIGINT | Chave substituta da tabela fato |
| event_id | VARCHAR(100) | Identificador original e único do evento |
| produto_key | BIGINT | Chave estrangeira para dimensão produto |
| usuario_key | BIGINT | Chave estrangeira para dimensão usuário |
| tempo_key | INTEGER | Chave estrangeira para dimensão tempo |
| receita | NUMERIC(12,2) | Valor monetário registrado na compra |
| quantidade | INTEGER | Quantidade de itens representada pelo evento |

**Medidas:**

- Receita: soma dos valores de `receita`.
- Quantidade: soma dos valores de `quantidade`.

A quantidade é definida como 1 por evento, pois a fonte não possui um campo
de quantidade de itens. Essa decisão evita presumir informações que não
existem nos dados originais.

### 3.2 Dimensão produto — `dim_produto`

Armazena as características dos produtos.

| Campo | Tipo | Descrição |
|---|---|---|
| produto_key | BIGINT | Chave substituta |
| product_id | BIGINT | Identificador original do produto |
| titulo | VARCHAR(255) | Nome ou título do produto |
| marca | VARCHAR(150) | Marca do produto |
| categoria | VARCHAR(150) | Categoria comercial |

A categoria permanece na dimensão produto porque é um atributo descritivo
do produto na fonte disponível. Isso permite agrupar as vendas por categoria
sem criar uma dimensão adicional desnecessária.

### 3.3 Dimensão usuário — `dim_usuario`

Armazena a identificação dos consumidores.

| Campo | Tipo | Descrição |
|---|---|---|
| usuario_key | BIGINT | Chave substituta |
| user_id | BIGINT | Identificador original do usuário |

A fonte disponibiliza somente o identificador do usuário, sem nome ou
outros atributos cadastrais. Por isso, a dimensão mantém apenas essa
informação.

O identificador deve ser tratado como dado potencialmente pessoal quando
puder ser associado a um consumidor.

### 3.4 Dimensão tempo — `dim_tempo`

Permite análises temporais das compras.

| Campo | Tipo | Descrição |
|---|---|---|
| tempo_key | BIGINT | Chave no formato AAAAMMDDHH |
| data | DATE | Data da compra |
| ano | INTEGER | Ano |
| mes | INTEGER | Mês |
| dia | INTEGER | Dia do mês |
| hora | INTEGER | Hora do evento |

O campo `ts` da origem é um timestamp Unix em segundos. Durante a carga,
ele deve ser convertido para data e hora antes da associação com a dimensão.
A granularidade da dimensão é de uma hora, permitindo diferentes registros
para horários distintos de uma mesma data. A chave segue o formato AAAAMMDDHH.

## 4. Relacionamentos e chaves

As dimensões utilizam chaves substitutas como identificadores internos.
Os identificadores originais são preservados para permitir rastreabilidade
e integração com os dados de origem.

Relacionamentos:

- `fato_vendas.produto_key` → `dim_produto.produto_key`
- `fato_vendas.usuario_key` → `dim_usuario.usuario_key`
- `fato_vendas.tempo_key` → `dim_tempo.tempo_key`

A tabela fato também mantém `event_id` como identificador de origem único,
permitindo evitar a duplicação de um mesmo evento durante a carga.

## 5. Representação do modelo

```text
                 dim_produto
                      |
                      |
dim_usuario ---- fato_vendas ---- dim_tempo
```

A tabela fato fica no centro do modelo e se relaciona com as dimensões
por meio de chaves estrangeiras. Esse formato facilita consultas
analíticas e agregações por diferentes atributos.

## 6. Processo de carga

A carga do modelo deve seguir estas etapas:

1. Ler os eventos e produtos das fontes Parquet.
2. Filtrar somente os eventos com `event_type = 'purchase'`.
3. Carregar os produtos na dimensão produto, preservando o identificador
   original.
4. Carregar os usuários distintos na dimensão usuário.
5. Converter o timestamp Unix dos eventos para data e hora e carregar
   as combinações distintas de data e hora na dimensão tempo.
6. Resolver as chaves substitutas das dimensões.
7. Inserir os eventos de compra na tabela fato, relacionando as três
   dimensões.
8. Verificar a unicidade de `event_id` e a integridade referencial.

As cargas devem ser idempotentes: executar novamente o processo não deve
duplicar dimensões nem eventos já carregados.

## 7. Consulta analítica

A principal análise é o faturamento por categoria de produto.

A consulta soma a receita dos eventos de compra, relaciona os produtos
às vendas e agrupa os resultados pela categoria.

O SQL de criação das tabelas e da consulta analítica está em
`docs/modelo-dimensional.sql`.

## 8. Limitações e evolução

O modelo foi definido de acordo com os atributos realmente disponíveis
nas fontes do projeto.

Limitações atuais:

- Não existem dados cadastrais dos usuários além do identificador.
- Não existe quantidade explícita de itens por compra.
- Não existe histórico de alterações de preço ou categoria dos produtos.
- A dimensão tempo é limitada às datas presentes nos eventos carregados.

Em uma evolução, seria possível adicionar dados cadastrais autorizados,
informações de pagamento, descontos, quantidade de itens e histórico
de alterações de produtos. Caso a categoria ou a marca precisem ser
analisadas historicamente, pode ser adotada uma estratégia de dimensão
com histórico, como SCD Tipo 2.
