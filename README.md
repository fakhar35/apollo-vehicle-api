# Apollo Vehicle API

A small web service for storing vehicles. It lets you create, read, update and delete vehicles through a JSON API. Each vehicle is identified by its VIN (Vehicle Identification Number).

Built with Python, FastAPI, SQLAlchemy and SQLite. Tests use pytest.

## Requirements

- Python 3.11 or newer
- GNU `make`

On Windows, run the commands in Git Bash. If `make` is not installed but MinGW is, use `mingw32-make` instead of `make`.

## Quick start

```bash
make install
make run
```

- `make install` creates a virtual environment in `.venv` and installs the packages from `requirements.txt`.
- `make run` starts the server at http://localhost:8000. The database file `vehicles.db` is created automatically on first start.
- Interactive API docs (you can send requests from the browser): http://localhost:8000/docs

Without `make`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn vehicle_api.server:app --reload
```

`make clean` deletes `.venv`, caches and the local `vehicles.db`.

## Running tests

```bash
make test
```

There are 46 tests:

- **19 unit tests** check the VIN helper and the validation rules on their own.
- **27 component tests** send real HTTP requests through the whole app, down to the database.

Each component test gets its own empty temporary database, so tests never affect each other and your real `vehicles.db` is never touched.

To run one file or one test (on Windows use `.venv/Scripts/python`):

```bash
.venv/bin/python -m pytest tests/test_error_responses.py
.venv/bin/python -m pytest -k c20
```

## Configuration

| Variable | Default | What it does |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./vehicles.db` | Which database to use |

Example: `DATABASE_URL=sqlite:///./other.db make run`

## API

| Method | URL | Success | Possible errors |
|---|---|---|---|
| GET | `/vehicle` | 200, list of all vehicles | |
| POST | `/vehicle` | 201, the new vehicle | 400, 409, 422 |
| GET | `/vehicle/{vin}` | 200, the vehicle | 404 |
| PUT | `/vehicle/{vin}` | 200, the updated vehicle | 400, 404, 422 |
| DELETE | `/vehicle/{vin}` | 204, no body | 404 |

The VIN in the URL is not case-sensitive: `/vehicle/abc123` finds `ABC123`.

### Vehicle JSON

Request body for POST and PUT:

```json
{
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "Silver 4-door sedan, one owner",
  "horse_power": 192,
  "model_name": "Accord",
  "model_year": 2023,
  "purchase_price": 27999.99,
  "fuel_type": "Gasoline"
}
```

Responses contain the same fields plus `id`, the number the system assigns when the vehicle is created:

```json
{
  "id": 1,
  "vin": "1HGCM82633A004352",
  "manufacturer_name": "Honda",
  "description": "Silver 4-door sedan, one owner",
  "horse_power": 192,
  "model_name": "Accord",
  "model_year": 2023,
  "purchase_price": 27999.99,
  "fuel_type": "Gasoline"
}
```

### Examples with curl

List all vehicles:

```bash
curl http://localhost:8000/vehicle
```

Create a vehicle:

```bash
curl -X POST http://localhost:8000/vehicle \
  -H "Content-Type: application/json" \
  -d '{"vin": "1HGCM82633A004352", "manufacturer_name": "Honda", "description": "Silver 4-door sedan, one owner", "horse_power": 192, "model_name": "Accord", "model_year": 2023, "purchase_price": 27999.99, "fuel_type": "Gasoline"}'
```

Get one vehicle:

```bash
curl http://localhost:8000/vehicle/1HGCM82633A004352
```

Update a vehicle (send all fields, not just the changed ones):

```bash
curl -X PUT http://localhost:8000/vehicle/1HGCM82633A004352 \
  -H "Content-Type: application/json" \
  -d '{"vin": "1HGCM82633A004352", "manufacturer_name": "Honda", "description": "Silver 4-door sedan, one owner", "horse_power": 200, "model_name": "Accord", "model_year": 2023, "purchase_price": 27999.99, "fuel_type": "Gasoline"}'
```

Delete a vehicle (`-i` shows the 204 status, since there is no body):

```bash
curl -i -X DELETE http://localhost:8000/vehicle/1HGCM82633A004352
```

### Validation rules

All fields are required and none can be `null`. Unknown fields are rejected. Spaces at the start and end of text fields are removed before checking.

| Field | Rule |
|---|---|
| `vin` | 1 to 17 letters or digits. Stored in uppercase. |
| `manufacturer_name` | Text, 1 to 100 characters |
| `description` | Text, up to 1000 characters. Empty `""` is allowed. |
| `horse_power` | Whole number from 1 to 3000. Must be a real number, so `"250"` (a string) is rejected. |
| `model_name` | Text, 1 to 100 characters |
| `model_year` | Whole number from 1886 to next year. Same rule as `horse_power` for strings. |
| `purchase_price` | 0 or more, at most 2 decimal places, at most 12 digits. A number or a numeric string like `"27999.99"`. |
| `fuel_type` | Text, 1 to 50 characters. Any value is allowed (not a fixed list). |

## Errors

Every error uses the same JSON shape:

```json
{
  "status": 422,
  "error": "Unprocessable Entity",
  "message": "Vehicle failed validation.",
  "details": [
    {"field": "manufacturer_name", "issue": "Input should be a valid string"},
    {"field": "horse_power", "issue": "Input should be a valid integer"}
  ]
}
```

