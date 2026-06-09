"""
Лабораторная работа 19-20. Декораторы
Часть 2.2 — Универсальный @cache для любого количества аргументов
"""

from functools import wraps
from collections import OrderedDict


def cache_universal(max_size: int = None):
    """
    Универсальный декоратор кэширования.

    Args:
        max_size: максимальное число записей в кэше (None — без ограничений).
                  При превышении вытесняется самая старая запись (FIFO).
    """
    def decorator(func):
        # OrderedDict сохраняет порядок вставки — нужен для FIFO-вытеснения
        cache: OrderedDict = OrderedDict()

        @wraps(func)
        def wrapper(*args, **kwargs):
            # Задание 1: ключ из args (кортеж позиционных) +
            # tuple(sorted(kwargs.items())) — kwargs сортируем, чтобы
            # power(a=2, b=3) и power(b=3, a=2) давали одинаковый ключ.
            key = (args, tuple(sorted(kwargs.items())))

            if key in cache:
                print(f"🔁 Кэш: {func.__name__}{args} из памяти")
                return cache[key]

            print(f"⚙️  Первый вызов: {func.__name__}{args}")
            result = func(*args, **kwargs)

            # Задание 2: ограничение размера кэша
            if max_size is not None and len(cache) >= max_size:
                oldest_key = next(iter(cache))  # первый ключ = самый старый
                removed = cache.pop(oldest_key)
                print(f"🗑️  Кэш переполнен — удалён старейший ключ {oldest_key}")

            cache[key] = result
            return result

        # Задание 3: метод очистки кэша
        def cache_clear():
            cache.clear()
            print(f"🧹 Кэш функции '{func.__name__}' очищен")

        wrapper.cache_clear = cache_clear
        wrapper.cache = cache   # удобно для отладки

        return wrapper
    return decorator


# --- Примеры ---

@cache_universal()
def power(a, b):
    """Возводит a в степень b"""
    print(f"   (вычисляю {a}^{b})")
    return a ** b


@cache_universal(max_size=3)
def rectangle_area(width, height):
    """Площадь прямоугольника"""
    print(f"   (вычисляю площадь {width}×{height})")
    return width * height


if __name__ == "__main__":
    print("=== power ===")
    print(power(2, 10))    # вычисляем
    print(power(2, 10))    # из кэша
    print(power(3, 4))     # вычисляем
    print(power(2, 10))    # из кэша
    print()

    print("=== rectangle_area (max_size=3) ===")
    print(rectangle_area(5, 3))    # вычисляем [1]
    print(rectangle_area(4, 6))    # вычисляем [2]
    print(rectangle_area(7, 2))    # вычисляем [3] — кэш полон
    print(rectangle_area(1, 1))    # вычисляем [4] — вытесняет [1]
    print(rectangle_area(5, 3))    # вычисляем снова! — был вытеснен
    print()

    print("=== cache_clear ===")
    power(2, 10)             # из кэша
    power.cache_clear()
    power(2, 10)             # вычисляем снова после очистки
