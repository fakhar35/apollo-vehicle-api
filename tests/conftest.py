import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from vehicle_api.database_connection import Base, get_db
from vehicle_api.server import app

EXAMPLE_VEHICLE = {
    "vin": "1HGCM82633A004352",
    "manufacturer_name": "Honda",
    "description": "Silver 4-door sedan, one owner",
    "horse_power": 192,
    "model_name": "Accord",
    "model_year": 2023,
    "purchase_price": 27999.99,
    "fuel_type": "Gasoline",
}


@pytest.fixture
def valid_vehicle_payload() -> dict:
    return dict(EXAMPLE_VEHICLE)


@pytest.fixture
def test_client(tmp_path):
    test_database_file = tmp_path / "test_vehicles.db"
    test_engine = create_engine(
        f"sqlite:///{test_database_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    open_test_database_session = sessionmaker(bind=test_engine, autoflush=False)
    Base.metadata.create_all(bind=test_engine)

    def get_test_db():
        test_database_session = open_test_database_session()
        try:
            yield test_database_session
        finally:
            test_database_session.close()

    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    test_engine.dispose()
