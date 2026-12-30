"""Rotas do painel: os números em JSON e a página que os desenha."""
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.quality import load_sales
from app.sales import summarize

router = APIRouter()

PAGE = Path(__file__).parent.parent / "static" / "painel.html"


@router.get("/vendas/resumo")
def sales_summary():
    return summarize(load_sales())


@router.get("/painel", include_in_schema=False)
def dashboard_page():
    return FileResponse(PAGE)
