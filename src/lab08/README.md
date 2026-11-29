# ЛР8 — Модель данных без классов: запись Student как словарь, валидация и сериализация

Цель работы — описать запись студента в виде словаря, реализовать проверку её полей и научиться сохранять и загружать список студентов в формате JSON.

## Задание A — Модель данных и функции (`models.py`)

Модель `Student` находится в файле `src/lab08/models.py`. Запись студента хранится в словаре с фиксированным набором ключей.

```python
from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")
```

| Поле | Описание |
| --- | --- |
| `fio` | ФИО студента. Непустая строка после `strip()`. |
| `birthdate` | Дата рождения в формате `YYYY-MM-DD`. Дата должна существовать и не быть в будущем. |
| `group` | Название группы. Непустая строка после `strip()`. |
| `gpa` | Средний балл от 0 до 5 включительно. Целое число при создании записи приводится к `float`. |

### `make_student()`

Функция принимает ФИО, дату рождения, группу и средний балл. Она собирает словарь и передаёт его в `validate_student()`. После успешной проверки функция приводит балл к `float` и возвращает запись.

```python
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
```

### `validate_student()`

Функция проверяет тип записи и сравнивает её ключи с `STUDENT_FIELDS`. Затем проверяет ФИО и группу, разбирает дату рождения и проверяет средний балл. Сравнение с `birthday.isoformat()` требует, чтобы исходная строка была записана именно в формате `YYYY-MM-DD`. При нарушении любого правила функция выбрасывает `ValueError`.

```python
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
```

### `student_age()`

Функция вычисляет возраст в полных годах. Сначала она вычитает год рождения из года указанной даты. Если день рождения в этом году ещё не наступил, функция вычитает ещё единицу. При вызове без аргумента `today` используется текущая дата.

```python
def student_age(rec: dict, today=None) -> int:
    if today is None:
        today = date.today()

    birthday = date.fromisoformat(rec["birthdate"])
    age = today.year - birthday.year

    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1

    return age
```

### `format_student()`

Функция возвращает строку с фамилией и инициалами, группой, возрастом и средним баллом. Для возраста используется `student_age()`, а формат `.2f` выводит балл с двумя знаками после точки.

```python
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
```

### `student_to_dict()`

Функция проверяет запись и возвращает её копию для сериализации. Если изменить поле в копии, исходная запись сохранит своё значение.

```python
def student_to_dict(rec: dict) -> dict:
    validate_student(rec)
    return rec.copy()
```

### `student_from_dict()`

Функция принимает словарь с данными студента и создаёт из него проверенную запись. Если балл пришёл строкой, например из CSV, он преобразуется в число. Затем `validate_student()` проверяет все поля, включая набор ключей, и функция возвращает новый словарь с баллом типа `float`.

```python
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
```

### Пример работы `models.py`

Из корня репозитория запустите `python3` и выполните команды.
```bash
python3 -m src.lab08.models
```
![Пример работы models.py](../../images/lab08/models1.png)

## Задание B — Сериализация и обработка ошибок (`serialize.py`)

Модуль `src/lab08/serialize.py` отвечает за чтение и запись списка студентов в формате JSON.

```python
import json

from .models import student_from_dict, student_to_dict
```

### `students_to_json()`

Функция принимает список студентов и путь к выходному файлу. Сначала она проверяет каждую запись через `student_to_dict()`, затем записывает полученный список через `json.dump()`. Параметр `ensure_ascii=False` сохраняет кириллицу в читаемом виде, а `indent=2` задаёт отступ в два пробела.

```python
def students_to_json(students: list[dict], path) -> None:
    data = []

    for student in students:
        data.append(student_to_dict(student))

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
```

### `students_from_json()`

Функция читает JSON-файл и проверяет, что в нём записан массив. Затем она перебирает записи с помощью `enumerate()`, чтобы получить номер каждой записи и её содержимое. Корректные записи добавляются в итоговый список.

```python
def students_from_json(path) -> list[dict]:
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("В JSON должен быть массив студентов")

    students = []

    for number, item in enumerate(data, start=1):
        try:
            student = student_from_dict(item)
        except ValueError as error:
            raise ValueError(f"Запись №{number}: {error}") from error

        students.append(student)

    return students
```

### Политика обработки битых записей

Используется политика `strict`. При первой некорректной записи чтение прерывается. Функция выбрасывает `ValueError` с номером записи и причиной ошибки. Нумерация записей начинается с единицы.

### JSON до и после записи

- До записи — [`students_good.json`](../../data/lab08/samples/students_good.json).
- После записи — [`students_output.json`](../../data/lab08/out/students_output.json).

В обоих файлах две записи с баллами `4.2` и `4.75`. После повторного чтения сравнение списков даёт `True`.

### Пример работы `serialize.py`

```bash
python3 -m src.lab08.serialize
```

![alt text](../../images/lab08/serialize1.png)

### Проверка некорректных записей

Для проверки используется файл `data/lab08/samples/students_bad.json`. Первая запись корректна, а во второй указан средний балл `7.0`, который выходит за допустимый диапазон от 0 до 5.

Для запуска из корня репозитория используется команда:

```bash
python3 -m src.lab08.serialize
```

При чтении файла функция `students_from_json()` останавливается на второй записи и выбрасывает `ValueError`. В терминале выводится сообщение с номером записи и причиной ошибки:

```text
Перехвачена ожидаемая ошибка: Запись №2: gpa: число должно быть от 0 до 5
```

Чтобы отдельно проверить дату, во второй записи замените `gpa` на `4.75`, а `birthdate` — на `2007-02-30`. При повторном запуске ожидается сообщение:

```text
Перехвачена ожидаемая ошибка: Запись №2: birthdate: укажи существующую дату YYYY-MM-DD
```

Проверки выполняются отдельно, потому что режим `strict` останавливает чтение на первой обнаруженной ошибке.