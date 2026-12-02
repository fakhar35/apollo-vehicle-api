import re

VIN_FORMAT = re.compile(r"^[A-Z0-9]{1,17}$")


def normalize_vin(raw_vin: str) -> str:
    return raw_vin.strip().upper()


def vin_has_valid_format(vin: str) -> bool:
    return VIN_FORMAT.fullmatch(vin) is not None
