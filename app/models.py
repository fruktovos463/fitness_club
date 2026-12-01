"""Классы-модели данных (ООП)."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Client:
    """Клиент фитнес-клуба."""
    id: Optional[int]
    full_name: str
    phone: str

    def __post_init__(self):
        if not self.full_name or not self.full_name.strip():
            raise ValueError("ФИО клиента не может быть пустым")
        if not self.phone or not self.phone.strip():
            raise ValueError("Телефон не может быть пустым")

    def __str__(self) -> str:
        return f"#{self.id} {self.full_name} ({self.phone})"


@dataclass
class Membership:
    """Абонемент клиента."""
    id: Optional[int]
    client_id: int
    title: str
    start_date: str        # YYYY-MM-DD
    end_date: str          # YYYY-MM-DD
    visits_total: int
    price: float
    visits_left: int = 0

    def __post_init__(self):
        try:
            start = date.fromisoformat(self.start_date)
            end = date.fromisoformat(self.end_date)
        except ValueError:
            raise ValueError("Даты должны быть в формате YYYY-MM-DD")
        if end < start:
            raise ValueError("Дата окончания не может быть раньше даты начала")
        if self.visits_total <= 0:
            raise ValueError("Количество посещений должно быть положительным")
        if self.price < 0:
            raise ValueError("Стоимость не может быть отрицательной")

    def is_active(self, on_date: Optional[str] = None) -> bool:
        """Проверка срока действия абонемента на дату."""
        today = date.fromisoformat(on_date) if on_date else date.today()
        start = date.fromisoformat(self.start_date)
        end = date.fromisoformat(self.end_date)
        return start <= today <= end and self.visits_left > 0

    def days_left(self, on_date: Optional[str] = None) -> int:
        today = date.fromisoformat(on_date) if on_date else date.today()
        end = date.fromisoformat(self.end_date)
        return max((end - today).days, 0)


@dataclass
class Visit:
    """Факт посещения клиентом занятия по абонементу."""
    id: Optional[int]
    membership_id: int
    visit_date: str        # YYYY-MM-DD
    note: str = ""

    def __post_init__(self):
        try:
            date.fromisoformat(self.visit_date)
        except ValueError:
            raise ValueError("Дата посещения должна быть в формате YYYY-MM-DD")