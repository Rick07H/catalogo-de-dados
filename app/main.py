"""Ponto de entrada da API: cria a aplicação e liga as rotas."""
from fastapi import FastAPI

from app.routes import dashboard, datasets

app = FastAPI(title="Catálogo de Dados")

app.include_router(datasets.router)
app.include_router(dashboard.router)


@app.get("/health")
def health_check():
    return {"status": "OK"}
