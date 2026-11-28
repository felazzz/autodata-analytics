# Guia de aprendizado — AutoData Analytics

## Fluxo e arquivos

O usuário escolhe a amostra fictícia ou envia um CSV/XLSX. `app.py` oferece opções de leitura e chama `load_data` em `src/analysis.py`. Depois, aplica um filtro a uma cópia, seleciona colunas e chama `quality`, `variable_types` e `outlier_summary`. As abas exibem tabelas, gráficos e downloads. Streamlit reexecuta o script quando um controle muda; o arquivo original não é gravado. `data/sample_data.csv` contém dados inventados; `tests/test_analysis.py` verifica leitura e cálculos; `requirements.txt` lista dependências; `.streamlit/config.toml` define o tema.

## Conceitos principais

Pandas usa `read_csv` e `read_excel` para construir um `DataFrame`; `describe`, `isna`, `duplicated`, `groupby` e `corr` resumem dados. Openpyxl lê XLSX. NumPy representa valores especiais e ajuda a excluir infinitos dos cálculos numéricos. Matplotlib constrói histogramas, boxplots e dispersões; Seaborn desenha o mapa de calor. Streamlit cria controles e downloads. Pytest executa testes. `BytesIO` permite ler bytes em memória e `try/except` apresenta erros de importação.

O IQR é Q3 − Q1. A regra marca valores abaixo de Q1 − 1,5 IQR ou acima de Q3 + 1,5 IQR; ela não prova que são erros. A correlação de Pearson mede associação linear entre pares disponíveis, de −1 a 1, mas não demonstra causalidade. Uma variável identificadora pode ser inferida como numérica sem fazer sentido estatístico. Valores ausentes, filtros e tamanho da amostra afetam a interpretação.

## Como alterar

Para adicionar uma estatística, escreva uma função em `src/analysis.py`, teste com uma tabela pequena e mostre o resultado em `app.py`. Para alterar um gráfico, procure a aba correspondente e confira se a variável escolhida tem valores adequados. Rode `python -m pytest` no ambiente virtual e documente qualquer nova limitação.

## Perguntas de entrevista

1. Qual a diferença entre análise exploratória e inferência causal?
2. Como ausências e duplicatas são contadas depois da seleção?
3. O que representa um boxplot e por que um outlier não é necessariamente erro?
4. Como o pandas infere tipos e por que um identificador pode ser enganoso?
5. O que significa correlação de Pearson e como pares ausentes são tratados?
6. Por que usar cópias e funções separadas da interface?

## Exercícios sem IA

1. Calcule manualmente ausências e duplicatas em uma tabela de cinco linhas e compare.
2. Adicione uma coluna constante e observe sua correlação.
3. Escreva um teste para uma planilha sem dados.
4. Acrescente ao relatório a mediana numérica e teste-a.
5. Explique como mudam os resultados quando uma coluna é removida da análise.
