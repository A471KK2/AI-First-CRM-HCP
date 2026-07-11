from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import Base, SessionLocal, engine
from app.models import HCP, Interaction, Task  # noqa: F401
from app.services.seed import seed_demo_data


def ensure_interaction_columns() -> None:
    statements = [
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS occurred_at VARCHAR(20) NOT NULL DEFAULT ''",
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS attendees TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS materials_shared TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS samples_distributed TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS sentiment VARCHAR(20) NOT NULL DEFAULT 'neutral'",
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS outcomes TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE interactions ADD COLUMN IF NOT EXISTS follow_up_actions TEXT NOT NULL DEFAULT ''",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_interaction_columns()
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()
    yield


configure_logging()
settings = get_settings()

app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/")
def root() -> dict:
    return {"name": settings.app_name, "status": "ready"}
