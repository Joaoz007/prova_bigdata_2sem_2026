# Regras da camada Silver

Os dados da camada Raw são preservados sem alterações. A Silver contém registros tipados e validados.

## Produtos
- `product_id`: obrigatório, inteiro positivo e único.
- `category`, `brand` e `title`: obrigatórios e não vazios.
- `price`: obrigatório, numérico, finito e maior que zero.

## Eventos
- `event_id`: obrigatório e único.
- `user_id` e `product_id`: inteiros positivos.
- `product_id`: deve existir na Silver de produtos.
- `event_type`: somente `view`, `add_to_cart` ou `purchase`.
- `price`: numérico, finito e maior que zero.
- `ts`: inteiro positivo.

## Avaliações
- `review_id`: obrigatório e único.
- `product_id`: deve existir na Silver de produtos.
- `rating`: inteiro entre 1 e 5.
- `text`: obrigatório e não vazio.

## Quarentena
Registros inválidos ou com JSON malformado são separados em Parquet na camada `quarantine/`, acompanhados de:
- arquivo de origem;
- número identificador do registro;
- motivo da rejeição;
- conteúdo original do registro.

Registros rejeitados não participam das agregações Gold.
