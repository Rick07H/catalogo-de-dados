import pandas as pd
import pytest

from app.quality import build_sales, find_issues


@pytest.fixture
def good_sales():
    """Três vendas sem nenhum defeito. Cada teste estraga uma coisa só."""
    return pd.DataFrame({
        "id_venda": [1, 2, 3],
        "data_venda": ["2026-11-01", "2026-11-01", "2026-11-02"],
        "produto": ["Cafe", "Cafe", "Leite"],
        "categoria": ["Mercearia", "Mercearia", "Laticinios"],
        "quantidade": [1, 2, 3],
        "preco_unitario": [20.0, 20.0, 5.0],
        "forma_pagamento": ["pix", "debito", "pix"],
    })


def test_good_sales_have_no_issues(good_sales):
    assert find_issues(good_sales).empty


@pytest.mark.parametrize("column, value, check", [
    ("categoria", None, "Completude"),
    ("quantidade", -2, "Validade"),
    ("quantidade", 0, "Validade"),
    ("data_venda", "2026-13-40", "Validade"),
    ("id_venda", 1, "Unicidade"),
])
def test_finds_each_defect(good_sales, column, value, check):
    good_sales.loc[2, column] = value
    issues = find_issues(good_sales)
    assert set(issues["medida"]) == {check}
    assert set(issues["coluna"]) == {column}


def test_finds_product_with_two_prices(good_sales):
    good_sales.loc[1, "preco_unitario"] = 25.0
    assert set(find_issues(good_sales)["medida"]) == {"Consistência"}


def test_copy_is_removed_and_counted_once(good_sales):
    good_sales.loc[2, "categoria"] = None
    sales = pd.concat([good_sales, good_sales.tail(1)], ignore_index=True)
    issues = find_issues(sales)
    # 1 cópia + 1 categoria faltando: a cópia não repete o problema da original
    assert sorted(issues["medida"]) == ["Completude", "Unicidade"]
    assert len(build_sales(sales, issues)) == 3


def test_invalid_sale_stays_but_does_not_add_up(good_sales):
    good_sales.loc[2, "quantidade"] = -3
    clean = build_sales(good_sales, find_issues(good_sales))
    assert len(clean) == 3
    assert clean["valor_total"].sum() == 60  # 1 x 20 + 2 x 20
