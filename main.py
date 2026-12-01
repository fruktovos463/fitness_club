"""Точка входа приложения."""

from app.gui import FitnessApp


def main() -> None:
    app = FitnessApp()
    app.mainloop()


if __name__ == "__main__":
    main()