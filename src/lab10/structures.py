from collections import deque

def stack_push(st: list, item) -> None:
    """Добавить элемент на вершину стека."""
    st.append(item)

def stack_pop(st: list):
    """Снять и вернуть верхний элемент стека."""
    if not st:
        raise IndexError("Нельзя снять элемент: стек пуст")
    return st.pop()

def stack_peek(st: list):
    """Вернуть верхний элемент стека, не удаляя его."""
    if not st:
        return None
    return st[-1]

def stack_is_empty(st: list) -> bool:
    """Вернуть True, если стек пуст."""
    return len(st) == 0

def is_balanced(s: str) -> bool:
    """Проверить правильность скобочной последовательности."""
    st = []
    pairs = {")": "(", "]": "[", "}": "{"}

    for char in s:
        if char in "([{":
            stack_push(st, char)
        elif char in pairs:
            if stack_is_empty(st) or stack_pop(st) != pairs[char]:
                return False

    return stack_is_empty(st)

def queue_enqueue(q: deque, item) -> None:
    """Добавить элемент в конец очереди."""
    q.append(item)

def queue_dequeue(q: deque):
    """Забрать и вернуть первый элемент очереди."""
    if not q:
        raise IndexError("Нельзя забрать элемент: очередь пуста")
    return q.popleft()

def queue_peek(q: deque):
    """Вернуть первый элемент очереди, не удаляя его."""
    if not q:
        return None
    return q[0]

def queue_is_empty(q: deque) -> bool:
    """Вернуть True, если очередь пуста."""
    return len(q) == 0

if __name__ == "__main__":
    st = []
    stack_push(st, 1)
    stack_push(st, 2)
    stack_push(st, 3)
    print("Стек после добавления:", st)
    print("Верхний элемент:", stack_peek(st))
    print("Извлечён:", stack_pop(st))
    print("Стек теперь:", st)
    print("Стек пуст:", stack_is_empty(st))

    q = deque()
    queue_enqueue(q, "Аня")
    queue_enqueue(q, "Борис")
    print("\nОчередь:", list(q))
    print("Первый элемент:", queue_peek(q))
    print("Извлечён:", queue_dequeue(q))
    print("Очередь теперь:", list(q))
    print("Очередь пуста:", queue_is_empty(q))

    print("\nПроверка скобок:")
    print("([]{}) →", is_balanced("([]{})"))
    print("([)] →", is_balanced("([)]"))