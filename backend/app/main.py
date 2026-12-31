from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import health, leads, auth, crm, projects, finance, delivery, portal, documents, notifications

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Authorization", "Idempotency-Key"],
)
for router in (health.router, leads.router, auth.router, crm.router, projects.router, finance.router, delivery.router, portal.router, documents.router, notifications.router):
    app.include_router(router, prefix=settings.api_v1_prefix)

@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {"service": settings.app_name}
