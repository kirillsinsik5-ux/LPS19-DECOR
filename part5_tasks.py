"""
Лабораторная работа 19-20. Декораторы
Часть 5 — Самостоятельные задачи

    Задача 1: @retry
    Задача 2: @log
    Задача 3: @memoize
"""

import time
import random
import inspect
from datetime import datetime
from functools import wraps


# ══════════════════════════════════════════════════════════════════════════════
# Задача 1: @retry
# ══════════════════════════════════════════════════════════════════════════════

def retry(attempts: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)):
    """
    Повторяет вызов функции при возникновении исключения.

    Args:
        attempts:   сколько раз всего пытаться (включая первый).
        delay:      пауза в секундах между попытками.
        exceptions: кортеж типов исключений, которые «ловить».
                    По умолчанию — любое Exception.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, attempts + 1):
                try:
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        print(f"✅ '{func.__name__}' успешно на попытке {attempt}")
                    return result
                except exceptions as e:
                    last_exception = e
                    print(f"⚠️  Попытка {attempt}/{attempts} провалилась: {e}")
                    if attempt < attempts:
                        print(f"   Ждём {delay}с перед следующей попыткой...")
                        time.sleep(delay)
            # Все попытки исчерпаны
            raise RuntimeError(
                f"'{func.__name__}' не выполнилась за {attempts} попыток. "
                f"Последняя ошибка: {last_exception}"
            ) from last_exception
        return wrapper
    return decorator


# --- Пример использования @retry ---

_call_count_network = 0

@retry(attempts=5, delay=0.2)
def unstable_network_call():
    """Нестабильная функция: падает первые 3 раза из 5."""
    global _call_count_network
    _call_count_network += 1
    if _call_count_network < 4:
        raise ConnectionError(f"Сеть недоступна (попытка {_call_count_network})")
    return f"Данные получены (попытка {_call_count_network})"


# ══════════════════════════════════════════════════════════════════════════════
# Задача 2: @log
# ══════════════════════════════════════════════════════════════════════════════

def log(filepath: str = "logs.txt"):
    """
    Записывает в файл каждый вызов функции:
        - время вызова
        - имя функции
        - аргументы
        - результат (или исключение)
        - время выполнения
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

            # Форматируем аргументы
            sig = inspect.signature(func)
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            args_repr = ", ".join(f"{k}={v!r}" for k, v in bound.arguments.items())

            try:
                result = func(*args, **kwargs)
                elapsed = time.perf_counter() - start
                entry = (
                    f"[{timestamp}] {func.__name__}({args_repr}) "
                    f"→ {result!r}  [{elapsed*1000:.2f} мс]\n"
                )
                print(f"📝 LOG: {entry}", end="")
                with open(filepath, "a", encoding="utf-8") as f:
                    f.write(entry)
                return result

            except Exception as e:
                elapsed = time.perf_counter() - start
                entry = (
                    f"[{timestamp}] {func.__name__}({args_repr}) "
                    f"→ ОШИБКА {type(e).__name__}: {e}  [{elapsed*1000:.2f} мс]\n"
                )
                print(f"📝 LOG (ошибка): {entry}", end="")
                with open(filepath, "a", encoding="utf-8") as f:
                    f.write(entry)
                raise

        return wrapper
    return decorator


# --- Пример использования @log ---

@log("logs.txt")
def divide(a, b):
    """Деление a на b"""
    return a / b


@log("logs.txt")
def greet(name):
    return f"Привет, {name}!"


# ══════════════════════════════════════════════════════════════════════════════
# Задача 3: @memoize — оптимизирован для рекурсии
# ══════════════════════════════════════════════════════════════════════════════

def memoize(func):
    """
    Кэширование для рекурсивных функций.

    Отличие от cache_simple:
    - Использует @wraps, чтобы рекурсивные вызовы внутри функции
      тоже попадали через wrapper (и кэшировались).
    - Ключ — кортеж args (kwargs не поддерживаются намеренно,
      так как рекурсивные функции обычно принимают только позиционные арг.).
    """
    cache = {}

    @wraps(func)
    def wrapper(*args):
        if args in cache:
            return cache[args]
        result = func(*args)
        cache[args] = result
        return result

    wrapper.cache = cache

    def cache_info():
        """Возвращает статистику кэша (аналог functools.lru_cache)"""
        return {"size": len(cache), "keys": list(cache.keys())}

    wrapper.cache_info = cache_info
    return wrapper


# --- Примеры @memoize ---

@memoize
def fibonacci(n):
    """n-е число Фибоначчи (рекурсивно)"""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@memoize
def count_ways(n):
    """
    Количество способов добраться до ступеньки n,
    делая шаги по 1 или по 2.
    """
    if n <= 0:
        return 0
    if n == 1:
        return 1
    if n == 2:
        return 2
    return count_ways(n - 1) + count_ways(n - 2)


# ══════════════════════════════════════════════════════════════════════════════
# main
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("Задача 1: @retry")
    print("=" * 60)
    try:
        result = unstable_network_call()
        print(f"Результат: {result}\n")
    except RuntimeError as e:
        print(f"Финальная ошибка: {e}\n")

    print("=" * 60)
    print("Задача 2: @log")
    print("=" * 60)
    greet("Алиса")
    print(divide(10, 3))
    try:
        divide(1, 0)     # ZeroDivisionError — тоже логируется
    except ZeroDivisionError:
        pass
    print(f"(лог сохранён в logs.txt)\n")

    print("=" * 60)
    print("Задача 3: @memoize")
    print("=" * 60)
    print("Числа Фибоначчи:")
    for i in [0, 1, 5, 10, 20, 35]:
        print(f"  fib({i:2d}) = {fibonacci(i)}")
    print(f"  Размер кэша: {fibonacci.cache_info()['size']} записей")
    print()
    print("Количество способов подняться на n ступенек:")
    for n in range(1, 11):
        print(f"  ways({n:2d}) = {count_ways(n)}")
