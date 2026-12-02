class VehicleNotFound(Exception):
    def __init__(self, vin: str):
        super().__init__(f"No vehicle found with VIN {vin}.")


class DuplicateVin(Exception):
    def __init__(self, vin: str):
        super().__init__(f"A vehicle with VIN {vin} already exists.")


class VinMismatch(Exception):
    def __init__(self, url_vin: str, body_vin: str):
        super().__init__(
            f"VIN in the request body ({body_vin}) does not match VIN in the URL ({url_vin})."
        )
