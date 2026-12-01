"""Консольный пользовательский интерфейс с интерактивным меню."""

import os
import sys

from .services import FitnessService
from .validators import ValidationError, validate_id

# Включаем поддержку цветов и спецсимволов в Windows
os.system("")

# Цветовые коды ANSI
C_HEADER = "\033[96m"  # Голубой
C_MENU = "\033[93m"    # Желтый
C_OK = "\033[92m"      # Зеленый
C_ERR = "\033[91m"     # Красный
C_TABLE = "\033[94m"   # Синий
C_SELECT = "\033[30;46m" # Черный на голубом (выделение)
C_RESET = "\033[0m"    # Сброс цвета


class ConsoleInterface:
    def __init__(self, service: FitnessService | None = None):
        self.service = service or FitnessService()

    @staticmethod
    def _input(prompt: str) -> str:
        return input(f"{C_MENU}{prompt}{C_RESET}").strip()

    # ---------- ИНТЕРАКТИВНОЕ МЕНЮ ----------
    def _interactive_menu(self) -> str:
        """Отрисовка меню со стрелками. Возвращает выбранный пункт."""
        options = [
            ("1", "Клиенты: список"), ("2", "Клиенты: добавить"),
            ("3", "Клиенты: редактировать"), ("4", "Клиенты: удалить"),
            ("5", "Абонементы: список"), ("6", "Абонементы: добавить"),
            ("7", "Абонементы: редактировать"), ("8", "Абонементы: удалить"),
            ("9", "Отметить посещение"), ("10", "Посещения: список"),
            ("11", "Активные абонементы"), ("12", "Истекают за 7 дней"),
            ("13", "Поиск клиентов"), ("14", "Фильтр абонементов"),
            ("15", "Сортировка абонементов"), ("16", "Статистика"),
            ("0", "Выход")
        ]

        current_idx = 0
        while True:
            # Очистка консоли перед перерисовкой
            os.system('cls' if os.name == 'nt' else 'clear')

            print(f"{C_HEADER}╔══════════════════════════════════════════════════════╗")
            print(f"║          🏋️  ФИТНЕС-КЛУБ: УЧЁТ АБОНЕМЕНТОВ           ║")
            print(f"╠══════════════════════════════════════════════════════╣")

            for i, (key, text) in enumerate(options):
                if i == current_idx:
                    # Выделяем текущий пункт цветом
                    print(f"║  {C_SELECT} ► {key:>2}. {text:<46} {C_RESET} ║")
                else:
                    print(f"║     {C_MENU}{key:>2}.{C_HEADER} {text:<46} ║")

            print(f"╚══════════════════════════════════════════════════════╝{C_RESET}")
            print(f"{C_MENU}Используйте стрелки ↑ ↓ и клавишу Enter для выбора.{C_RESET}")

            # Считываем нажатие клавиши (работает в Windows)
            if os.name == 'nt':
                import msvcrt
                key = msvcrt.getch()
                if key == b'\xe0': # Стрелка
                    key = msvcrt.getch()
                    if key == b'H': # Вверх
                        current_idx = (current_idx - 1) % len(options)
                    elif key == b'P': # Вниз
                        current_idx = (current_idx + 1) % len(options)
                elif key == b'\r': # Enter
                    return options[current_idx][0]
            else:
                # Заглушка для Linux/Mac (если запустите там)
                choice = input(f"Введите номер пункта: ")
                return choice

    # ---------- Вывод таблиц ----------
    def _show_clients(self, rows) -> None:
        if not rows:
            print(f"{C_ERR}Клиентов нет.{C_RESET}")
            return
        print(f"\n{C_TABLE}┌──────┬────────────────────────────────┬───────────────────┐")
        print(f"│  ID  │ ФИО                            │ Телефон           │")
        print(f"├──────┼────────────────────────────────┼───────────────────┤{C_RESET}")
        for c in rows:
            print(f"{C_TABLE}│{C_RESET} {c['id']:>4} {C_TABLE}│{C_RESET} {c['full_name']:<30} {C_TABLE}│{C_RESET} {c['phone']:<17} {C_TABLE}│{C_RESET}")
        print(f"{C_TABLE}└──────┴────────────────────────────────┴───────────────────┘{C_RESET}")

    def _show_memberships(self, rows) -> None:
        if not rows:
            print(f"{C_ERR}Абонементов нет.{C_RESET}")
            return
        print(f"\n{C_TABLE}┌─────┬──────────────────────┬─────────────────┬────────────┬────────────┬──────┬──────────┐")
        print(f"│ ID  │ Клиент               │ Название        │ С          │ По         │ Ост. │ Цена     │")
        print(f"├─────┼──────────────────────┼─────────────────┼────────────┼────────────┼──────┼──────────┤{C_RESET}")
        for m in rows:
            print(f"{C_TABLE}│{C_RESET} {m['id']:>3} {C_TABLE}│{C_RESET} {m['client_name']:<20} {C_TABLE}│{C_RESET} {m['title']:<15} {C_TABLE}│{C_RESET} {m['start_date']:<10} {C_TABLE}│{C_RESET} {m['end_date']:<10} {C_TABLE}│{C_RESET} {m['visits_left']:>4} {C_TABLE}│{C_RESET} {m['price']:>8.2f} {C_TABLE}│{C_RESET}")
        print(f"{C_TABLE}└─────┴──────────────────────┴─────────────────┴────────────┴────────────┴──────┴──────────┘{C_RESET}")

    def _show_visits(self, rows) -> None:
        if not rows:
            print(f"{C_ERR}Посещений нет.{C_RESET}")
            return
        print(f"\n{C_TABLE}┌──────┬────────────┬──────────────────────┬─────────────────┬──────────────────────┐")
        print(f"│  ID  │ Дата       │ Клиент               │ Абонемент       │ Комментарий          │")
        print(f"├──────┼────────────┼──────────────────────┼─────────────────┼──────────────────────┤{C_RESET}")
        for v in rows:
            print(f"{C_TABLE}│{C_RESET} {v['id']:>4} {C_TABLE}│{C_RESET} {v['visit_date']:<10} {C_TABLE}│{C_RESET} {v['client_name']:<20} {C_TABLE}│{C_RESET} {v['membership_title']:<15} {C_TABLE}│{C_RESET} {(v['note'] or ''):<20} {C_TABLE}│{C_RESET}")
        print(f"{C_TABLE}└──────┴────────────┴──────────────────────┴─────────────────┴──────────────────────┘{C_RESET}")

    # ---------- Команды ----------
    def list_clients(self):
        self._show_clients(self.service.list_clients())
        input(f"\n{C_MENU}Нажмите Enter, чтобы вернуться в меню...{C_RESET}")

    def list_memberships(self):
        self._show_memberships(self.service.list_memberships())
        input(f"\n{C_MENU}Нажмите Enter, чтобы вернуться в меню...{C_RESET}")

    def list_visits(self):
        self._show_visits(self.service.list_visits())
        input(f"\n{C_MENU}Нажмите Enter, чтобы вернуться в меню...{C_RESET}")

    def add_client(self) -> None:
        try:
            name = self._input("ФИО: ")
            phone = self._input("Телефон: ")
            self.service.create_client(name, phone)
            print(f"{C_OK}✔ Клиент успешно добавлен.{C_RESET}")
        except ValidationError as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def edit_client(self) -> None:
        self._show_clients(self.service.list_clients())
        try:
            cid = validate_id(self._input("ID клиента: "))
            name = self._input("Новое ФИО: ")
            phone = self._input("Новый телефон: ")
            self.service.rename_client(cid, name, phone)
            print(f"{C_OK}✔ Клиент обновлён.{C_RESET}")
        except ValidationError as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def delete_client(self) -> None:
        self._show_clients(self.service.list_clients())
        try:
            cid = validate_id(self._input("ID клиента для удаления: "))
            self.service.remove_client(cid)
            print(f"{C_OK}✔ Клиент удалён.{C_RESET}")
        except ValidationError as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def add_membership(self) -> None:
        self._show_clients(self.service.list_clients())
        try:
            client_id = validate_id(self._input("ID клиента: "))
            title = self._input("Название абонемента: ")
            start = self._input("Дата начала (YYYY-MM-DD): ")
            end = self._input("Дата окончания (YYYY-MM-DD): ")
            total = self._input("Количество посещений: ")
            price = self._input("Стоимость: ")
            self.service.create_membership(client_id, title, start, end, total, price)
            print(f"{C_OK}✔ Абонемент добавлен.{C_RESET}")
        except ValidationError as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def edit_membership(self) -> None:
        self._show_memberships(self.service.list_memberships())
        try:
            mid = validate_id(self._input("ID абонемента: "))
            title = self._input("Название: ")
            start = self._input("Дата начала (YYYY-MM-DD): ")
            end = self._input("Дата окончания (YYYY-MM-DD): ")
            price = self._input("Стоимость: ")
            self.service.edit_membership(mid, title, start, end, price)
            print(f"{C_OK}✔ Абонемент обновлён.{C_RESET}")
        except ValidationError as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def delete_membership(self) -> None:
        self._show_memberships(self.service.list_memberships())
        try:
            mid = validate_id(self._input("ID абонемента для удаления: "))
            self.service.delete_membership(mid)
            print(f"{C_OK}✔ Абонемент удалён.{C_RESET}")
        except (ValidationError, ValueError) as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def register_visit(self) -> None:
        self._show_memberships(self.service.list_memberships())
        try:
            mid = validate_id(self._input("ID абонемента: "))
            d = self._input("Дата посещения (YYYY-MM-DD): ")
            note = self._input("Комментарий (необязательно): ")
            self.service.register_visit(mid, d, note)
            print(f"{C_OK}✔ Посещение отмечено, баланс обновлен!{C_RESET}")
        except (ValidationError, ValueError) as e:
            print(f"{C_ERR}✖ Ошибка: {e}{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def active(self) -> None:
        print(f"{C_HEADER}--- АКТИВНЫЕ АБОНЕМЕНТЫ ---{C_RESET}")
        self._show_memberships(self.service.active_memberships())
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def expiring(self) -> None:
        print(f"{C_HEADER}--- ИСТЕКАЮТ В БЛИЖАЙШИЕ 7 ДНЕЙ ---{C_RESET}")
        self._show_memberships(self.service.expiring_soon(7))
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def search(self) -> None:
        kw = self._input("Ключевое слово (ФИО/телефон): ")
        print(f"{C_HEADER}--- РЕЗУЛЬТАТЫ ПОИСКА ---{C_RESET}")
        self._show_clients(self.service.search_clients(kw))
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def filter_m(self) -> None:
        print(f"{C_MENU}Статус: 1 — активные, 2 — просроченные, 3 — без посещений, 0 — все{C_RESET}")
        status = {"1": "active", "2": "expired", "3": "no_visits"}.get(self._input("Выбор: "), "all")
        date_from = self._input("Дата окончания не раньше (пусто — без огр.): ") or None
        date_to = self._input("Дата начала не позже (пусто — без огр.): ") or None
        res = self.service.filter_memberships(
            self.service.list_memberships(), status=status, date_from=date_from, date_to=date_to
        )
        self._show_memberships(res)
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def sort_m(self) -> None:
        print(f"{C_MENU}Сортировать по: 1 — дате окончания, 2 — дате начала, 3 — цене, 4 — клиенту, 5 — остатку посещений{C_RESET}")
        key = {"1": "end_date", "2": "start_date", "3": "price", "4": "client", "5": "visits_left"}.get(self._input("Выбор: "), "end_date")
        rev = self._input("По убыванию? (y/n): ").lower() == "y"
        res = self.service.sort_memberships(self.service.list_memberships(), by=key, reverse=rev)
        self._show_memberships(res)
        input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")

    def stats(self) -> None:
        s = self.service.statistics()
        print(f"\n{C_HEADER}╔══════════════════ СТАТИСТИКА ══════════════════╗")
        print(f"║ Клиентов:                {s['clients']:>20} ║")
        print(f"║ Абонементов:             {s['memberships']:>20} ║")
        print(f"║ Активных абонементов:    {s['active']:>20} ║")
        print(f"║ Всего посещений:         {s['visits']:>20} ║")
        print(f"║ Суммарная выручка:       {s['income']:>20.2f} ║")
        print(f"╚════════════════════════════════════════════════╝{C_RESET}")
        input(f"\n{C_MENU}Нажмите Enter, чтобы вернуться в меню...{C_RESET}")

    # ---------- Главный цикл ----------
    def run(self) -> None:
        actions = {
            "1": self.list_clients, "2": self.add_client,
            "3": self.edit_client, "4": self.delete_client,
            "5": self.list_memberships, "6": self.add_membership,
            "7": self.edit_membership, "8": self.delete_membership,
            "9": self.register_visit, "10": self.list_visits,
            "11": self.active, "12": self.expiring,
            "13": self.search, "14": self.filter_m,
            "15": self.sort_m, "16": self.stats,
        }

        while True:
            choice = self._interactive_menu()

            if choice == "0":
                print(f"\n{C_OK}До свидания! Хорошей тренировки!{C_RESET}")
                break

            action = actions.get(choice)
            if action:
                os.system('cls' if os.name == 'nt' else 'clear')
                try:
                    action()
                except Exception as e:
                    print(f"{C_ERR}✖ Непредвиденная ошибка: {e}{C_RESET}")
                    input(f"\n{C_MENU}Нажмите Enter...{C_RESET}")