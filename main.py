#Importação das bibliotecas
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

#Inicializacao do FastAPI
app = FastAPI()

#Declaracao de Classes do Pydantic
class Column(BaseModel):
    name: str
    data_type: str
    nullable: bool 

class Dataset(BaseModel):
    name: str
    description: str
    file_format: str
    source: str
    columns: list[Column]
    row_count: int
    id: int

#Endpoint de verificação do status da API
@app.get('/health')
def health_check():
    return {"status": "OK"}

#Datasets de exemplo
datasets = [
    Dataset(
        id=1,
        name="Vendas de mercado",
        description="Itens vendidos em um mercado em novembro de 2026",
        file_format="CSV",
        source="Dados fictícios, criados para estudo",
        columns=[
            Column(name="produto", data_type="texto", nullable=False),
            Column(name="forma_pagamento", data_type="texto", nullable=True),
            Column(name="quantidade", data_type="inteiro", nullable=False)
        ],
        row_count=203,
    ),
]

#Endpoint para listar datasets
@app.get('/datasets')
def read_dataset():
    return datasets

#Endpoint para buscar dataset por id
@app.get('/datasets/{dataset_id}')
def get_dataset(dataset_id: int):
    for dataset in datasets:
        if dataset.id == dataset_id:
            return dataset
    
    raise HTTPException(status_code=404, detail="Dataset não encontrado")

#Endpoint para criar dataset
@app.post('/datasets')
def create_dataset(dataset: Dataset):
    for existing in datasets:
        if existing.id == dataset.id:
            raise HTTPException(status_code=409, detail="Dataset já existe")
    datasets.append(dataset)
    return dataset