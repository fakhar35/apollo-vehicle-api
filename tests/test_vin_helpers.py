import pytest

from vehicle_api.vin_helpers import normalize_vin, vin_has_valid_format


def test_u1_normalize_vin_trims_whitespace_and_uppercases():
    assert normalize_vin(" abc123 ") == "ABC123"


@pytest.mark.parametrize("vin_with_symbol", ["ABC-123", "ABC 123", "ABC_123"])
def test_u2_vin_with_symbols_is_rejected(vin_with_symbol):
    assert vin_has_valid_format(vin_with_symbol) is False


def test_u3_vin_longer_than_17_characters_is_rejected():
    assert vin_has_valid_format("A" * 18) is False
