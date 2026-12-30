import pytest
from fastapi.testclient import TestClient

from app.database import get_connection
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}

def test_datasets_not_found():
    response = client.get('/datasets/12345')
    assert response.status_code == 404
    assert response.json() == {"detail": "Dataset não encontrado"}

def test_list_datasets():
    response = client.get('/datasets')
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 1

def test_get_dataset():
    response = client.get('/datasets/1')
    assert response.status_code == 200
    assert response.json()["id"] == 1

new_dataset = {
    "id": 2,
    "name": "Novo Dataset",
    "description": "Descrição do novo dataset",
    "file_format": "CSV",
    "source": "Dados fictícios, criados para estudo",
    "columns": [
        {"name": "Produto", "data_type": "texto", "nullable": False}
    ],
    "row_count": 204
}

@pytest.fixture
def clean_dataset():
    yield  # aqui o teste roda
    # Primeiro as colunas: a foreign key não deixa apagar um dataset que ainda tem colunas
    with get_connection() as conn:
        conn.execute("DELETE FROM dataset_column WHERE dataset_id = %s", (new_dataset["id"],))
        conn.execute("DELETE FROM dataset WHERE id = %s", (new_dataset["id"],))

def test_create_dataset(clean_dataset):
    response = client.post("/datasets", json=new_dataset)
    assert response.status_code == 200
    assert response.json() == new_dataset

def test_create_duplicate_dataset():
    # O id 1 já vem cadastrado, então o teste não depende de outro ter rodado antes
    duplicate = {**new_dataset, "id": 1}
    response = client.post("/datasets", json=duplicate)
    assert response.status_code == 409
    assert response.json() == {"detail": "Dataset já existe"}

def test_create_dataset_with_huge_row_count():
    # Maior que o int do PostgreSQL: deve ser recusado antes de chegar ao banco
    response = client.post("/datasets", json={**new_dataset, "row_count": 3_000_000_000})
    assert response.status_code == 422
