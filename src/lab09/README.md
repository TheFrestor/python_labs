# ЛР9 — «База данных» на CSV: CRUD-функции над students.csv и CLI

## Цель работы

Реализовать хранилище записей студентов на основе CSV и научиться добавлять, читать, изменять и удалять записи через функции Python и командную строку.

## Задание A — Хранилище и CRUD (`group.py`)

Модуль `src/lab09/group.py` хранит записи студентов в CSV. Один студент представлен словарём, а все записи хранятся в списке. Каждая функция принимает путь к CSV первым аргументом.

### `ensure_storage()` — создание хранилища

Создаёт CSV с заголовком `fio,birthdate,group,gpa`, если файла ещё нет. Передаёт пустой список в `write_csv` из ЛР4, поэтому в новом файле записывается только заголовок. Недостающие папки создаёт сама `write_csv`.

```python
def ensure_storage(path: str | Path) -> None:
    path = Path(path)
    if not path.exists():
        write_csv([], path, header=STUDENT_FIELDS)
```

### `load_students()` — чтение записей

Открывает CSV и читает каждую запись как словарь через `csv.DictReader`. `student_from_dict` из ЛР8 проверяет поля студента и преобразует `gpa` из строки в `float`. При неверном заголовке, неправильном количестве значений или некорректной записи функция выдаёт `ValueError`.

```python
def load_students(path: str | Path) -> list[dict]:
    ensure_storage(path)
    students = []

    with Path(path).open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("CSV: неверный заголовок; ожидается fio,birthdate,group,gpa")

        for row in reader:
            if None in row or None in row.values():
                raise ValueError(
                    f"CSV: строка {reader.line_num}: неверное число столбцов"
                )

            try:
                students.append(student_from_dict(row))
            except ValueError as error:
                raise ValueError(f"CSV: строка {reader.line_num}: {error}") from error

    return students
```

### `save_students()` — сохранение записей

Проверяет всех студентов и собирает из словарей строки в порядке полей `STUDENT_FIELDS`. Затем `write_csv` из ЛР4 перезаписывает CSV целиком. Валидация выполняется до открытия файла на запись, поэтому при неверных данных прежние записи сохраняются.

```python
def save_students(path: str | Path, students: list[dict]) -> None:
    for student in students:
        validate_student(student)

    rows = [
        [student[field] for field in STUDENT_FIELDS]
        for student in students
    ]

    write_csv(rows, path, header=STUDENT_FIELDS)
```

### `add_student()` — добавление студента

Проверяет нового студента, загружает текущий список и добавляет запись в его конец через `append`. Затем сохраняет весь обновлённый список в CSV.

```python
def add_student(path: str | Path, student: dict) -> None:
    validate_student(student)

    students = load_students(path)
    students.append(student)
    save_students(path, students)
```

### `list_students()` — получение списка студентов

Возвращает записи в порядке файла или сортирует их по ФИО либо по баллу. В `sorted` параметр `key` указывает, какое поле брать из словаря каждого студента. Если передать неизвестное поле сортировки, возникнет `ValueError`.

```python
def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("Можно сортировать только по fio или gpa")

    students = load_students(path)

    if sort_by is None:
        return students

    return sorted(students, key=lambda student: student[sort_by])
```

### `find_students()` — поиск по части ФИО

Проверяет, входит ли поисковая строка в ФИО каждого студента. `casefold()` приводит запрос и ФИО к виду, удобному для сравнения без учёта регистра. Функция возвращает список всех совпавших записей.

```python
def find_students(path: str | Path, substr: str) -> list[dict]:
    students = load_students(path)
    query = substr.casefold()
    found = []

    for student in students:
        fio = student["fio"].casefold()
        if query in fio:
            found.append(student)

    return found
```

### `remove_student()` — удаление по ФИО

Собирает список студентов, чьё ФИО отличается от указанного. Разность длин исходного и нового списков даёт количество удалённых записей. Если совпадения есть, функция сохраняет оставшихся студентов в CSV.

```python
def remove_student(path: str | Path, fio: str) -> int:
    students = load_students(path)
    remaining = []

    for student in students:
        if student["fio"] != fio:
            remaining.append(student)

    removed = len(students) - len(remaining)

    if removed > 0:
        save_students(path, remaining)

    return removed
```

### `update_student()` — обновление записи

Находит первую запись с указанным ФИО и меняет только переданные поля. `**fields` собирает эти поля в словарь. Неизвестный ключ вызывает `KeyError`, а новые значения проверяются при вызове `save_students`. Функция возвращает `True` после успешного сохранения или `False`, если студент не найден.

```python
def update_student(path: str | Path, fio: str, **fields) -> bool:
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
```

## Задание B — Консольная утилита (`cli_students.py`)

В модуле `src/lab09/cli_students.py` подкоманды `add`, `list`, `find`, `remove` и `update` настраиваются через `argparse`. `build_parser()` описывает доступные аргументы, `run_command()` вызывает функции из `group.py`, а `main()` разбирает команду и обрабатывает ошибки.

У каждой подкоманды есть параметр `--db` для выбора CSV. Он указывается после названия подкоманды. По умолчанию используется `data/lab09/students.csv`. Команды `list` и `find` выводят студентов по одному на строку через `format_student` из ЛР8.

### Пример работы

![alt text](<../../images/lab09/Снимок экрана — 2026-12-04 в 19.37.13.png>)

## Обработка ошибок

Ошибки валидации выводятся в `stderr`, программа завершается с кодом `1`. Например, `--gpa 7` разбирается как число, но проверка студента отклоняет балл вне диапазона от 0 до 5. CSV в этом случае не меняется.



## Результат

Реализованы чтение и запись CSV, все операции CRUD и пять консольных подкоманд. Проверены поиск без учёта регистра, сортировка по числовому GPA, изменение отдельного поля и обработка неверного балла.