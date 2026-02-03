from fastapi import FastAPI
from api.endpoints import router

app = FastAPI(
    title="Справочник организаций",
    description="REST API для работы с организациями, зданиями и деятельностью",
    version="1.0.0"
)

app.include_router(router, tags=["Organizations"])

@app.get("/", tags=["Root"])
async def root():
    return {"message": "API справочника работает. Перейдите на /docs для просмотра документации."}