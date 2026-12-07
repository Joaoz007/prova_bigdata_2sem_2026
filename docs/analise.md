# Análise do Modelo de Machine Learning

## 1. Objetivo

O estágio de Machine Learning tem como objetivo construir um classificador capaz de prever se um evento representa uma conversão, utilizando as variáveis numéricas disponíveis em `features.parquet`.

A variável alvo é `converteu`, definida como 1 para eventos de compra (`purchase`) e 0 para os demais eventos.

## 2. Preparação dos dados

A amostra utilizada contém 60 registros:

| Classe | Quantidade | Proporção |
|---|---:|---:|
| Não converteu (0) | 54 | 90% |
| Converteu (1) | 6 | 10% |
| Total | 60 | 100% |

A distribuição demonstra que a base é desbalanceada, pois há muito mais eventos sem conversão do que eventos de compra.

### Variáveis utilizadas

Foram selecionadas três variáveis de entrada:

| Variável | Descrição |
|---|---|
| `price` | Preço associado ao evento |
| `price_ratio` | Relação entre o preço do evento e o preço de catálogo do produto |
| `user_bucket` | Agrupamento numérico do usuário, calculado pelo resto da divisão do identificador por 10 |

A variável alvo é `converteu`.

### Exclusão de `event_type_idx`

O arquivo de origem também contém a variável `event_type_idx`, mas ela foi intencionalmente excluída do treinamento.

Essa variável é derivada diretamente de `event_type`, enquanto o alvo `converteu` também é definido a partir do mesmo campo: eventos `purchase` recebem 1 e os demais recebem 0.

Utilizar `event_type_idx` como entrada permitiria ao modelo acessar uma informação diretamente relacionada à própria definição do resultado que deve prever. Isso provocaria vazamento de informação (*data leakage*), produzindo uma avaliação artificialmente otimista.

A exclusão evita esse vazamento e mantém o treinamento restrito às três variáveis definidas para a atividade.

## 3. Configuração do treinamento

Foi utilizada uma árvore de decisão do scikit-learn, com os seguintes parâmetros:

| Configuração | Valor |
|---|---|
| Modelo | `DecisionTreeClassifier` |
| `random_state` do modelo | 42 |
| Proporção de teste | 30% |
| `random_state` da divisão | 42 |
| `shuffle` | `True` |
| Variáveis de entrada | `price`, `price_ratio`, `user_bucket` |
| Variável alvo | `converteu` |

A divisão resultou em 42 registros para treinamento e 18 para teste.

## 4. Resultados

A acurácia registrada pelo estágio foi de **0,9444**, equivalente a 94,44%.

### Distribuição do conjunto de teste

| Classe | Quantidade |
|---|---:|
| Não converteu | 16 |
| Converteu | 2 |
| Total | 18 |

### Matriz de confusão

Linhas representam os valores reais e colunas representam as previsões.

| | Previsto: não converteu | Previsto: converteu |
|---|---:|---:|
| Real: não converteu | 16 | 0 |
| Real: converteu | 1 | 1 |

O modelo classificou corretamente os 16 eventos sem conversão e identificou uma das duas conversões reais. Uma conversão foi classificada incorretamente como não conversão.

### Métricas por classe

| Métrica | Não converteu | Converteu |
|---|---:|---:|
| Precisão | 0,94 | 1,00 |
| Recall | 1,00 | 0,50 |
| F1-score | 0,97 | 0,67 |

A precisão de 1,00 para a classe de conversão indica que a única previsão positiva realizada estava correta. Entretanto, o recall de 0,50 mostra que metade das conversões reais do conjunto de teste não foi identificada.

## 5. Comparação com baseline

Foi calculada uma referência simples (*baseline*) que sempre prevê a classe majoritária, ou seja, que nenhum evento resulta em conversão.

| Estratégia | Acurácia |
|---|---:|
| Baseline: sempre não converteu | 0,8889 |
| Árvore de decisão | 0,9444 |

A árvore de decisão superou o baseline em aproximadamente 5,55 pontos percentuais de acurácia.

Essa comparação é importante porque, devido ao desbalanceamento, uma acurácia aparentemente alta poderia ser obtida simplesmente prevendo a classe majoritária em todos os casos.

## 6. Interpretação e limitações

O resultado demonstra que o modelo conseguiu classificar corretamente a maior parte dos registros de teste e superou a estratégia de referência.

Entretanto, a avaliação deve ser interpretada com cautela:

- A base possui somente 60 registros.
- Apenas seis registros representam conversões.
- O conjunto de teste possui somente duas conversões.
- Uma única previsão incorreta altera significativamente o recall da classe positiva.
- As variáveis disponíveis são limitadas e não representam necessariamente todos os fatores que influenciam uma compra.
- A divisão aleatória de uma amostra pequena não garante generalização para dados futuros ou para uma operação real.

A acurácia de 94,44%, isoladamente, não comprova que o modelo seja adequado para decisões comerciais. Para uma avaliação mais robusta, seria necessário utilizar uma base maior, com mais exemplos de conversão, avaliar outras métricas e realizar validação adicional.

## 7. Conclusão

O estágio de Machine Learning foi implementado conforme os parâmetros definidos, utilizando uma árvore de decisão e as três variáveis permitidas.

O modelo alcançou acurácia de 94,44%, superior ao baseline de 88,89%. Apesar disso, identificou somente metade das conversões do conjunto de teste.

O experimento atende ao objetivo de demonstrar treinamento, previsão e avaliação de um modelo de classificação. Seus resultados devem ser considerados uma validação técnica sobre a amostra fornecida, e não uma evidência suficiente de desempenho em produção.
