from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from vehicle_api.vehicle_errors import DuplicateVin, VehicleNotFound, VinMismatch
from vehicle_api.vehicle_validation import ErrorDetail, ErrorResponse

UNPROCESSABLE_ENTITY_NAME = "Unprocessable Entity"
UNPARSEABLE_BODY_MESSAGE = "Request body could not be parsed as a JSON vehicle object."
FAILED_VALIDATION_MESSAGE = "Vehicle failed validation."
UNEXPECTED_ERROR_MESSAGE = "An unexpected error occurred."
CUSTOM_VALIDATOR_PREFIX = "Value error, "


def http_error_name(status_code: int) -> str:
    if status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
        return UNPROCESSABLE_ENTITY_NAME
    return HTTPStatus(status_code).phrase


def build_error_response(
    status_code: int,
    message: str,
    details: list[ErrorDetail] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    error_body = ErrorResponse(
        status=status_code,
        error=http_error_name(status_code),
        message=message,
        details=details or [],
    )
    return JSONResponse(
        status_code=status_code, content=error_body.model_dump(), headers=headers
    )


def is_body_level_error(validation_error: dict) -> bool:
    return validation_error["type"] == "json_invalid" or tuple(validation_error["loc"]) == ("body",)


def body_could_not_be_parsed(validation_errors: list[dict]) -> bool:
    return any(is_body_level_error(validation_error) for validation_error in validation_errors)


def to_error_details(validation_errors: list[dict]) -> list[ErrorDetail]:
    error_details = []
    for validation_error in validation_errors:
        if is_body_level_error(validation_error):
            field_name = "body"
        else:
            field_name = ".".join(str(location_part) for location_part in validation_error["loc"][1:])
        issue = validation_error["msg"].removeprefix(CUSTOM_VALIDATOR_PREFIX)
        error_details.append(ErrorDetail(field=field_name, issue=issue))
    return error_details


async def handle_request_validation_error(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    validation_errors = list(error.errors())
    if body_could_not_be_parsed(validation_errors):
        return build_error_response(
            HTTPStatus.BAD_REQUEST, UNPARSEABLE_BODY_MESSAGE, to_error_details(validation_errors)
        )
    return build_error_response(
        HTTPStatus.UNPROCESSABLE_ENTITY, FAILED_VALIDATION_MESSAGE, to_error_details(validation_errors)
    )


async def handle_vehicle_not_found(request: Request, error: VehicleNotFound) -> JSONResponse:
    return build_error_response(HTTPStatus.NOT_FOUND, str(error))


async def handle_duplicate_vin(request: Request, error: DuplicateVin) -> JSONResponse:
    return build_error_response(HTTPStatus.CONFLICT, str(error))


async def handle_vin_mismatch(request: Request, error: VinMismatch) -> JSONResponse:
    return build_error_response(
        HTTPStatus.UNPROCESSABLE_ENTITY,
        FAILED_VALIDATION_MESSAGE,
        [ErrorDetail(field="vin", issue=str(error))],
    )


async def handle_http_exception(request: Request, error: StarletteHTTPException) -> JSONResponse:
    return build_error_response(error.status_code, str(error.detail), headers=error.headers)


async def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
    return build_error_response(HTTPStatus.INTERNAL_SERVER_ERROR, UNEXPECTED_ERROR_MESSAGE)


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, handle_request_validation_error)
    app.add_exception_handler(VehicleNotFound, handle_vehicle_not_found)
    app.add_exception_handler(DuplicateVin, handle_duplicate_vin)
    app.add_exception_handler(VinMismatch, handle_vin_mismatch)
    app.add_exception_handler(StarletteHTTPException, handle_http_exception)
    app.add_exception_handler(Exception, handle_unexpected_error)