`details` lists every problem at once. It is an empty list for errors that are not about specific fields.

| Status | When |
|---|---|
| 400 Bad Request | The body is not valid JSON, or is not a JSON object (for example `[]`, `"hello"` or an empty body) |
| 404 Not Found | No vehicle with that VIN, or the URL does not exist |
| 405 Method Not Allowed | The URL exists but not with that method (for example PATCH) |
| 409 Conflict | A vehicle with that VIN already exists (in any letter case) |
| 422 Unprocessable Entity | The body is a JSON object but some fields are invalid, or on PUT the VIN in the body does not match the VIN in the URL |
| 500 Internal Server Error | Something unexpected went wrong. No internal details are sent back. |

The body is checked before the VIN is looked up. So a bad body sent to a VIN that does not exist returns 400 or 422, not 404.

## Design decisions

- **`id` and VIN.** Each vehicle gets an auto-increment `id` from the database. URLs use the VIN because that is how people identify a vehicle.
- **Case-insensitive VIN.** VINs are trimmed and uppercased before they are saved or looked up. The database also has a case-insensitive unique index on `vin` as a backup.
- **VIN format.** Only 1 to 17 letters and digits. Real-world VIN rules (exactly 17 characters, no I/O/Q, check digit) are not enforced.
- **Duplicate VIN gives 409.** The app does not check first. It tries to insert and turns the database's unique error into 409. This avoids a race where two requests check at the same time.
- **PUT replaces the whole vehicle.** All fields are required. The `id` never changes and the VIN cannot be changed. PUT does not create a vehicle if the VIN is unknown; it returns 404.
- **DELETE of an unknown VIN gives 404.**
- **Empty description is allowed.** Fuel type is free text.
- **Price.** Kept as `Decimal` in the code (never `float`) and returned as a JSON number. SQLite stores it as a floating-point number internally. That is exact for prices with 2 decimal places and up to 12 digits, but a production database should use a real `NUMERIC` type, for example in Postgres.
- **"Unprocessable Entity".** Python 3.13 renamed status 422 to "Unprocessable Content". The code always uses "Unprocessable Entity" so the output is the same on every Python version.
- **Test warning filter.** Starlette shows a warning that its test client will move from `httpx` to `httpx2`. It does not affect the tests, so `pytest.ini` hides that one warning.

## Project structure

```
apollo-vehicle-api/
├── vehicle_api/
│   ├── server.py
│   ├── settings.py
│   ├── database_connection.py
│   ├── vehicle_table.py
│   ├── vehicle_validation.py
│   ├── vin_helpers.py
│   ├── vehicle_queries.py
│   ├── vehicle_logic.py
│   ├── vehicle_errors.py
│   ├── error_responses.py
│   └── vehicle_endpoints.py
├── tests/
│   ├── conftest.py
│   ├── test_vin_helpers.py
│   ├── test_vehicle_validation.py
│   ├── test_vehicle_endpoints.py
│   └── test_error_responses.py
├── requirements.txt
├── Makefile
└── pytest.ini
```

| File | What it does | Usually called |
|---|---|---|
| `server.py` | Creates the app, adds the endpoints and error handlers, creates the table at startup | app entry point |
| `settings.py` | Reads `DATABASE_URL` | config |
| `database_connection.py` | Database engine, sessions and `get_db` | database setup |
| `vehicle_table.py` | The `vehicle` table | model |
| `vehicle_validation.py` | Request and response JSON shapes and their rules | schemas |
| `vin_helpers.py` | VIN cleanup (trim + uppercase) and format check | helpers |
| `vehicle_queries.py` | Database reads and writes only | repository |
| `vehicle_logic.py` | Business rules (404, duplicate VIN, VIN mismatch) | service layer |
| `vehicle_errors.py` | Plain Python errors used by the logic | domain errors |
| `error_responses.py` | Turns every error into a status code and the JSON error shape | exception handlers |
| `vehicle_endpoints.py` | The 5 routes | controllers / routes |

Each layer only calls the one below it: endpoints → logic → queries → table. Endpoints only deal with HTTP, and the logic does not know about HTTP status codes.

## How to extend

**Add a field**
1. Add the column in `vehicle_table.py`.
2. Add the field and its rule to `VehicleIn`, and the field to `VehicleOut`, in `vehicle_validation.py`.
3. Add the field to the test payloads and add tests for its rule.
4. Delete `vehicles.db` so the table is created again (there are no migrations yet).

**Switch to Postgres**
1. Install a Postgres driver and set `DATABASE_URL`.
2. `NOCASE` only exists in SQLite. Replace it with a unique index on `lower(vin)`.
3. Add Alembic to manage table changes instead of `create_all`.

**Add pagination**
Add `limit` and `offset` query parameters to `GET /vehicle` and pass them to `select_all_vehicles` in `vehicle_queries.py`.

**Make fuel type a fixed list**
Change `fuel_type` in `VehicleIn` from `str` to an `Enum` of allowed values.

## Known limitations

- No authentication.
- No pagination: `GET /vehicle` returns every vehicle.
- No database migrations. The table is created at startup; Alembic would be the next step.
- No Docker setup.
- SQLite allows only one write at a time, so it is not suited to heavy traffic.
- On a 405 response, the `Allow` header lists only the first method for that URL (for example `GET` instead of `GET, PUT, DELETE`). This comes from Starlette, the library under FastAPI.
