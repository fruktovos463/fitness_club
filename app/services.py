"""Бизнес-логика: учёт абонементов, посещений, контроль сроков."""

from datetime import date
from typing import Dict, List, Optional

from .database import Database
from .validators import (
    validate_date,
    validate_date_range,
    validate_id,
    validate_name,
    validate_phone,
    validate_price,
    validate_visits_total,
)


class FitnessService:
    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
        self.db.init_schema()

    # ---------- Клиенты ----------
    def create_client(self, full_name: str, phone: str) -> int:
        return self.db.add_client(
            validate_name(full_name), validate_phone(phone)
        )

    def list_clients(self):
        return self.db.get_clients()

    def rename_client(self, cid: int, full_name: str, phone: str) -> None:
        self.db.update_client(
            validate_id(cid, "ID клиента"),
            validate_name(full_name),
            validate_phone(phone),
        )

    def remove_client(self, cid: int) -> None:
        self.db.delete_client(validate_id(cid, "ID клиента"))

    # ---------- Абонементы ----------
    def create_membership(self, client_id: int, title: str, start_date: str,
                          end_date: str, visits_total: int, price: float) -> int:
        s, e = validate_date_range(start_date, end_date)
        return self.db.add_membership(
            validate_id(client_id, "ID клиента"),
            validate_name(title, "название абонемента"),
            s, e,
            validate_visits_total(visits_total),
            validate_price(price),
        )

    def list_memberships(self):
        return self.db.get_memberships()

    def edit_membership(self, mid: int, title: str, start_date: str,
                        end_date: str, price: float) -> None:
        s, e = validate_date_range(start_date, end_date)
        self.db.update_membership(
            validate_id(mid, "ID абонемента"),
            validate_name(title, "название абонемента"),
            s, e, validate_price(price),
        )

    def delete_membership(self, mid: int) -> None:
        self.db.delete_membership(validate_id(mid, "ID абонемента"))

    # ---------- Посещения ----------
    def register_visit(self, membership_id: int, visit_date: str,
                       note: str = "") -> int:
        mid = validate_id(membership_id, "ID абонемента")
        d = validate_date(visit_date, "дата посещения")
        memberships = {m["id"]: m for m in self.list_memberships()}
        if mid not in memberships:
            raise ValueError("Абонемент не найден")
        m = memberships[mid]
        if not (m["start_date"] <= d <= m["end_date"]):
            raise ValueError("Дата посещения вне срока действия абонемента")
        if m["visits_left"] <= 0:
            raise ValueError("Закончились оплаченные посещения")
        self.db.decrement_visits(mid)
        return self.db.add_visit(mid, d, note.strip())

    def list_visits(self):
        return self.db.get_visits()

    def delete_visit(self, vid: int) -> None:
        self.db.delete_visit(validate_id(vid, "ID посещения"))

    # ---------- Аналитика ----------
    def active_memberships(self, on_date: Optional[str] = None):
        d = validate_date(on_date) if on_date else date.today().isoformat()
        return [
            m for m in self.list_memberships()
            if m["start_date"] <= d <= m["end_date"] and m["visits_left"] > 0
        ]

    def expiring_soon(self, days: int = 7, on_date: Optional[str] = None):
        today = date.fromisoformat(on_date) if on_date else date.today()
        result = []
        for m in self.list_memberships():
            end = date.fromisoformat(m["end_date"])
            if 0 <= (end - today).days <= days and m["visits_left"] > 0:
                result.append(m)
        return result

    def search_clients(self, keyword: str):
        kw = keyword.strip().lower()
        if not kw:
            return list(self.list_clients())
        return [
            c for c in self.list_clients()
            if kw in c["full_name"].lower() or kw in c["phone"]
        ]

    def filter_memberships(self, memberships, status: str = "all",
                           date_from: Optional[str] = None,
                           date_to: Optional[str] = None):
        today = date.today().isoformat()
        res = list(memberships)
        if status == "active":
            res = [m for m in res
                   if m["start_date"] <= today <= m["end_date"] and m["visits_left"] > 0]
        elif status == "expired":
            res = [m for m in res if m["end_date"] < today]
        elif status == "no_visits":
            res = [m for m in res if m["visits_left"] == 0]
        if date_from:
            res = [m for m in res if m["end_date"] >= date_from]
        if date_to:
            res = [m for m in res if m["start_date"] <= date_to]
        return res

    def sort_memberships(self, memberships, by: str = "end_date",
                         reverse: bool = False):
        key_map = {
            "end_date": lambda m: m["end_date"],
            "start_date": lambda m: m["start_date"],
            "price": lambda m: m["price"],
            "client": lambda m: m["client_name"].lower(),
            "visits_left": lambda m: m["visits_left"],
        }
        if by not in key_map:
            raise ValueError(f"Неизвестный ключ сортировки: {by}")
        return sorted(memberships, key=key_map[by], reverse=reverse)

    def statistics(self) -> Dict[str, float]:
        memberships = self.list_memberships()
        visits = self.list_visits()
        total_income = sum(m["price"] for m in memberships)
        return {
            "clients": len(self.list_clients()),
            "memberships": len(memberships),
            "active": len(self.active_memberships()),
            "visits": len(visits),
            "income": round(total_income, 2),
        }