import pytest

HONDA_VIN = "1HGCM82633A004352"
ERROR_BODY_KEYS = {"status", "error", "message", "details"}
REMOVE_FIELD = object()


def create_vehicle(test_client, payload):
    return test_client.post("/vehicle", json=payload)


def assert_error_body(response, expected_status, expected_error_name) -> dict:
    assert response.status_code == expected_status
    error_body = response.json()
    assert set(error_body) == ERROR_BODY_KEYS
    assert error_body["status"] == expected_status
    assert error_body["error"] == expected_error_name
    return error_body


def test_c8_get_unknown_vin_returns_404(test_client):
    response = test_client.get("/vehicle/NOPE123")

    assert_error_body(response, 404, "Not Found")


def test_c9_post_duplicate_vin_same_case_returns_409(test_client, valid_vehicle_payload):
    first_response = create_vehicle(test_client, valid_vehicle_payload)
    second_response = create_vehicle(test_client, valid_vehicle_payload)

    assert first_response.status_code == 201
    assert_error_body(second_response, 409, "Conflict")


def test_c10_post_duplicate_vin_different_case_returns_409_and_keeps_one(
    test_client, valid_vehicle_payload
):
    create_vehicle(test_client, {**valid_vehicle_payload, "vin": "abc123"})

    response = create_vehicle(test_client, {**valid_vehicle_payload, "vin": "ABC123"})

    assert_error_body(response, 409, "Conflict")
    assert len(test_client.get("/vehicle").json()) == 1


@pytest.mark.parametrize(
    "method, url, raw_body",
    [
        pytest.param("POST", "/vehicle", '{"vin": ', id="C11-post-broken-json"),
        pytest.param("POST", "/vehicle", "[]", id="C12-post-json-array"),
        pytest.param("POST", "/vehicle", '"hello"', id="C13-post-json-string"),
        pytest.param("POST", "/vehicle", "", id="C14-post-empty-body"),
        pytest.param("PUT", f"/vehicle/{HONDA_VIN}", '{"vin": ', id="C21-put-broken-json"),
    ],
)
def test_unparseable_body_returns_400(test_client, method, url, raw_body):
    response = test_client.request(
        method, url, content=raw_body, headers={"Content-Type": "application/json"}
    )

    error_body = assert_error_body(response, 400, "Bad Request")
    assert error_body["details"][0]["field"] == "body"


@pytest.mark.parametrize(
    "method, url, broken_field, broken_value",
    [
        pytest.param("POST", "/vehicle", "model_year", REMOVE_FIELD, id="C15-post-missing-model-year"),
        pytest.param("PUT", f"/vehicle/{HONDA_VIN}", "fuel_type", None, id="C22-put-null-fuel-type"),
    ],
)
def test_invalid_body_returns_422_naming_the_field(
    test_client, valid_vehicle_payload, method, url, broken_field, broken_value
):
    create_vehicle(test_client, valid_vehicle_payload)
    invalid_payload = dict(valid_vehicle_payload)
    if broken_value is REMOVE_FIELD:
        del invalid_payload[broken_field]
    else:
        invalid_payload[broken_field] = broken_value

    response = test_client.request(method, url, json=invalid_payload)

    error_body = assert_error_body(response, 422, "Unprocessable Entity")
    assert [detail["field"] for detail in error_body["details"]] == [broken_field]


def test_c16_three_invalid_fields_are_all_reported(test_client, valid_vehicle_payload):
    invalid_payload = {
        **valid_vehicle_payload,
        "manufacturer_name": None,
        "horse_power": "abc",
        "purchase_price": -1,
    }

    response = create_vehicle(test_client, invalid_payload)

    error_body = assert_error_body(response, 422, "Unprocessable Entity")
    reported_fields = [detail["field"] for detail in error_body["details"]]
    assert sorted(reported_fields) == ["horse_power", "manufacturer_name", "purchase_price"]


def test_c19_put_unknown_vin_returns_404(test_client, valid_vehicle_payload):
    response = test_client.put("/vehicle/NOPE123", json={**valid_vehicle_payload, "vin": "NOPE123"})

    assert_error_body(response, 404, "Not Found")


def test_c20_put_with_mismatched_vin_returns_422_and_leaves_record_unchanged(
    test_client, valid_vehicle_payload
):
    created_vehicle = create_vehicle(test_client, valid_vehicle_payload).json()

    response = test_client.put(
        f"/vehicle/{HONDA_VIN}", json={**valid_vehicle_payload, "vin": "AAA111"}
    )

    error_body = assert_error_body(response, 422, "Unprocessable Entity")
    assert [detail["field"] for detail in error_body["details"]] == ["vin"]
    assert test_client.get(f"/vehicle/{HONDA_VIN}").json() == created_vehicle


def test_c24_delete_unknown_vin_returns_404(test_client):
    response = test_client.delete("/vehicle/NOPE123")

    assert_error_body(response, 404, "Not Found")


def test_c26_unknown_url_returns_404_in_our_error_shape(test_client):
    response = test_client.get("/vehicles")

    assert_error_body(response, 404, "Not Found")


def test_c27_unsupported_method_returns_405_in_our_error_shape(test_client):
    response = test_client.patch("/vehicle/X")

    assert_error_body(response, 405, "Method Not Allowed")
