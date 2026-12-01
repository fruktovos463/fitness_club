"""Графический интерфейс приложения в стиле Discord."""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from .services import FitnessService
from .validators import ValidationError

# Цветовая палитра Discord
DISCORD_BG = "#313338"        # Основной фон (серый)
DISCORD_SIDEBAR = "#2b2d31"   # Боковая панель (темнее)
DISCORD_HEADER = "#1e1f22"    # Верхняя панель (самая темная)
DISCORD_TEXT = "#dbdee1"      # Основной текст (светло-серый)
DISCORD_MUTED = "#949ba4"     # Второстепенный текст
DISCORD_BLURPLE = "#5865F2"   # Акцентный синий (Blurple)
DISCORD_BLURPLE_HOVER = "#4752c4" # Кнопка при наведении
DISCORD_GREEN = "#23a55a"     # Зеленый (успех)
DISCORD_RED = "#da373c"       # Красный (ошибка)


class FitnessApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.service = FitnessService()
        self.title("Fitness Club — Discord Style")
        self.geometry("1050x650")

        self.style = ttk.Style(self)
        self._apply_discord_theme()
        self._build_ui()

    def _apply_discord_theme(self):
        """Настройка стилей под Discord."""
        self.style.theme_use("clam")
        self.configure(bg=DISCORD_BG)

        # Общие настройки
        self.style.configure(".", background=DISCORD_BG, foreground=DISCORD_TEXT, font=("Segoe UI", 10))

        # Фреймы
        self.style.configure("TFrame", background=DISCORD_BG)
        self.style.configure("Sidebar.TFrame", background=DISCORD_SIDEBAR)
        self.style.configure("Header.TFrame", background=DISCORD_HEADER)

        # Текст
        self.style.configure("TLabel", background=DISCORD_BG, foreground=DISCORD_TEXT)
        self.style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"), foreground="#ffffff")
        self.style.configure("Muted.TLabel", foreground=DISCORD_MUTED)

        # Кнопки (Blurple)
        self.style.configure("Accent.TButton",
                             background=DISCORD_BLURPLE,
                             foreground="#ffffff",
                             font=("Segoe UI", 10, "bold"),
                             borderwidth=0)
        self.style.map("Accent.TButton",
                       background=[("active", DISCORD_BLURPLE_HOVER)])

        # Обычные кнопки (серые)
        self.style.configure("TButton",
                             background=DISCORD_SIDEBAR,
                             foreground=DISCORD_TEXT,
                             borderwidth=0)
        self.style.map("TButton",
                       background=[("active", DISCORD_BG)])

        # Поля ввода
        self.style.configure("TEntry",
                             fieldbackground=DISCORD_HEADER,
                             foreground="#ffffff",
                             insertcolor="#ffffff",
                             borderwidth=0)

        # Таблицы (Treeview) как каналы Discord
        self.style.configure("Treeview",
                             background=DISCORD_BG,
                             foreground=DISCORD_TEXT,
                             fieldbackground=DISCORD_BG,
                             rowheight=30,
                             font=("Segoe UI", 10),
                             borderwidth=0)
        self.style.configure("Treeview.Heading",
                             background=DISCORD_BG,
                             foreground=DISCORD_MUTED,
                             font=("Segoe UI", 10, "bold"),
                             borderwidth=0)
        self.style.map("Treeview",
                       background=[("selected", DISCORD_HEADER)],
                       foreground=[("selected", "#ffffff")])

        # Вкладки (Стилизуем как боковую панель)
        self.style.configure("TNotebook", background=DISCORD_SIDEBAR, borderwidth=0)
        self.style.configure("TNotebook.Tab",
                             background=DISCORD_SIDEBAR,
                             foreground=DISCORD_MUTED,
                             padding=[20, 12],
                             font=("Segoe UI", 11))
        self.style.map("TNotebook.Tab",
                       background=[("selected", DISCORD_BG)],
                       foreground=[("selected", "#ffffff")])

    def _build_ui(self):
        # Настраиваем сетку для окна
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew")

        # --- Вкладка 1: Клиенты ---
        self.tab_clients = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_clients, text="👥 Клиенты")
        self._build_clients_tab()

        # --- Вкладка 2: Абонементы ---
        self.tab_memberships = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_memberships, text="🎫 Абонементы")
        self._build_memberships_tab()

        # --- Вкладка 3: Посещения ---
        self.tab_visits = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_visits, text="🏃 Посещения")
        self._build_visits_tab()

        # --- Вкладка 4: Статистика ---
        self.tab_stats = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_stats, text="📊 Статистика")
        self._build_stats_tab()

    # ================= КЛИЕНТЫ =================
    def _build_clients_tab(self):
        # Верхняя панель (как в Discord, где отображается имя канала)
        header = ttk.Frame(self.tab_clients, style="Header.TFrame", padding=(15, 10))
        header.pack(fill="x")
        ttk.Label(header, text="# клиенты", style="Header.TLabel", background=DISCORD_HEADER).pack(side="left")

        frame = ttk.Frame(self.tab_clients, padding=20)
        frame.pack(fill="both", expand=True)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(0, 15))
        ttk.Button(btn_frame, text="➕ Добавить клиента", style="Accent.TButton", command=self._add_client).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="🔄 Обновить", command=self._load_clients).pack(side="left")

        self.tree_clients = ttk.Treeview(frame, columns=("ID", "ФИО", "Телефон"), show="headings")
        self.tree_clients.heading("ID", text="ID")
        self.tree_clients.heading("ФИО", text="ФИО")
        self.tree_clients.heading("Телефон", text="Телефон")
        self.tree_clients.column("ID", width=50, anchor="center")
        self.tree_clients.column("ФИО", width=300)
        self.tree_clients.column("Телефон", width=150)
        self.tree_clients.pack(fill="both", expand=True)
        self._load_clients()

    def _load_clients(self):
        for item in self.tree_clients.get_children():
            self.tree_clients.delete(item)
        for c in self.service.list_clients():
            self.tree_clients.insert("", "end", values=(c["id"], c["full_name"], c["phone"]))

    def _add_client(self):
        dialog = tk.Toplevel(self)
        dialog.title("Новый клиент")
        dialog.geometry("350x250")
        dialog.grab_set()
        dialog.configure(bg=DISCORD_BG)

        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="ФИО клиента:").pack(anchor="w")
        name_entry = ttk.Entry(frame, width=35)
        name_entry.pack(pady=(5, 15))

        ttk.Label(frame, text="Номер телефона:").pack(anchor="w")
        phone_entry = ttk.Entry(frame, width=35)
        phone_entry.pack(pady=(5, 25))

        def save():
            try:
                self.service.create_client(name_entry.get(), phone_entry.get())
                self._load_clients()
                dialog.destroy()
            except ValidationError as e:
                messagebox.showerror("Ошибка", str(e), parent=dialog)

        ttk.Button(frame, text="Сохранить", style="Accent.TButton", command=save).pack(fill="x")

    # ================= АБОНЕМЕНТЫ =================
    def _build_memberships_tab(self):
        header = ttk.Frame(self.tab_memberships, style="Header.TFrame", padding=(15, 10))
        header.pack(fill="x")
        ttk.Label(header, text="# абонементы", style="Header.TLabel", background=DISCORD_HEADER).pack(side="left")

        frame = ttk.Frame(self.tab_memberships, padding=20)
        frame.pack(fill="both", expand=True)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(0, 15))
        ttk.Button(btn_frame, text="➕ Добавить абонемент", style="Accent.TButton", command=self._add_membership).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="✅ Отметить посещение", command=self._register_visit_from_membership).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="🔄 Обновить", command=self._load_memberships).pack(side="left")

        cols = ("ID", "Клиент", "Название", "С", "По", "Остаток", "Цена")
        self.tree_memberships = ttk.Treeview(frame, columns=cols, show="headings")
        for col in cols:
            self.tree_memberships.heading(col, text=col)
            self.tree_memberships.column(col, width=80, anchor="center")
        self.tree_memberships.column("Клиент", width=180)
        self.tree_memberships.column("Название", width=150)
        self.tree_memberships.pack(fill="both", expand=True)
        self._load_memberships()

    def _load_memberships(self):
        for item in self.tree_memberships.get_children():
            self.tree_memberships.delete(item)
        for m in self.service.list_memberships():
            self.tree_memberships.insert("", "end", values=(
                m["id"], m["client_name"], m["title"],
                m["start_date"], m["end_date"], m["visits_left"], m["price"]
            ))

    def _add_membership(self):
        dialog = tk.Toplevel(self)
        dialog.title("Новый абонемент")
        dialog.geometry("350x550")
        dialog.grab_set()
        dialog.configure(bg=DISCORD_BG)

        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)

        def create_field(label, default=""):
            ttk.Label(frame, text=label).pack(anchor="w")
            entry = ttk.Entry(frame, width=35)
            if default:
                entry.insert(0, default)
            entry.pack(pady=(5, 15))
            return entry

        client_entry = create_field("ID Клиента:")
        title_entry = create_field("Название (например, 'Год'):")
        start_entry = create_field("Дата начала (ГГГГ-ММ-ДД):", date.today().isoformat())
        end_entry = create_field("Дата окончания (ГГГГ-ММ-ДД):")
        visits_entry = create_field("Кол-во посещений:")
        price_entry = create_field("Цена (руб):")

        def save():
            try:
                self.service.create_membership(
                    client_entry.get(), title_entry.get(),
                    start_entry.get(), end_entry.get(),
                    visits_entry.get(), price_entry.get()
                )
                self._load_memberships()
                dialog.destroy()
            except ValidationError as e:
                messagebox.showerror("Ошибка", str(e), parent=dialog)

        ttk.Button(frame, text="Сохранить", style="Accent.TButton", command=save).pack(fill="x", pady=10)

    def _register_visit_from_membership(self):
        selected = self.tree_memberships.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите абонемент из списка!")
            return
        mid = self.tree_memberships.item(selected[0])["values"][0]
        try:
            self.service.register_visit(mid, date.today().isoformat(), "Визит отмечен в Discord UI")
            messagebox.showinfo("Успех", "Посещение отмечено! Баланс обновлен.")
            self._load_memberships()
            self._load_visits()
        except (ValidationError, ValueError) as e:
            messagebox.showerror("Ошибка", str(e))

    # ================= ПОСЕЩЕНИЯ =================
    def _build_visits_tab(self):
        header = ttk.Frame(self.tab_visits, style="Header.TFrame", padding=(15, 10))
        header.pack(fill="x")
        ttk.Label(header, text="# история-посещений", style="Header.TLabel", background=DISCORD_HEADER).pack(side="left")

        frame = ttk.Frame(self.tab_visits, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Button(frame, text="🔄 Обновить историю", command=self._load_visits).pack(anchor="w", pady=(0, 15))

        cols = ("ID", "Дата", "Клиент", "Абонемент", "Комментарий")
        self.tree_visits = ttk.Treeview(frame, columns=cols, show="headings")
        for col in cols:
            self.tree_visits.heading(col, text=col)
            self.tree_visits.column(col, width=100, anchor="center")
        self.tree_visits.column("Клиент", width=200)
        self.tree_visits.column("Комментарий", width=250)
        self.tree_visits.pack(fill="both", expand=True)
        self._load_visits()

    def _load_visits(self):
        for item in self.tree_visits.get_children():
            self.tree_visits.delete(item)
        for v in self.service.list_visits():
            self.tree_visits.insert("", "end", values=(
                v["id"], v["visit_date"], v["client_name"],
                v["membership_title"], v["note"]
            ))

    # ================= СТАТИСТИКА =================
    def _build_stats_tab(self):
        header = ttk.Frame(self.tab_stats, style="Header.TFrame", padding=(15, 10))
        header.pack(fill="x")
        ttk.Label(header, text="# статистика", style="Header.TLabel", background=DISCORD_HEADER).pack(side="left")

        frame = ttk.Frame(self.tab_stats, padding=30)
        frame.pack(fill="both", expand=True)

        self.lbl_stats = ttk.Label(frame, text="", font=("Segoe UI", 14), justify="left")
        self.lbl_stats.pack(pady=20)

        ttk.Button(frame, text="🔄 Обновить статистику", style="Accent.TButton", command=self._load_stats).pack(pady=20)
        self._load_stats()

    def _load_stats(self):
        s = self.service.statistics()
        text = (
            f"👥 Всего клиентов: {s['clients']}\n\n"
            f"🎫 Всего абонементов: {s['memberships']}\n\n"
            f"✅ Активных абонементов: {s['active']}\n\n"
            f"🏃 Всего посещений: {s['visits']}\n\n"
            f"💰 Суммарная выручка: {s['income']} руб."
        )
        self.lbl_stats.config(text=text)


if __name__ == "__main__":
    app = FitnessApp()
    app.mainloop()