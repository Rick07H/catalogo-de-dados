import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_summary_numbers():
    body = client.get("/vendas/resumo").json()
    assert body["faturamento"] == 8863.5
    assert body["vendas"] == 199
    assert body["vendas_a_corrigir"] == 12
    assert sum(item["quantidade"] for item in body["problemas"]) == 15


def test_charts_add_up_to_total():
    # Os dois gráficos mostram o mesmo dinheiro, dividido de jeitos diferentes
    body = client.get("/vendas/resumo").json()
    for chart in ["por_produto", "por_dia"]:
        total = sum(item["faturamento"] for item in body[chart])
        assert total == pytest.approx(body["faturamento"])


def test_page_opens():
    response = client.get("/painel")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
