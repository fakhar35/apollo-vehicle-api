from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from vehicle_api import vehicle_logic
from vehicle_api.database_connection import get_db
from vehicle_api.vehicle_table import Vehicle
from vehicle_api.vehicle_validation import VehicleIn, VehicleOut

vehicle_router = APIRouter(prefix="/vehicle", tags=["vehicles"])

DatabaseSession = Annotated[Session, Depends(get_db)]


@vehicle_router.get("", response_model=list[VehicleOut], status_code=status.HTTP_200_OK)
def list_all_vehicles(database_session: DatabaseSession) -> list[Vehicle]:
    return vehicle_logic.list_vehicles(database_session)


@vehicle_router.post("", response_model=VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    vehicle_input: VehicleIn, response: Response, database_session: DatabaseSession
) -> Vehicle:
    created_vehicle = vehicle_logic.create_vehicle(database_session, vehicle_input)
    response.headers["Location"] = f"/vehicle/{created_vehicle.vin}"
    return created_vehicle


@vehicle_router.get("/{vin}", response_model=VehicleOut, status_code=status.HTTP_200_OK)
def get_vehicle_by_vin(vin: str, database_session: DatabaseSession) -> Vehicle:
    return vehicle_logic.get_vehicle_by_vin(database_session, vin)


@vehicle_router.put("/{vin}", response_model=VehicleOut, status_code=status.HTTP_200_OK)
def replace_vehicle_by_vin(
    vin: str, vehicle_input: VehicleIn, database_session: DatabaseSession
) -> Vehicle:
    return vehicle_logic.replace_vehicle(database_session, vin, vehicle_input)


@vehicle_router.delete(
    "/{vin}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response
)
def delete_vehicle_by_vin(vin: str, database_session: DatabaseSession) -> Response:
    vehicle_logic.delete_vehicle_by_vin(database_session, vin)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
