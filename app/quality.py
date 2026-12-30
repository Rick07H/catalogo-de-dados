"""Mede a qualidade do vendas.csv e gera duas tabelas para um painel de BI.

Uso: python -m app.quality
O arquivo de origem nunca é alterado.
"""
from pathlib import Path

import pandas as pd

# Caminhos a partir da raiz do projeto, para funcionar de qualquer pasta
ROOT = Path(__file__).parent.parent
SOURCE = ROOT / "dados" / "vendas.csv"
OUTPUT = ROOT / "relatorios"


def load_sales() -> pd.DataFrame:
    return pd.read_csv(SOURCE)


def find_issues(sales: pd.DataFrame) -> pd.DataFrame:
    """Devolve uma linha para cada problema encontrado."""
    issues = []

    def add(rows, check, column, detail):
        for index, row in rows.iterrows():
            issues.append({
                "linha_arquivo": index + 2,  # +1 do cabeçalho, +1 porque o índice começa em 0
                "id_venda": row["id_venda"],
                "medida": check,
                "coluna": column,
                "valor": row[column],
                "detalhe": detail,
            })

    # 1. Unicidade: vem primeiro, para a cópia não ser contada de novo nas outras medidas
    copies = sales.duplicated()
    add(sales[copies], "Unicidade", "id_venda", "Linha idêntica a outra")
    unique = sales[~copies]
    add(unique[unique["id_venda"].duplicated(keep=False)], "Unicidade", "id_venda",
        "Mesmo id em vendas diferentes")

    # 2. Completude: valores faltando em qualquer coluna
    for column in unique.columns:
        add(unique[unique[column].isna()], "Completude", column, "Valor não preenchido")

    # 3. Validade: valores preenchidos que não fazem sentido
    for column in ["quantidade", "preco_unitario"]:
        add(unique[unique[column] <= 0], "Validade", column, "Valor zero ou negativo")
    dates = pd.to_datetime(unique["data_venda"], format="%Y-%m-%d", errors="coerce")
    add(unique[dates.isna() & unique["data_venda"].notna()], "Validade", "data_venda",
        "Data inválida")

    # 4. Consistência: o mesmo produto deve ter sempre o mesmo preço e a mesma categoria
    for column in ["preco_unitario", "categoria"]:
        variations = unique.groupby("produto")[column].transform("nunique")
        add(unique[variations > 1], "Consistência", column, "Produto com valores diferentes")

    return pd.DataFrame(issues, columns=["linha_arquivo", "id_venda", "medida",
                                         "coluna", "valor", "detalhe"])


def build_sales(sales: pd.DataFrame, issues: pd.DataFrame) -> pd.DataFrame:
    """Devolve as vendas sem cópias, com o valor total e um aviso nas linhas com problema."""
    clean = sales.drop_duplicates().copy()
    clean["valor_total"] = (clean["quantidade"] * clean["preco_unitario"]).round(2)
    # A cópia já saiu: só conta problema de linha que continua na tabela
    lines_with_issue = issues["linha_arquivo"] - 2
    clean["tem_problema"] = clean.index.isin(lines_with_issue)
    # Valor inválido fica na tabela, mas sem valor_total: não soma no faturamento até alguém confirmar
    invalid_lines = lines_with_issue[issues["medida"] == "Validade"]
    clean["a_confirmar"] = clean.index.isin(invalid_lines)
    clean.loc[clean["a_confirmar"], "valor_total"] = None
    return clean


def main():
    sales = load_sales()
    issues = find_issues(sales)
    clean = build_sales(sales, issues)

    OUTPUT.mkdir(exist_ok=True)
    # utf-8-sig faz o Excel reconhecer os acentos
    issues.to_csv(OUTPUT / "problemas.csv", index=False, encoding="utf-8-sig")
    clean.to_csv(OUTPUT / "vendas_tratadas.csv", index=False, encoding="utf-8-sig")

    print(f"Linhas no arquivo: {len(sales)} | vendas sem cópias: {len(clean)}")
    print(issues.groupby(["medida", "coluna"]).size().to_string())


if __name__ == "__main__":
    main()
