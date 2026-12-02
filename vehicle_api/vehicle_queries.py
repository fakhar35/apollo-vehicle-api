from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from vehicle_api.vehicle_table import Vehicle


def select_all_vehicles(database_session: Session) -> list[Vehicle]:
    return list(database_session.scalars(select(Vehicle).order_by(Vehicle.id)))


def select_vehicle_by_vin(database_session: Session, vin: str) -> Vehicle | None:
    return database_session.scalars(
        select(Vehicle).where(Vehicle.vin == vin)
    ).one_or_none()


def insert_vehicle(database_session: Session, vehicle: Vehicle) -> Vehicle:
    database_session.add(vehicle)
    try:
        database_session.commit()
    except IntegrityError:
        database_session.rollback()
        raise
    database_session.refresh(vehicle)
    return vehicle


def update_vehicle(database_session: Session, vehicle: Vehicle) -> Vehicle:
    database_session.commit()
    database_session.refresh(vehicle)
    return vehicle


def delete_vehicle(database_session: Session, vehicle: Vehicle) -> None:
    database_session.delete(vehicle)
    database_session.commit()
