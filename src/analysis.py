"""Dataset loading and reproducible descriptive statistics."""
from io import BytesIO
import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype, is_datetime64_any_dtype


def load_data(data: bytes, filename: str, *, separator: str = ',', encoding: str = 'utf-8-sig', sheet=0) -> pd.DataFrame:
    """Load CSV or a selected XLSX sheet without writing to the original."""
    if not data:
        raise ValueError('O arquivo está vazio.')
    if filename.lower().endswith('.csv'):
        df = pd.read_csv(BytesIO(data), sep=separator, encoding=encoding)
    elif filename.lower().endswith('.xlsx'):
        df = pd.read_excel(BytesIO(data), sheet_name=sheet, engine='openpyxl')
    else:
        raise ValueError('Use um arquivo CSV ou XLSX.')
    if len(df.columns) == 0:
        raise ValueError('A base não possui colunas.')
    df.columns = [str(c) for c in df.columns]
    if not df.columns.is_unique:
        raise ValueError('Os nomes de colunas devem ser únicos após conversão para texto.')
    return df


def variable_types(df: pd.DataFrame) -> dict[str, str]:
    """Describe pandas types, distinguishing booleans from numbers."""
    result = {}
    for name in df.columns:
        col = df[name]
        if is_bool_dtype(col): kind = 'booleano'
        elif is_numeric_dtype(col): kind = 'numérico'
        elif is_datetime64_any_dtype(col): kind = 'data/hora'
        else: kind = 'texto/categórico'
        result[name] = kind
    return result


def quality(df: pd.DataFrame) -> dict:
    """Count actual pandas nulls and duplicate rows without modifying data."""
    return {'linhas':len(df), 'colunas':len(df.columns), 'ausentes':int(df.isna().sum().sum()),
            'duplicatas':int(df.duplicated().sum()),
            'ausentes_por_coluna':{str(k):int(v) for k,v in df.isna().sum().items()},
            'tipos':variable_types(df)}


def outlier_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Count values outside Tukey's 1.5 IQR fences, excluding nulls."""
    rows=[]
    for name, kind in variable_types(df).items():
        if kind != 'numérico': continue
        values = pd.to_numeric(df[name], errors='coerce').replace([float('inf'),float('-inf')],float('nan')).dropna()
        if len(values) < 4:
            rows.append({'coluna':name, 'n':len(values), 'limite_inferior':None, 'limite_superior':None, 'possiveis_outliers':None})
            continue
        q1,q3 = values.quantile([.25,.75])
        iqr = q3-q1
        low,high = q1-1.5*iqr,q3+1.5*iqr
        rows.append({'coluna':name, 'n':len(values), 'limite_inferior':low, 'limite_superior':high, 'possiveis_outliers':int(((values<low)|(values>high)).sum())})
    return pd.DataFrame(rows, columns=['coluna','n','limite_inferior','limite_superior','possiveis_outliers'])
