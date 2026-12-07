"""Функции для работы с односвязным списком."""


class Node:
    """Узел: значение и ссылка на следующий узел."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    """Создать цепочку узлов из обычного списка."""
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head


def ll_to_list(head: Node | None) -> list:
    """Собрать значения узлов в обычный список."""
    values = []
    cur = head
    while cur is not None:
        values.append(cur.value)
        cur = cur.next
    return values


def ll_length(head: Node | None) -> int:
    """Посчитать количество узлов."""
    length = 0
    cur = head
    while cur is not None:
        length += 1
        cur = cur.next
    return length


def ll_prepend(head: Node | None, value) -> Node:
    """Добавить новый узел в начало и вернуть новую голову."""
    return Node(value, head)


def ll_append(head: Node | None, value) -> Node:
    """Добавить новый узел в конец и вернуть голову."""
    new_node = Node(value)
    if head is None:
        return new_node

    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = new_node
    return head


def ll_insert(head: Node | None, idx: int, value) -> Node:
    """Вставить узел по индексу от 0 до длины списка включительно."""
    if idx < 0:
        raise IndexError("Индекс вставки вне границ списка")
    if idx == 0:
        return ll_prepend(head, value)

    cur = head
    for _ in range(idx - 1):
        if cur is None:
            raise IndexError("Индекс вставки вне границ списка")
        cur = cur.next

    if cur is None:
        raise IndexError("Индекс вставки вне границ списка")
    cur.next = Node(value, cur.next)
    return head


def ll_remove(head: Node | None, value) -> Node | None:
    """Удалить первое вхождение значения; если его нет, вызвать ValueError."""
    if head is None:
        raise ValueError(f"Значение {value!r} не найдено в списке")
    if head.value == value:
        return head.next

    cur = head
    while cur.next is not None and cur.next.value != value:
        cur = cur.next

    if cur.next is None:
        raise ValueError(f"Значение {value!r} не найдено в списке")
    cur.next = cur.next.next
    return head


def ll_reverse(head: Node | None) -> Node | None:
    """Развернуть список на месте, меняя ссылки между узлами."""
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head: Node | None) -> str:
    """Показать цепочку в виде '[1] -> [2] -> None'."""
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    parts.append("None")
    return " -> ".join(parts)

if __name__ == "__main__":
    head = ll_from_list([1, 2, 3])
    print("Исходный список:", ll_repr(head))
    print("Обычный список:", ll_to_list(head))
    print("Длина:", ll_length(head))

    head = ll_prepend(head, 0)
    head = ll_append(head, 4)
    head = ll_insert(head, 2, 99)
    print("После добавлений:", ll_repr(head))

    head = ll_remove(head, 99)
    print("После удаления:", ll_repr(head))

    print("До разворота:", ll_repr(head))
    head = ll_reverse(head)
    print("После разворота:", ll_repr(head))