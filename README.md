# Catálogo de Dados

API para armazenar e consultar metadados de datasets: do que se trata cada arquivo,
de onde veio, quais colunas tem e de que tipo.

A ideia é responder, antes de usar um dado: o que ele é e posso confiar nele?

## Endpoints

| Método | Caminho | O que faz |
|---|---|---|
| GET | `/health` | Verifica se a API está rodando |
| GET | `/datasets` | Lista todos os datasets |
| GET | `/datasets/{dataset_id}` | Busca um dataset por id (404 se não existir) |
| POST | `/datasets` | Cadastra um dataset (409 se o id já existir) |

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
uvicorn main:app --reload
```

Depois abra http://127.0.0.1:8000/docs para testar as rotas.

## Tecnologias

Python, FastAPI, Pydantic e Uvicorn.

## Situação atual

Primeira versão: os dados ficam em memória e se perdem quando a API reinicia.
O dataset de exemplo usa dados fictícios, criados para estudo.

## Próximos passos

- Guardar os dados em PostgreSQL
- Escrever testes automatizados
- Analisar a qualidade dos arquivos com pandas