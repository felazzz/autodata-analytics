"""Interactive exploratory analysis without modifying the source dataset."""
from io import BytesIO
from pathlib import Path
import json
import zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from src.analysis import load_data, quality, variable_types, outlier_summary

st.set_page_config(page_title='AutoData Analytics', page_icon='◇', layout='wide')
st.title('◇ AutoData Analytics')
st.caption('Explore sua base, investigue qualidade e exporte resultados. A análise é descritiva e não altera o arquivo original.')
with st.sidebar:
    st.header('1 · Dados')
    source = st.radio('Origem', ['Amostra fictícia', 'Enviar arquivo'])
    upload = st.file_uploader('CSV ou XLSX', type=['csv','xlsx']) if source == 'Enviar arquivo' else None
    separator = st.selectbox('Separador CSV', [',',';','\t'], format_func=lambda x:{',':'Vírgula',';':'Ponto e vírgula','\t':'Tabulação'}[x])
    encoding = st.selectbox('Codificação CSV', ['utf-8-sig','utf-8','latin-1'])
if source == 'Enviar arquivo' and upload is None:
    st.info('Envie um arquivo para iniciar.')
    st.stop()
if source == 'Amostra fictícia':
    st.info('Amostra fictícia de vendas, criada somente para demonstração.')
    data = Path(__file__).parent.joinpath('data/sample_data.csv').read_bytes()
    filename = 'sample_data.csv'
else:
    data, filename = upload.getvalue(), upload.name
sheet=0
try:
    if filename.lower().endswith('.xlsx'):
        workbook = pd.ExcelFile(BytesIO(data), engine='openpyxl')
        sheet = st.sidebar.selectbox('Planilha XLSX', workbook.sheet_names)
    df = load_data(data, filename, separator=separator, encoding=encoding, sheet=sheet)
except (ValueError, OSError, UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError, ImportError, zipfile.BadZipFile) as exc:
    st.error(f'Não foi possível abrir a base: {exc}')
    st.stop()
if df.empty:
    st.warning('A base não contém linhas para análise.')
    st.stop()
with st.sidebar:
    st.header('2 · Seleção e filtros')
    selected = st.multiselect('Colunas para análise', list(df.columns), default=list(df.columns))
    filter_col = st.selectbox('Filtrar por coluna (opcional)', ['(sem filtro)'] + list(df.columns))
filtered=df.copy()
filter_description='Sem filtro'
if filter_col != '(sem filtro)':
    series=df[filter_col]
    if variable_types(df)[filter_col] == 'numérico':
        values=pd.to_numeric(series,errors='coerce').replace([np.inf,-np.inf],np.nan).dropna()
        if values.empty:
            st.warning('A coluna escolhida não possui valores numéricos finitos para filtrar.')
        else:
            lo,hi=float(values.min()),float(values.max())
            if lo == hi:
                st.sidebar.caption(f'Valor numérico constante: {lo:g}')
                filtered=df[series.eq(lo)]
                filter_description=f'{filter_col} = {lo:g}'
            else:
                bounds=st.sidebar.slider('Intervalo numérico',lo,hi,(lo,hi))
                filtered=df[series.between(*bounds)]
                filter_description=f'{filter_col}: {bounds[0]:g} a {bounds[1]:g}'
            st.sidebar.caption('O filtro numérico exclui valores ausentes e não finitos.')
    else:
        choices=sorted(series.dropna().astype(str).unique().tolist())
        if len(choices)>500:
            st.sidebar.warning('Mais de 500 categorias; filtro não aplicado. Escolha outra coluna.')
        elif not choices:
            st.sidebar.warning('Esta coluna não tem valores disponíveis para filtrar.')
        else:
            chosen=st.sidebar.multiselect('Valores incluídos',choices,default=choices)
            include_missing=st.sidebar.checkbox('Incluir ausentes',value=True)
            mask=series.notna() & series.astype('string').isin(chosen)
            if include_missing: mask=mask | series.isna()
            filtered=df[mask]
            filter_description=f'{filter_col}: {len(chosen)} categorias; ausentes incluídos: {include_missing}'
if not selected:
    st.warning('Selecione pelo menos uma coluna.')
    st.stop()
view=filtered[selected].copy()
if view.empty:
    st.warning('Nenhuma linha corresponde ao filtro.')
    st.stop()
