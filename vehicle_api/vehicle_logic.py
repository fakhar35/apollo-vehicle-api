from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from vehicle_api import vehicle_queries
from vehicle_api.vehicle_errors import DuplicateVin, VehicleNotFound, VinMismatch
from vehicle_api.vehicle_table import Vehicle
from vehicle_api.vehicle_validation import VehicleIn
from vehicle_api.vin_helpers import normalize_vin


def list_vehicles(database_session: Session) -> list[Vehicle]:
    return vehicle_queries.select_all_vehicles(database_session)


def get_vehicle_by_vin(database_session: Session, url_vin: str) -> Vehicle:
    vin = normalize_vin(url_vin)
    vehicle = vehicle_queries.select_vehicle_by_vin(database_session, vin)
    if vehicle is None:
        raise VehicleNotFound(vin)
    return vehicle


def create_vehicle(database_session: Session, vehicle_input: VehicleIn) -> Vehicle:
    new_vehicle = Vehicle(**vehicle_input.model_dump())
    try:
        return vehicle_queries.insert_vehicle(database_session, new_vehicle)
    except IntegrityError:
        raise DuplicateVin(vehicle_input.vin)


def replace_vehicle(
    database_session: Session, url_vin: str, vehicle_input: VehicleIn
) -> Vehicle:
    vin = normalize_vin(url_vin)
    if vehicle_input.vin != vin:
        raise VinMismatch(url_vin=vin, body_vin=vehicle_input.vin)

    stored_vehicle = get_vehicle_by_vin(database_session, vin)
    for field_name, new_value in vehicle_input.model_dump(exclude={"vin"}).items():
        setattr(stored_vehicle, field_name, new_value)
    return vehicle_queries.update_vehicle(database_session, stored_vehicle)


def delete_vehicle_by_vin(database_session: Session, url_vin: str) -> None:
    vehicle_to_delete = get_vehicle_by_vin(database_session, url_vin)
    vehicle_queries.delete_vehicle(database_session, vehicle_to_delete)
