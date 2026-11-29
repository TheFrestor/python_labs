import json

from .models import student_to_dict, student_from_dict


def students_to_json(students: list[dict], path) -> None:
    data = []

    for student in students:
        data.append(student_to_dict(student))

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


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



if __name__ == "__main__":
    input_file = "data/lab08/samples/students_good.json"
    output_file = "data/lab08/out/students_output.json"
    bad_file = "data/lab08/samples/students_bad.json"

    # Чтение корректного файла и запись результата
    students = students_from_json(input_file)
    print("Загружено записей:", len(students))

    students_to_json(students, output_file)
    print("Результат сохранён в", output_file)

    loaded = students_from_json(output_file)
    print("Данные после записи совпали:", students == loaded)

    # Проверка строгой обработки ошибок
    print("Проверка файла", bad_file)
    try:
        students_from_json(bad_file)
    except ValueError as error:
        print("Перехвачена ожидаемая ошибка:", error)