q=quality(view); types=variable_types(view)
numeric=[c for c in view if types[c]=='numérico']
categorical=[c for c in view if types[c] in ('texto/categórico','booleano')]
finite=view[numeric].replace([np.inf,-np.inf],np.nan) if numeric else pd.DataFrame(index=view.index)
st.header('3 · Visão geral')
a,b,c,d=st.columns(4)
a.metric('Linhas',q['linhas']); b.metric('Colunas',q['colunas']); c.metric('Células ausentes',q['ausentes']); d.metric('Linhas duplicadas',q['duplicatas'])
st.caption(f"Filtro: {filter_description}. Duplicatas são avaliadas somente nas colunas selecionadas; valores não finitos não entram nas análises numéricas.")
tabs=st.tabs(['Dados e tipos','Qualidade','Distribuições','Relações','Exportar'])
with tabs[0]:
    st.dataframe(view, width='stretch')
    st.dataframe(pd.DataFrame({'coluna':list(types),'tipo_detectado':list(types.values()),'dtype_pandas':[str(view[c].dtype) for c in view]}),hide_index=True,width='stretch')
    st.subheader('Estatísticas descritivas')
    st.dataframe(view.describe(include='all').astype(str),width='stretch')
with tabs[1]:
    missing=pd.DataFrame({'coluna':view.columns, 'ausentes':view.isna().sum().values, 'percentual':(view.isna().mean()*100).values.round(2)})
    st.dataframe(missing,hide_index=True,width='stretch')
    st.subheader('Possíveis outliers · regra 1,5 × IQR')
    outs=outlier_summary(view)
    if outs.empty: st.info('Não há colunas numéricas selecionadas.')
    else: st.dataframe(outs,hide_index=True,width='stretch')
    st.caption('A regra sinaliza valores para investigação, não erros. Menos de quatro observações finitas: não calculado.')
with tabs[2]:
    st.subheader('Gráfico automático')
    column=st.selectbox('Variável',list(view.columns))
    kind=types[column]
    fig,ax=plt.subplots(figsize=(8,3.4))
    if kind=='numérico':
        data_col=finite[column].dropna()
        if data_col.empty: st.info('Não há valores numéricos finitos para este gráfico.'); plt.close(fig)
        else:
            ax.hist(data_col, bins='auto', color='#566ad8', edgecolor='white'); ax.set(xlabel=column,ylabel='Frequência',title='Histograma'); st.pyplot(fig); plt.close(fig)
            fig,ax=plt.subplots(figsize=(8,2.6)); ax.boxplot(data_col, vert=False); ax.set(title='Boxplot',xlabel=column); st.pyplot(fig); plt.close(fig)
    else:
        counts=view[column].astype('string').fillna('(ausente)').value_counts().head(20)
        if counts.empty: st.info('Não há valores disponíveis.'); plt.close(fig)
        else:
            counts.sort_values().plot.barh(ax=ax,color='#1f9e9a'); ax.set(title='Frequência · até 20 categorias',xlabel='Contagem',ylabel=column); fig.tight_layout(); st.pyplot(fig); plt.close(fig)
with tabs[3]:
    st.subheader('Correlação de Pearson')
    st.caption('Correlação descreve associação linear e não demonstra causalidade. Valores ausentes são excluídos por par.')
    if len(numeric)<2: st.info('Selecione pelo menos duas colunas numéricas.')
    else:
        corr=finite.corr(method='pearson')
        st.dataframe(corr,width='stretch')
        if len(numeric)<=20:
            fig,ax=plt.subplots(figsize=(min(12, max(5,len(numeric)*.6)),min(10,max(4,len(numeric)*.5)))); sns.heatmap(corr, vmin=-1,vmax=1,cmap='coolwarm',center=0,ax=ax); fig.tight_layout(); st.pyplot(fig); plt.close(fig)
        else: st.info('Mapa de calor omitido para mais de 20 colunas; use a tabela.')
        x=st.selectbox('Eixo X',numeric); y=st.selectbox('Eixo Y',numeric,index=1)
        points=finite[[x,y]].dropna() if x != y else finite[[x]].dropna()
        if points.empty: st.info('Não há pares finitos para dispersão.')
        else:
            fig,ax=plt.subplots(figsize=(8,3.5)); ax.scatter(points[x],points[y],alpha=.45,s=18,color='#566ad8'); ax.set(xlabel=x,ylabel=y,title='Dispersão'); fig.tight_layout(); st.pyplot(fig); plt.close(fig)
with tabs[4]:
    report={'origem':filename,'filtro':filter_description,'qualidade':q,'observacoes':['Correlação não implica causalidade.','Outliers são apenas sinais para investigação.']}
    report_text=json.dumps(report,ensure_ascii=False,indent=2)
    st.download_button('Baixar dados filtrados CSV',view.to_csv(index=False).encode('utf-8-sig'),'dados_filtrados.csv','text/csv')
    st.download_button('Baixar relatório JSON',report_text.encode('utf-8'),'relatorio.json','application/json')
    st.download_button('Baixar tabela de outliers CSV',outlier_summary(view).to_csv(index=False).encode('utf-8-sig'),'possiveis_outliers.csv','text/csv')
    if len(numeric)>=2:
        st.download_button('Baixar correlação CSV',finite.corr().to_csv().encode('utf-8-sig'),'correlacao.csv','text/csv')
    st.json(report)
