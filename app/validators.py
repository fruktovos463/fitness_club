"""Модуль проверки корректности входных данных."""

from datetime import date
from typing import Tuple


class ValidationError(Exception):
    """Ошибка проверки пользовательских данных."""


def validate_name(raw: str, field: str = "ФИО") -> str:
    raw = raw.strip()
    if not raw:
        raise ValidationError(f"Поле «{field}» не может быть пустым")
    if len(raw) > 120:
        raise ValidationError(f"Поле «{field}» слишком длинное (макс. 120)")
    return raw


def validate_phone(raw: str) -> str:
    raw = raw.strip()
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) < 10 or len(digits) > 15:
        raise ValidationError("Телефон должен содержать 10–15 цифр")
    return raw


def validate_date(raw: str, field: str = "дата") -> str:
    raw = raw.strip()
    if not raw:
        raise ValidationError(f"Поле «{field}» не может быть пустым")
    try:
        d = date.fromisoformat(raw)
    except ValueError:
        raise ValidationError(f"Поле «{field}» должно быть в формате YYYY-MM-DD")
    if d.year < 2000 or d.year > 2100:
        raise ValidationError("Год должен быть в диапазоне 2000–2100")
    return d.isoformat()


def validate_date_range(start: str, end: str) -> Tuple[str, str]:
    s = validate_date(start, "дата начала")
    e = validate_date(end, "дата окончания")
    if e < s:
        raise ValidationError("Дата окончания не может быть раньше даты начала")
    return s, e


def validate_visits_total(raw: str) -> int:
    try:
        v = int(str(raw).strip())
    except ValueError:
        raise ValidationError("Количество посещений должно быть целым числом")
    if v <= 0:
        raise ValidationError("Количество посещений должно быть положительным")
    if v > 1000:
        raise ValidationError("Слишком большое количество посещений")
    return v


def validate_price(raw: str) -> float:
    raw = str(raw).strip().replace(",", ".")
    try:
        p = float(raw)
    except ValueError:
        raise ValidationError("Стоимость должна быть числом")
    if p < 0:
        raise ValidationError("Стоимость не может быть отрицательной")
    return round(p, 2)


def validate_id(raw: str, field: str = "ID") -> int:
    try:
        v = int(str(raw).strip())
    except ValueError:
        raise ValidationError(f"Поле «{field}» должно быть целым числом")
    if v <= 0:
        raise ValidationError(f"Поле «{field}» должно быть положительным")
    return v