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

Precisa de Python 3 e Docker.

**1. Suba o banco.** Copie o modelo de configuração e troque a senha dentro do `.env`:

```bash
cp .env.example .env
docker compose up -d
```

Na primeira vez, o banco já cria as tabelas (`db/schema.sql`) e cadastra um dataset
de exemplo (`db/seed.sql`).

**2. Suba a API:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
uvicorn main:app --reload
```

Depois abra http://127.0.0.1:8000/docs para testar as rotas.

## Análise de qualidade

O `quality.py` confere o `dados/vendas.csv` (não precisa do banco nem da API no ar):

```bash
python quality.py
```

| Medida | O que procura |
|---|---|
| Unicidade | Linhas repetidas e ids repetidos |
| Completude | Valores não preenchidos |
| Validade | Quantidade ou preço zero ou negativo, e datas inválidas |
| Consistência | O mesmo produto com preços ou categorias diferentes |

O resultado vai para a pasta `relatorios/`, em dois arquivos prontos para um painel de BI:

- `problemas.csv`: uma linha por problema encontrado, com o motivo.
- `vendas_tratadas.csv`: as vendas sem cópias. As que têm valor inválido continuam na
  tabela, marcadas em `a_confirmar`, e não somam no faturamento.

O arquivo de origem nunca é alterado.

## Como testar

Com o banco no ar, o ambiente virtual ativado e as dependências instaladas:

```bash
pytest -v
```

Os testes ficam em `tests/` e cobrem todas as rotas: verificação da API, listagem,
busca por id e cadastro, além das respostas de erro 404 (dataset não existe)
e 409 (id já cadastrado). O teste de cadastro apaga do banco o que gravou.

## Tecnologias

Python, FastAPI, Pydantic, Uvicorn, PostgreSQL, psycopg, pandas, Docker e pytest.

## Situação atual

Os dados ficam em PostgreSQL, em duas tabelas: `dataset` e `dataset_column`, ligadas
por chave estrangeira. O cadastro grava nas duas em uma única transação.
O dataset de exemplo usa dados fictícios, criados para estudo.

## Próximos passos

- Mostrar o resultado da análise de qualidade em um painel
