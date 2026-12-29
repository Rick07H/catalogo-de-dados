#Importação das bibliotecas
from fastapi import FastAPI, HTTPException
from psycopg.errors import UniqueViolation
from pydantic import BaseModel
from database import get_connection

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

#Endpoint para criar dataset
@app.post('/datasets')
def create_dataset(dataset: Dataset):
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO dataset (id, name, description, file_format, source, row_count) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (dataset.id, dataset.name, dataset.description,
                 dataset.file_format, dataset.source, dataset.row_count),
            )
            for column in dataset.columns:
                conn.execute(
                    "INSERT INTO dataset_column (dataset_id, name, data_type, nullable) "
                    "VALUES (%s, %s, %s, %s)",
                    (dataset.id, column.name, column.data_type, column.nullable),
                )
    except UniqueViolation:
        raise HTTPException(status_code=409, detail="Dataset já existe")

    return dataset

@app.get('/datasets/{dataset_id}')
def get_dataset(dataset_id: int):
    with get_connection() as conn:
        dataset = conn.execute("SELECT * FROM dataset WHERE id = %s", (dataset_id,)).fetchone()
        if dataset is None:
            raise HTTPException(status_code=404, detail="Dataset não encontrado")

        columns = conn.execute("SELECT name, data_type, nullable FROM dataset_column WHERE dataset_id = %s", (dataset_id,)).fetchall()

    return {**dataset, "columns": columns}
    
@app.get("/datasets")
def read_datasets():
    with get_connection() as conn:
        datasets = conn.execute("SELECT * FROM dataset ORDER BY id").fetchall()
        
    return datasets
