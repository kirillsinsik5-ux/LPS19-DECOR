"""
Лабораторная работа 19-20. Декораторы
Часть 3 — Комбинирование декораторов (@timer + @cache)
"""

import time
from functools import wraps


# ── Декоратор @timer ───────────────────────────────────────────────────────────

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"⏱️  {func.__name__}: {elapsed:.6f} сек")
        return result
    return wrapper


# ── Декоратор @cache ───────────────────────────────────────────────────────────

def cache(func):
    cache_storage = {}

    @wraps(func)
    def wrapper(*args, **kwargs):
        key = (args, tuple(sorted(kwargs.items())))
        if key in cache_storage:
            print(f"🔁 Кэш для {func.__name__}{args}")
            return cache_storage[key]
        result = func(*args, **kwargs)
        cache_storage[key] = result
        return result

    return wrapper


# ── Порядок 1: @timer снаружи, @cache внутри ──────────────────────────────────
# Стек применения (снизу вверх): cache(fibonacci), затем timer(cache(fibonacci))
# Значит timer замеряет время ВКЛЮЧАЯ проверку кэша.
# При попадании в кэш timer покажет очень маленькое время.

@timer
@cache
def fibonacci_tc(n):
    """fib: сначала @timer, потом @cache"""
    if n <= 1:
        return n
    return fibonacci_tc(n - 1) + fibonacci_tc(n - 2)


# ── Порядок 2: @cache снаружи, @timer внутри ──────────────────────────────────
# cache(timer(fibonacci)) — кэш смотрит первым.
# При попадании в кэш timer вообще не вызывается (замер не происходит).
# При промахе кэша timer замеряет только вычисление.

@cache
@timer
def fibonacci_ct(n):
    """fib: сначала @cache, потом @timer"""
    if n <= 1:
        return n
    return fibonacci_ct(n - 1) + fibonacci_ct(n - 2)


# ── Декоратор @log (задание 2) ─────────────────────────────────────────────────

def log(func):
    """Логирует каждый вызов: имя функции, аргументы, результат."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        args_str = ", ".join(str(a) for a in args)
        print(f"📋 LOG | вызов {func.__name__}({args_str})")
        result = func(*args, **kwargs)
        print(f"📋 LOG | результат {func.__name__} → {result}")
        return result
    return wrapper


@log
@timer
@cache
def power(base, exp):
    """Возводит base в степень exp"""
    return base ** exp


if __name__ == "__main__":
    print("=== @timer → @cache (замеряем всё, включая кэш) ===")
    print(f"fib_tc(10) = {fibonacci_tc(10)}")
    print(f"fib_tc(10) = {fibonacci_tc(10)}")   # из кэша, но timer всё равно тикает
    print()

    print("=== @cache → @timer (кэш снаружи — при попадании timer молчит) ===")
    print(f"fib_ct(10) = {fibonacci_ct(10)}")
    print(f"fib_ct(10) = {fibonacci_ct(10)}")   # кэш — timer не вызывается
    print()

    # Задание 1 — разница:
    # @timer @cache  → timer замеряет cache + вычисление. Кэш-хит отображается быстрым временем.
    # @cache @timer  → при кэш-хите timer вообще не запускается. Статистика только по реальным вычислениям.
    # Что лучше? Зависит от задачи:
    #   нужна общая latency (с учётом кэша) → @timer снаружи
    #   нужно чистое время вычисления       → @cache снаружи

    print("=== @log + @timer + @cache ===")
    print(power(2, 10))
    print(power(2, 10))    # из кэша — log + timer вызваны, cache возвращает сразу
