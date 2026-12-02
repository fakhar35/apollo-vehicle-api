from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator
from vehicle_api.vin_helpers import normalize_vin, vin_has_valid_format

EARLIEST_MODEL_YEAR = 1886


#this class is validating the json for vehicle in

class VehicleIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    vin: str
    manufacturer_name: str = Field(min_length=1, max_length=100)
    description: str = Field(max_length=1000)
    horse_power: int = Field(strict=True, ge=1, le=3000)
    model_name: str = Field(min_length=1, max_length=100)
    model_year: int = Field(strict=True, ge=EARLIEST_MODEL_YEAR)
    purchase_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    fuel_type: str = Field(min_length=1, max_length=50)

    @field_validator("vin")

    @classmethod
    def normalize_and_check_vin(cls, vin: str) -> str:
        normalized_vin = normalize_vin(vin)
        if not vin_has_valid_format(normalized_vin):
            raise ValueError("VIN must be letters or digits of 1 to 17 length")
        return normalized_vin

    @field_validator("model_year")

    @classmethod
    def model_year_not_too_far_in_future(cls, model_year: int) -> int:
        latest_allowed_model_year = date.today().year + 1
        if model_year > latest_allowed_model_year:
            raise ValueError(f"model_year must be {latest_allowed_model_year} or earlier")
        return model_year


#this class is for validating the vehicle out, this would be utilized in testing
class VehicleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vin: str
    manufacturer_name: str
    description: str
    horse_power: int
    model_name: str
    model_year: int
    purchase_price: Decimal
    fuel_type: str

    @field_serializer("purchase_price")

    def purchase_price_as_json_number(self, purchase_price: Decimal) -> float:
        return float(purchase_price)


class ErrorDetail(BaseModel):
    field: str
    issue: str


class ErrorResponse(BaseModel):
    status: int
    error: str
    message: str
    details: list[ErrorDetail]
