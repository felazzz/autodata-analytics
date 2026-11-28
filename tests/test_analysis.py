from io import BytesIO
import pandas as pd
import pytest
from src.analysis import load_data, quality, variable_types, outlier_summary

def test_csv_and_quality():
    df=load_data(b'a,b\n1,x\n1,x\n, y\n','test.csv')
    q=quality(df)
    assert (q['linhas'],q['colunas'],q['ausentes'],q['duplicatas']) == (3,2,1,1)
    assert variable_types(df)['a']=='numérico'

def test_excel_sheet_selection():
    out=BytesIO()
    with pd.ExcelWriter(out,engine='openpyxl') as writer:
        pd.DataFrame({'x':[1]}).to_excel(writer,index=False,sheet_name='first')
        pd.DataFrame({'y':[2]}).to_excel(writer,index=False,sheet_name='second')
    assert load_data(out.getvalue(),'book.xlsx',sheet='second').iloc[0,0] == 2

def test_outliers_and_small_sample():
    df=pd.DataFrame({'x':[1,1,1,1,100], 'y':[1,None,None,None,None]})
    out=outlier_summary(df).set_index('coluna')
    assert out.loc['x','possiveis_outliers']==1
    assert pd.isna(out.loc['y','possiveis_outliers'])

def test_bad_input():
    with pytest.raises(ValueError): load_data(b'', 'x.csv')
    with pytest.raises(ValueError): load_data(b'x','x.txt')

def test_boolean_type():
    assert variable_types(pd.DataFrame({'flag':[True,False]}))['flag']=='booleano'
