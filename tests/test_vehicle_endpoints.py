HONDA_VIN = "1HGCM82633A004352"


def create_vehicle(test_client, payload):
    return test_client.post("/vehicle", json=payload)


def test_c1_list_on_empty_table_returns_empty_array(test_client):
    response = test_client.get("/vehicle")

    assert response.status_code == 200
    assert response.json() == []


def test_c2_post_valid_vehicle_returns_201_with_id(test_client, valid_vehicle_payload):
    response = create_vehicle(test_client, valid_vehicle_payload)

    assert response.status_code == 201
    assert response.json() == {"id": 1, **valid_vehicle_payload}
    assert response.headers["Location"] == f"/vehicle/{HONDA_VIN}"


def test_c3_post_lowercase_vin_is_stored_uppercase(test_client, valid_vehicle_payload):
    response = create_vehicle(test_client, {**valid_vehicle_payload, "vin": HONDA_VIN.lower()})

    assert response.status_code == 201
    assert response.json()["vin"] == HONDA_VIN


def test_c4_posted_vehicle_appears_in_list(test_client, valid_vehicle_payload):
    created_vehicle = create_vehicle(test_client, valid_vehicle_payload).json()

    response = test_client.get("/vehicle")

    assert response.status_code == 200
    assert response.json() == [created_vehicle]


def test_c5_list_is_ordered_by_id_not_by_vin(test_client, valid_vehicle_payload):
    create_vehicle(test_client, {**valid_vehicle_payload, "vin": "ZZZ999"})
    create_vehicle(test_client, {**valid_vehicle_payload, "vin": "AAA111"})

    listed_vins = [vehicle["vin"] for vehicle in test_client.get("/vehicle").json()]

    assert listed_vins == ["ZZZ999", "AAA111"]


def test_c6_get_by_vin_returns_the_vehicle(test_client, valid_vehicle_payload):
    created_vehicle = create_vehicle(test_client, valid_vehicle_payload).json()

    response = test_client.get(f"/vehicle/{HONDA_VIN}")

    assert response.status_code == 200
    assert response.json() == created_vehicle


def test_c7_get_with_lowercase_vin_finds_uppercase_vehicle(test_client, valid_vehicle_payload):
    created_vehicle = create_vehicle(test_client, valid_vehicle_payload).json()

    response = test_client.get(f"/vehicle/{HONDA_VIN.lower()}")

    assert response.status_code == 200
    assert response.json() == created_vehicle


def test_c17_put_replaces_vehicle_and_keeps_id(test_client, valid_vehicle_payload):
    created_vehicle = create_vehicle(test_client, valid_vehicle_payload).json()
    replacement_payload = {**valid_vehicle_payload, "horse_power": 250, "model_name": "Civic"}

    response = test_client.put(f"/vehicle/{HONDA_VIN}", json=replacement_payload)

    expected_vehicle = {"id": created_vehicle["id"], **replacement_payload}
    assert response.status_code == 200
    assert response.json() == expected_vehicle
    assert test_client.get(f"/vehicle/{HONDA_VIN}").json() == expected_vehicle


def test_c18_put_with_lowercase_url_vin_and_uppercase_body_vin_succeeds(
    test_client, valid_vehicle_payload
):
    create_vehicle(test_client, valid_vehicle_payload)

    response = test_client.put(f"/vehicle/{HONDA_VIN.lower()}", json=valid_vehicle_payload)

    assert response.status_code == 200
    assert response.json()["vin"] == HONDA_VIN


def test_c23_delete_returns_204_with_empty_body_and_removes_vehicle(
    test_client, valid_vehicle_payload
):
    create_vehicle(test_client, valid_vehicle_payload)

    response = test_client.delete(f"/vehicle/{HONDA_VIN}")

    assert response.status_code == 204
    assert response.content == b""
    assert test_client.get(f"/vehicle/{HONDA_VIN}").status_code == 404


def test_c25_purchase_price_round_trips_exactly(test_client, valid_vehicle_payload):
    create_vehicle(test_client, {**valid_vehicle_payload, "purchase_price": 19999.99})

    response = test_client.get(f"/vehicle/{HONDA_VIN}")

    assert response.json()["purchase_price"] == 19999.99
