import os
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

def get_connection():
    return psycopg.connect(
        host="127.0.0.1",
        dbname="catalogo",
        user="catalogo",
        password=os.environ["POSTGRES_PASSWORD"],
        row_factory=dict_row,
    )