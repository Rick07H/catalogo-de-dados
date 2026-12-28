from fastapi.testclient import TestClient
from main import app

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

def test_get_dataset():
    response = client.get('/datasets/1')
    assert response.status_code == 200
    assert response.json()["id"] == 1