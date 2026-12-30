"""Calcula os números do painel a partir das vendas."""
import pandas as pd

from app.quality import build_sales, find_issues


def summarize(sales: pd.DataFrame) -> dict:
    issues = find_issues(sales)
    clean = build_sales(sales, issues)
    confirmed = clean[~clean["a_confirmar"]]

    by_product = (confirmed.groupby("produto")
                  .agg(faturamento=("valor_total", "sum"), unidades=("quantidade", "sum"))
                  .sort_values("faturamento", ascending=False).round(2).reset_index())
    by_day = (confirmed.groupby("data_venda")
              .agg(faturamento=("valor_total", "sum"), vendas=("id_venda", "size"))
              .round(2).reset_index())
    by_check = issues.groupby(["medida", "coluna"]).size().reset_index(name="quantidade")

    revenue = float(confirmed["valor_total"].sum())
    count = len(confirmed)
    return {
        "faturamento": round(revenue, 2),
        "vendas": count,
        "valor_medio": round(revenue / count, 2) if count else 0,
        "vendas_a_corrigir": int(clean["tem_problema"].sum()),
        "vendas_a_confirmar": int(clean["a_confirmar"].sum()),
        "por_produto": by_product.to_dict("records"),
        "por_dia": by_day.to_dict("records"),
        "problemas": by_check.to_dict("records"),
    }
