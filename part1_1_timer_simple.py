"""
Лабораторная работа 19-20. Декораторы
Часть 1.1 — Простой декоратор @timer
"""

import time


def timer(func):
    """
    Декоратор, который замеряет время выполнения функции.
    """
    def wrapper(*args, **kwargs):
        start = time.time()           # Время ДО выполнения
        result = func(*args, **kwargs)  # Выполняем функцию
        end = time.time()             # Время ПОСЛЕ выполнения
        elapsed = end - start         # Разница
        print(f"⏱️  Функция '{func.__name__}' выполнилась за {elapsed:.4f} секунд")
        return result
    return wrapper


# --- Задание 1: базовый пример ---

@timer
def slow_function():
    """Функция, которая 'спит' 1 секунду"""
    time.sleep(1)
    return "Готово!"


# --- Задание 3: применяем @timer к трём функциям ---

@timer
def sum_to_million():
    """Считает сумму чисел от 1 до 1 000 000 через цикл"""
    total = 0
    for i in range(1, 1_000_001):
        total += i
    return total


@timer
def factorial_ten():
    """Считает факториал числа 10 через цикл"""
    result = 1
    for i in range(2, 11):
        result *= i
    return result


@timer
def create_and_sort():
    """Создаёт список из 10 000 чисел и сортирует его"""
    import random
    numbers = [random.randint(0, 100_000) for _ in range(10_000)]
    numbers.sort()
    return numbers


# --- Задание 4: функция, которая ничего не возвращает ---

@timer
def no_return():
    """Функция без return — декоратор вернёт None, это нормально"""
    time.sleep(0.01)
    # return отсутствует


if __name__ == "__main__":
    print("=== Задание 1: slow_function ===")
    result = slow_function()
    print(f"Результат: {result}\n")

    print("=== Задание 3: сумма 1..1_000_000 ===")
    s = sum_to_million()
    print(f"Результат: {s}\n")

    print("=== Задание 3: факториал 10 ===")
    f = factorial_ten()
    print(f"Результат: {f}\n")

    print("=== Задание 3: создание и сортировка списка ===")
    lst = create_and_sort()
    print(f"Первые 5 элементов: {lst[:5]}\n")

    print("=== Задание 4: функция без return ===")
    val = no_return()
    print(f"Результат (ожидаем None): {val}")
    # Вывод: декоратор корректно работает, wrapper возвращает None,
    # так как func() вернула None. Ошибки нет.
