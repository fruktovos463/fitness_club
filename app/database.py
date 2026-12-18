"""Модуль доступа к данным (SQLite)."""

import os
import sqlite3
from contextlib import contextmanager
from typing import List, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "fitness.db")


class Database:
    """Обёртка над SQLite: соединение, схема, базовые запросы."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = os.path.abspath(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS clients (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    phone     TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS memberships (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id    INTEGER NOT NULL,
                    title        TEXT NOT NULL,
                    start_date   TEXT NOT NULL,
                    end_date     TEXT NOT NULL,
                    visits_total INTEGER NOT NULL CHECK (visits_total > 0),
                    visits_left  INTEGER NOT NULL CHECK (visits_left >= 0),
                    price        REAL NOT NULL CHECK (price >= 0),
                    FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS visits (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    membership_id INTEGER NOT NULL,
                    visit_date    TEXT NOT NULL,
                    note          TEXT DEFAULT '',
                    FOREIGN KEY (membership_id) REFERENCES memberships (id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_visits_date
                    ON visits (visit_date);
                """
            )

    # ---------- Клиенты ----------
    def add_client(self, full_name: str, phone: str) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO clients (full_name, phone) VALUES (?, ?)",
                (full_name, phone),
            )
            return cur.lastrowid

    def get_clients(self) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM clients ORDER BY full_name"
            ).fetchall()

    def update_client(self, cid: int, full_name: str, phone: str) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE clients SET full_name = ?, phone = ? WHERE id = ?",
                (full_name, phone, cid),
            )

    def delete_client(self, cid: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM clients WHERE id = ?", (cid,))

    # ---------- Абонементы ----------
    def add_membership(self, client_id: int, title: str, start_date: str,
                       end_date: str, visits_total: int, price: float) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO memberships "
                "(client_id, title, start_date, end_date, visits_total, visits_left, price) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (client_id, title, start_date, end_date, visits_total,
                 visits_total, price),
            )
            return cur.lastrowid

    def get_memberships(self) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                """
                SELECT m.*, c.full_name AS client_name, c.phone AS client_phone
                FROM memberships m
                JOIN clients c ON m.client_id = c.id
                ORDER BY m.end_date DESC
                """
            ).fetchall()

    def update_membership(self, mid: int, title: str, start_date: str,
                          end_date: str, price: float) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE memberships SET title=?, start_date=?, end_date=?, price=? "
                "WHERE id=?",
                (title, start_date, end_date, price, mid),
            )

    def delete_membership(self, mid: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM memberships WHERE id = ?", (mid,))

    def decrement_visits(self, mid: int) -> None:
        with self.connect() as conn:
            conn.execute(
                "UPDATE memberships SET visits_left = visits_left - 1 "
                "WHERE id = ? AND visits_left > 0",
                (mid,),
            )

    # ---------- Посещения ----------
    def register_visit(self, membership_id: int, visit_date: str, note: str = "") -> int:
        """Списывает посещение и создаёт запись в одной транзакции."""
        with self.connect() as conn:
            cur = conn.execute(
                "UPDATE memberships SET visits_left = visits_left - 1 "
                "WHERE id = ? AND visits_left > 0 "
                "AND start_date <= ? AND end_date >= ?",
                (membership_id, visit_date, visit_date),
            )
            if cur.rowcount != 1:
                row = conn.execute(
                    "SELECT start_date, end_date, visits_left FROM memberships WHERE id = ?",
                    (membership_id,),
                ).fetchone()
                if row is None:
                    raise ValueError("Абонемент не найден")
                if not (row["start_date"] <= visit_date <= row["end_date"]):
                    raise ValueError("Дата посещения вне срока действия абонемента")
                raise ValueError("Закончились оплаченные посещения")
            cur = conn.execute(
                "INSERT INTO visits (membership_id, visit_date, note) VALUES (?, ?, ?)",
                (membership_id, visit_date, note),
            )
            return cur.lastrowid

    def add_visit(self, membership_id: int, visit_date: str, note: str = "") -> int:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO visits (membership_id, visit_date, note) VALUES (?, ?, ?)",
                (membership_id, visit_date, note),
            )
            return cur.lastrowid

    def get_visits(self) -> List[sqlite3.Row]:
        with self.connect() as conn:
            return conn.execute(
                """
                SELECT v.*, m.title AS membership_title, c.full_name AS client_name
                FROM visits v
                JOIN memberships m ON v.membership_id = m.id
                JOIN clients c ON m.client_id = c.id
                ORDER BY v.visit_date DESC, v.id DESC
                """
            ).fetchall()

    def delete_visit(self, vid: int) -> None:
        """Удаляет посещение и возвращает списанное посещение в абонемент."""
        with self.connect() as conn:
            row = conn.execute(
                "SELECT membership_id FROM visits WHERE id = ?", (vid,)
            ).fetchone()
            if row is None:
                return
            conn.execute("DELETE FROM visits WHERE id = ?", (vid,))
            conn.execute(
                "UPDATE memberships SET visits_left = visits_left + 1 WHERE id = ?",
                (row["membership_id"],),
            )