import csv
from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student
from src.lab04.io_txt_csv import ensure_parent_dir, write_csv

def ensure_storage(path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(STUDENT_FIELDS)

def load_students(path) -> list[dict]:
    ensure_storage(path)
    students = []

    with Path(path).open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("CSV: неверный заголовок; ожидается fio,birthdate,group,gpa")

        for number, row in enumerate(reader, start=2):
            try:
                students.append(student_from_dict(row))
            except ValueError as error:
                raise ValueError(f"CSV: строка {number}: {error}") from error

    return students

def save_students(path: str | Path, students: list[dict]) -> None:
    for student in students:
        validate_student(student)

    rows = [
        [student[field] for field in STUDENT_FIELDS]
        for student in students
    ]

    write_csv(rows, path, header=STUDENT_FIELDS)

def add_student(path: str | Path, student: dict) -> None:
    validate_student(student)

    students = load_students(path)
    students.append(student)
    save_students(path, students)

def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("Можно сортировать только по fio или gpa")

    students = load_students(path)

    if sort_by is None:
        return students

    return sorted(students, key=lambda student: student[sort_by])

def find_students(path: str | Path, substr: str) -> list[dict]:
    students = load_students(path)
    query = substr.casefold()
    found = []

    for student in students:
        fio = student["fio"].casefold()
        if query in fio:
            found.append(student)

    return found

def remove_student(path: str | Path, fio: str) -> int:
    """Удалить записи с указанным ФИО."""
    students = load_students(path)
    remaining = []

    for student in students:
        if student["fio"] != fio:
            remaining.append(student)

    removed = len(students) - len(remaining)

    if removed > 0:
        save_students(path, remaining)

    return removed

def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновить первую запись с указанным ФИО."""
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле: {field}")

    students = load_students(path)

    for student in students:
        if student["fio"] == fio:
            student.update(fields)
            save_students(path, students)
            return True

    return False