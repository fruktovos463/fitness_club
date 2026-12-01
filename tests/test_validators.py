import pytest
from app.validators import (
    ValidationError, validate_date, validate_date_range, validate_id,
    validate_name, validate_phone, validate_price, validate_visits_total,
)


def test_validate_name_ok():
    assert validate_name("  Иванов Иван ") == "Иванов Иван"


def test_validate_name_empty():
    with pytest.raises(ValidationError):
        validate_name("   ")


def test_validate_phone_ok():
    assert validate_phone("+7 (999) 123-45-67") == "+7 (999) 123-45-67"


@pytest.mark.parametrize("bad", ["", "123", "abcdefghij"])
def test_validate_phone_bad(bad):
    with pytest.raises(ValidationError):
        validate_phone(bad)


def test_validate_date_ok():
    assert validate_date("2026-12-01") == "2026-12-01"


@pytest.mark.parametrize("bad", ["", "01.12.2026", "2026-13-01", "1999-01-01"])
def test_validate_date_bad(bad):
    with pytest.raises(ValidationError):
        validate_date(bad)


def test_validate_date_range_ok():
    assert validate_date_range("2026-12-01", "2027-01-01") == (
        "2026-12-01", "2027-01-01"
    )


def test_validate_date_range_bad():
    with pytest.raises(ValidationError):
        validate_date_range("2027-01-01", "2026-12-01")


@pytest.mark.parametrize("bad", ["0", "-5", "abc", "5000"])
def test_validate_visits_total_bad(bad):
    with pytest.raises(ValidationError):
        validate_visits_total(bad)


def test_validate_visits_total_ok():
    assert validate_visits_total("12") == 12


def test_validate_price_ok():
    assert validate_price("1500,50") == 1500.50


def test_validate_price_bad():
    with pytest.raises(ValidationError):
        validate_price("-100")


def test_validate_id_ok():
    assert validate_id("7") == 7


@pytest.mark.parametrize("bad", ["0", "-1", "abc"])
def test_validate_id_bad(bad):
    with pytest.raises(ValidationError):
        validate_id(bad)