"""Точка входа приложения."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="Система учёта абонементов фитнес-клуба")
    parser.add_argument(
        "--console", action="store_true",
        help="запустить полный консольный интерфейс вместо графического",
    )
    args = parser.parse_args()

    if args.console:
        from app.interface import ConsoleInterface
        ConsoleInterface().run()
    else:
        from app.gui import FitnessApp
        FitnessApp().mainloop()


if __name__ == "__main__":
    main()
