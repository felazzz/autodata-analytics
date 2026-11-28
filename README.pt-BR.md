# AutoData Analytics

Aplicação local em Streamlit para análise exploratória de arquivos CSV e XLSX sem escrever código. Ajuda a examinar estrutura, qualidade, distribuições e relações numéricas sem modificar a base original ou inferir causalidade.


![Dashboard](assets/dashboard.jpg)

## Funcionalidades

Importação com separador e codificação CSV ou seleção de planilha XLSX; prévia e tipos inferidos; seleção de colunas e filtro interativo numérico ou categórico; estatísticas descritivas; ausências e duplicatas; possíveis outliers pela regra 1,5 × IQR; histograma e boxplot para variáveis numéricas ou barras de frequência para categóricas; matriz de correlação de Pearson e dispersão; exportações CSV e JSON. Inclui amostra fictícia.

## Instalação e execução no Windows

Instale Python 3.12 ou superior e, na pasta do projeto, execute no PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Para testar: `.\.venv\Scripts\python.exe -m pytest`.

## Exemplo

Escolha a amostra fictícia de vendas, selecione colunas e filtre uma região. Sem filtro, a amostra tem 10 linhas, 6 colunas, uma célula ausente e nenhuma duplicata. Escolha uma variável numérica para ver histograma e boxplot, ou duas para dispersão e correlação. Os downloads refletem a seleção e o filtro.

## Estrutura

`app.py` contém a interface e os gráficos; `src/analysis.py`, leitura e cálculos; `data/`, dados fictícios; `tests/`, verificações; `docs/LEARNING_GUIDE.md`, explicação educacional.

## Interpretação e limitações

O pandas infere tipos: identificadores numéricos podem aparecer como números e datas em CSV geralmente são texto. Confira os tipos antes de interpretar. A primeira linha fornece os cabeçalhos; nomes duplicados podem ser renomeados pelo pandas. Ausências seguem as regras de importação do pandas. Duplicatas dependem das colunas selecionadas e linhas filtradas. Outliers são valores fora dos limites de 1,5 IQR, não erros comprovados; com menos de quatro observações finitas não são calculados. Infinitos são excluídos dos gráficos numéricos, correlações e contagem de outliers. Pearson usa observações completas por par e mede associação linear, não causalidade. O filtro usa uma coluna por vez; filtros numéricos excluem ausentes. Barras mostram até 20 categorias. Mais de 500 categorias desativa o filtro categórico. O mapa de calor é omitido acima de 20 colunas numéricas. Arquivos são carregados em memória e bases grandes podem ficar lentas. Fórmulas XLSX dependem de valores armazenados no arquivo. Programas de planilha podem interpretar células iniciadas por `=`, `+`, `-` ou `@` como fórmulas; inspecione dados não confiáveis antes de abrir a exportação.

## Melhorias futuras

Filtros combinados, conversão explícita de tipos e relatórios mais completos.

## Licença

Nenhuma licença está atualmente disponível. Entre em contato com o responsável pelo repositório para obter permissão de reutilização do código.
