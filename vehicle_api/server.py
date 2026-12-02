
#this is the file that is run by uvicorn to create initial table and run the api


from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from fastapi import FastAPI
from vehicle_api.database_connection import Base, database_engine
from vehicle_api.error_responses import register_error_handlers
from vehicle_api.vehicle_endpoints import vehicle_router
from vehicle_api.vehicle_table import Vehicle

TABLES_TO_CREATE = [Vehicle.__table__]


#this funciton creates the table in the database emtpy catalog
@asynccontextmanager
async def create_tables_on_startup(application: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=database_engine, tables=TABLES_TO_CREATE)
    yield


app = FastAPI(
    title="Apollo Vehicle Management API",
    description="This API is CRUD operation for vehicles registered on VIN.",
    version="1.0.0",
    lifespan=create_tables_on_startup,
)

app.include_router(vehicle_router)
register_error_handlers(app)
