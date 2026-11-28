# AutoData Analytics

[Português](README.pt-BR.md)

A local Streamlit application for exploratory analysis of CSV and XLSX datasets without writing code. It helps users inspect structure, quality and distributions and investigate numerical relationships. It does not modify the input file or infer causality.


![Dashboard](assets/dashboard.jpg)

## Features

CSV delimiter/encoding and XLSX sheet selection; preview and inferred types; column selection and one interactive categorical or numeric filter; descriptive statistics; missing and duplicate counts; potential outliers via 1.5 × IQR; automatic histogram and boxplot for numeric data or frequency bars for categorical data; Pearson correlation matrix and scatter plot; CSV and JSON exports. A fictional sample is included.

## Setup and run on Windows

Install Python 3.12 or later, then run in PowerShell in the project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Test with `.\.venv\Scripts\python.exe -m pytest`.

## Example

Choose the fictional sales sample, select columns and filter a region. The unfiltered sample has 10 rows, 6 columns, one missing cell and no duplicate rows. Select a numeric variable to inspect its histogram and boxplot, or two numeric variables for scatter and Pearson correlation. Downloads contain the filtered selection and derived tables.

## Structure

`app.py` implements the interface and charts, `src/analysis.py` handles loading and calculations, `data/` contains fictional data, `tests/` holds checks and `docs/LEARNING_GUIDE.md` explains the project in Portuguese.

## Interpretation and limitations

Pandas infers types; numeric identifiers may appear numeric and dates in CSV are usually text. Check types before interpreting charts. The first row supplies headers; duplicate labels can be renamed by pandas. Missing values follow pandas import rules. Duplicates are based on selected columns and filtered rows. Outliers are observations outside 1.5 IQR fences, not proven errors; fewer than four finite observations are not evaluated. Infinite values are excluded from numeric plots, correlations and outlier counts. Pearson uses pairwise complete observations and measures linear association, not causality. Filters apply to one column; numeric filters exclude missing values. Categorical graphs show only the top 20 values. More than 500 categories disables the categorical filter. Heatmaps are omitted beyond 20 numeric columns. Inputs are loaded into memory and may be slow for large files. XLSX formula cells depend on cached values. CSV exports opened in spreadsheet software may interpret cells starting with `=`, `+`, `-` or `@` as formulas; inspect untrusted data before opening.

## Future improvements

Multiple combined filters, explicit type conversion, and richer downloadable reports.

## License

No license is currently provided. Contact the repository owner for permission to reuse the code.
