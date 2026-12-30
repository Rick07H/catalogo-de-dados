"""Rotas do catálogo: cadastrar, listar e buscar datasets."""
from fastapi import APIRouter, HTTPException
from psycopg.errors import UniqueViolation

from app.database import get_connection
from app.schemas import Dataset

router = APIRouter()


@router.post("/datasets")
def create_dataset(dataset: Dataset):
    try:
        # O with grava tudo no fim; se algo falhar no meio, nada fica gravado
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


@router.get("/datasets")
def read_datasets():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM dataset ORDER BY id").fetchall()


@router.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: int):
    with get_connection() as conn:
        dataset = conn.execute(
            "SELECT * FROM dataset WHERE id = %s", (dataset_id,)
        ).fetchone()
        if dataset is None:
            raise HTTPException(status_code=404, detail="Dataset não encontrado")

        columns = conn.execute(
            "SELECT name, data_type, nullable FROM dataset_column "
            "WHERE dataset_id = %s ORDER BY id", (dataset_id,)
        ).fetchall()

    return {**dataset, "columns": columns}
