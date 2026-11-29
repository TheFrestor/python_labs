from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def validate_student(rec: dict) -> None:
    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарём")

    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError("Запись должна содержать fio, birthdate, group и gpa")

    for field in ("fio", "group"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field}: ожидается непустая строка")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str):
        raise ValueError("birthdate: ожидается строка YYYY-MM-DD")

    try:
        birthday = date.fromisoformat(birthdate)
    except ValueError as error:
        raise ValueError("birthdate: укажи существующую дату YYYY-MM-DD") from error

    if birthday.isoformat() != birthdate:
        raise ValueError("birthdate: нужен формат YYYY-MM-DD")
    if birthday > date.today():
        raise ValueError("birthdate: дата рождения в будущем")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa: ожидается число")
    if not 0 <= gpa <= 5:
        raise ValueError("gpa: число должно быть от 0 до 5")


def make_student(fio, birthdate, group, gpa) -> dict:
    rec = {
        "fio": fio,
        "birthdate": birthdate,
        "group": group,
        "gpa": gpa,
    }

    validate_student(rec)
    rec["gpa"] = float(rec["gpa"])
    return rec


def student_age(rec: dict, today=None) -> int:
    if today is None:
        today = date.today()

    birthday = date.fromisoformat(rec["birthdate"])
    age = today.year - birthday.year

    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1

    return age


def format_student(rec: dict) -> str:
    parts = rec["fio"].split()
    surname = parts[0]

    initials = ""
    for name in parts[1:3]:
        initials += name[0] + "."

    short_fio = f"{surname} {initials}".strip()
    age = student_age(rec)
    group = rec["group"]
    gpa = rec["gpa"]

    return f"{short_fio} ({group}), {age} лет, GPA {gpa:.2f}"

def student_to_dict(rec: dict) -> dict:
    validate_student(rec)
    return rec.copy()

def student_from_dict(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ValueError("Запись студента должна быть словарём")

    rec = data.copy()
    gpa = rec.get("gpa")

    if isinstance(gpa, str):
        try:
            rec["gpa"] = float(gpa)
        except ValueError as error:
            raise ValueError("gpa: не удалось преобразовать строку в число") from error

    validate_student(rec)
    rec["gpa"] = float(rec["gpa"])
    return rec


if __name__ == "__main__":
    student = make_student(
        "Иванятов Егор Александрович",
        "2008-12-02",
        "БИВТ-26-6-4",
        4.2,
    )

    print("Создан студент:", student)
    print("Форматирование:", format_student(student))
    print("Возраст:", student_age(student))

    print("Попытка создать студента с GPA = 7:")
    try:
        make_student("Балахонский Мирослав", "2007-12-14", "БИВТ-2", 7.0)
    except ValueError as error:
        print("Перехвачена ожидаемая ошибка:", error)