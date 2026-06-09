"""
Лабораторная работа 19-20. Декораторы
Часть 2.1 — Простой @cache для функций с одним аргументом
"""

from functools import wraps


def cache_simple(func):
    """
    Простой декоратор кэширования результатов функции с одним аргументом.
    Словарь cache живёт внутри closure и не сбрасывается между вызовами.
    """
    cache = {}  # аргумент → результат

    @wraps(func)
    def wrapper(arg):
        if arg in cache:
            print(f"🔁 Кэш: берём результат для {arg} из памяти")
            return cache[arg]
        print(f"💡 Первый вызов: вычисляем результат для {arg}")
        result = func(arg)
        cache[arg] = result
        return result

    return wrapper


# --- Задание 2: создаём декоратор самостоятельно (выше) ---
# --- Задание 3: применяем к трём функциям ---

@cache_simple
def factorial(n):
    """Вычисляет факториал числа n"""
    if n <= 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


@cache_simple
def fibonacci(n):
    """
    Вычисляет n-е число Фибоначчи рекурсивно.
    Без кэша работает экспоненциально долго, с кэшем — быстро.

    Задание 4: рекурсия здесь вызывает fibonacci(n-1) и fibonacci(n-2),
    то есть внутренние вызовы тоже попадут через wrapper и закэшируются.
    """
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@cache_simple
def power_of_two(n):
    """Возводит 2 в степень n"""
    return 2 ** n


@cache_simple
def is_prime(n):
    """Проверяет, является ли n простым числом"""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


if __name__ == "__main__":
    print("=== Задание 1: factorial (базовый пример) ===")
    print(factorial(5))   # Первый вызов — вычисляем
    print(factorial(5))   # Второй вызов — из кэша
    print(factorial(7))   # Новый аргумент — вычисляем
    print(factorial(5))   # Снова из кэша
    print()

    print("=== fibonacci(n) ===")
    print(f"fib(10) = {fibonacci(10)}")
    print(f"fib(10) = {fibonacci(10)}")   # из кэша
    print(f"fib(11) = {fibonacci(11)}")   # fib(10) уже закэширован!
    print()

    print("=== 2^n ===")
    print(f"2^8  = {power_of_two(8)}")
    print(f"2^8  = {power_of_two(8)}")   # из кэша
    print(f"2^16 = {power_of_two(16)}")
    print()

    print("=== is_prime ===")
    for num in [7, 10, 7, 13, 10]:
        print(f"is_prime({num}) = {is_prime(num)}")
    print()

    # Задание 4: если функция принимает 2 аргумента — wrapper(arg) упадёт
    # с TypeError. Нужно либо использовать wrapper(*args),
    # либо делать ключ из кортежа: key = (arg1, arg2).
    # Решение — в части 2.2 (cache_universal).
    print("Задание 4: для двух аргументов нужен cache_universal (см. part2_2)")
