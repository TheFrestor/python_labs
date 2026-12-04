import argparse
import sys
from src.lab08.models import make_student, format_student
from src.lab09.group import (
    add_student,
    list_students,
    find_students,
    remove_student,
    update_student,
)
DEFAULT_DB = "data/lab09/students.csv"


def add_db_argument(parser: argparse.ArgumentParser) -> None:
    """Добавить подкоманде параметр --db."""
    parser.add_argument("--db", default=DEFAULT_DB, help="Путь к CSV-файлу")

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="База студентов на CSV")
    commands = parser.add_subparsers(dest="command", required=True)

    p_add = commands.add_parser("add", help="Добавить студента")
    add_db_argument(p_add)
    p_add.add_argument("--fio", required=True)
    p_add.add_argument("--birthdate", required=True)
    p_add.add_argument("--group", required=True)
    p_add.add_argument("--gpa", type=float, required=True)

    p_list = commands.add_parser("list", help="Показать студентов")
    add_db_argument(p_list)
    p_list.add_argument("--sort", choices=("fio", "gpa"))

    p_find = commands.add_parser("find", help="Найти по части ФИО")
    add_db_argument(p_find)
    p_find.add_argument("--q", required=True)

    p_remove = commands.add_parser("remove", help="Удалить по ФИО")
    add_db_argument(p_remove)
    p_remove.add_argument("--fio", required=True)

    p_update = commands.add_parser("update", help="Обновить данные студента")
    add_db_argument(p_update)
    p_update.add_argument("--fio", required=True)
    p_update.add_argument("--birthdate")
    p_update.add_argument("--group")
    p_update.add_argument("--gpa", type=float)

    return parser

def run_command(args: argparse.Namespace) -> None:
    if args.command == "add":
        student = make_student(args.fio, args.birthdate, args.group, args.gpa)
        add_student(args.db, student)
        print(f"Добавлен: {format_student(student)}")

    elif args.command == "list":
        students = list_students(args.db, args.sort)
        if not students:
            print("Студентов нет.")
        for student in students:
            print(format_student(student))

    elif args.command == "find":
        students = find_students(args.db, args.q)
        if not students:
            print("Ничего не найдено.")
        for student in students:
            print(format_student(student))

    elif args.command == "remove":
        removed = remove_student(args.db, args.fio)
        print(f"Удалено записей: {removed}")

    elif args.command == "update":
        fields = {}
        if args.birthdate is not None:
            fields["birthdate"] = args.birthdate
        if args.group is not None:
            fields["group"] = args.group
        if args.gpa is not None:
            fields["gpa"] = args.gpa

        if not fields:
            raise ValueError("Укажи хотя бы одно поле для обновления")
        if not update_student(args.db, args.fio, **fields):
            raise ValueError(f"Студент не найден: {args.fio}")

        print(f"Обновлено: {args.fio}")

def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        run_command(args)
    except (ValueError, KeyError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())