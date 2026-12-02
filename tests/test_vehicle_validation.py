import json
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from vehicle_api.vehicle_validation import VehicleIn

VALID_VEHICLE_PAYLOAD = {
    "vin": "1HGCM82633A004352",
    "manufacturer_name": "Honda",
    "description": "Silver 4-door sedan, one owner",
    "horse_power": 192,
    "model_name": "Accord",
    "model_year": 2023,
    "purchase_price": 27999.99,
    "fuel_type": "Gasoline",
}



#test for json that is being sent or recieved via API, these testes are just validating the json format 

def validate_payload(payload: dict) -> VehicleIn:
    return VehicleIn.model_validate_json(json.dumps(payload))


def payload_with(**changed_fields) -> dict:
    return {**VALID_VEHICLE_PAYLOAD, **changed_fields}


def validation_errors_for(payload: dict) -> list[tuple[tuple, str]]:
    with pytest.raises(ValidationError) as raised_error:
        validate_payload(payload)
    return [(error["loc"], error["type"]) for error in raised_error.value.errors()]


def test_u4_valid_payload_passes_and_vin_is_uppercased():
    validated_vehicle = validate_payload(payload_with(vin="1hgcm82633a004352"))

    assert validated_vehicle.model_dump() == {
        **VALID_VEHICLE_PAYLOAD,
        "vin": "1HGCM82633A004352",
        "purchase_price": Decimal("27999.99"),
    }


def test_u5_missing_manufacturer_name_is_rejected():
    payload_without_manufacturer_name = {
        field: value
        for field, value in VALID_VEHICLE_PAYLOAD.items()
        if field != "manufacturer_name"
    }

    assert validation_errors_for(payload_without_manufacturer_name) == [
        (("manufacturer_name",), "missing")
    ]


def test_u6_null_fuel_type_is_rejected():
    assert validation_errors_for(payload_with(fuel_type=None)) == [
        (("fuel_type",), "string_type")
    ]


def test_u7_non_numeric_horse_power_is_rejected():
    assert validation_errors_for(payload_with(horse_power="abc")) == [
        (("horse_power",), "int_type")
    ]


def test_u8_horse_power_as_numeric_string_is_rejected_by_strict_mode():
    assert validation_errors_for(payload_with(horse_power="250")) == [
        (("horse_power",), "int_type")
    ]


@pytest.mark.parametrize("too_small_horse_power", [0, -5])
def test_u9_horse_power_below_1_is_rejected(too_small_horse_power):
    assert validation_errors_for(payload_with(horse_power=too_small_horse_power)) == [
        (("horse_power",), "greater_than_equal")
    ]


@pytest.mark.parametrize(
    "out_of_range_model_year, expected_error_type",
    [
        (1885, "greater_than_equal"),
        (date.today().year + 2, "value_error"),
    ],
)
def test_u10_model_year_outside_allowed_range_is_rejected(
    out_of_range_model_year, expected_error_type
):
    assert validation_errors_for(payload_with(model_year=out_of_range_model_year)) == [
        (("model_year",), expected_error_type)
    ]


def test_u11_negative_purchase_price_is_rejected():
    assert validation_errors_for(payload_with(purchase_price=-1)) == [
        (("purchase_price",), "greater_than_equal")
    ]


def test_u12_purchase_price_with_more_than_2_decimal_places_is_rejected():
    assert validation_errors_for(payload_with(purchase_price=19.999)) == [
        (("purchase_price",), "decimal_max_places")
    ]


def test_u13_empty_description_is_accepted():
    validated_vehicle = validate_payload(payload_with(description=""))

    assert validated_vehicle.description == ""


def test_u14_unknown_field_is_rejected():
    assert validation_errors_for(payload_with(horsepower=192)) == [
        (("horsepower",), "extra_forbidden")
    ]


def test_u15_whitespace_only_manufacturer_name_is_rejected():
    assert validation_errors_for(payload_with(manufacturer_name="   ")) == [
        (("manufacturer_name",), "string_too_short")
    ]
