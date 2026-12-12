from fastapi import APIRouter
from sqlalchemy import text
from api.init_db import engine

router = APIRouter(tags=["Health"])


@router.get("/health", operation_id="health_check")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok", "database": "db_marek121"}