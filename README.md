# Catálogo de Dados

API para armazenar e consultar metadados de datasets: do que se trata cada arquivo,
de onde veio, quais colunas tem e de que tipo.

A ideia é responder, antes de usar um dado: o que ele é e posso confiar nele?

![Painel de vendas com faturamento, gráficos por produto e por dia, e qualidade dos dados](docs/painel.png)

## Endpoints

| Método | Caminho | O que faz |
|---|---|---|
| GET | `/health` | Verifica se a API está rodando |
| GET | `/datasets` | Lista todos os datasets |
| GET | `/datasets/{dataset_id}` | Busca um dataset por id (404 se não existir) |
| POST | `/datasets` | Cadastra um dataset (409 se o id já existir) |
| GET | `/vendas/resumo` | Números do painel, em JSON |
| GET | `/painel` | Página do painel de vendas |

## Estrutura

```
app/
  main.py        cria a API e liga as rotas
  routes/        o que cada endereço responde
  schemas.py     formato e limites dos dados recebidos
  database.py    conexão com o PostgreSQL
  quality.py     regras de qualidade
  sales.py       cálculos do painel
  static/        página do painel
dados/           arquivo de origem, nunca alterado
db/              criação das tabelas e carga inicial
tests/           testes automáticos
```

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
uvicorn app.main:app --reload
```

Depois abra http://127.0.0.1:8000/docs para testar as rotas e
http://127.0.0.1:8000/painel para ver o painel. O painel lê o CSV e não precisa do banco.

## Análise de qualidade

O `app/quality.py` confere o `dados/vendas.csv` (não precisa do banco nem da API no ar):

```bash
python -m app.quality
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

Os testes ficam em `tests/`:

- `test_api.py`: rotas do catálogo, incluindo os erros 404, 409 e 422. Precisa do banco.
- `test_quality.py`: cada regra de qualidade, com vendas pequenas criadas no próprio teste.
- `test_dashboard.py`: números do painel e abertura da página.

## Tecnologias

Python, FastAPI, Pydantic, Uvicorn, PostgreSQL, psycopg, pandas, Docker e pytest.

## Situação atual

Os dados ficam em PostgreSQL, em duas tabelas: `dataset` e `dataset_column`, ligadas
por chave estrangeira. O cadastro grava nas duas em uma única transação.
O dataset de exemplo usa dados fictícios, criados para estudo.

## Próximos passos

- Incluir o custo dos produtos, para o painel mostrar lucro além de faturamento
