"""
Лабораторная работа 19-20. Декораторы
Часть 1.2 — Улучшенный таймер с выбором единиц измерения
"""

import time
from functools import wraps

# Глобальный список для хранения замеров (задание 2)
measurements: list[dict] = []


def timer_precise(unit="auto"):
    """
    Декоратор с параметром — выбор единиц измерения времени.

    Args:
        unit (str): "ms" — миллисекунды, "us" — микросекунды,
                    "auto" — автоматически, "s" — секунды
    """
    def decorator(func):
        @wraps(func)  # сохраняем имя и docstring оригинальной функции
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            result = func(*args, **kwargs)
            end = time.perf_counter()
            elapsed = end - start  # в секундах

            # Выбираем единицы отображения
            if unit == "ms" or (unit == "auto" and elapsed < 0.001):
                elapsed_display = elapsed * 1_000
                unit_name = "мс"
            elif unit == "us" or (unit == "auto" and elapsed < 0.1):
                elapsed_display = elapsed * 1_000_000
                unit_name = "мкс"
            else:
                elapsed_display = elapsed
                unit_name = "с"

            print(f"⏱️  {func.__name__}: {elapsed_display:.2f} {unit_name}")

            # Задание 2: сохраняем замер в список
            measurements.append({
                "function": func.__name__,
                "elapsed_sec": elapsed,
                "unit": unit_name,
                "elapsed_display": elapsed_display,
            })

            return result
        return wrapper
    return decorator


# --- Примеры из задания ---

@timer_precise("ms")
def fast_function():
    """Быстрая функция — сумма 10 000 чисел"""
    return sum(range(10_000))


@timer_precise("auto")
def medium_function():
    """Средняя функция — ждёт 50 мс"""
    time.sleep(0.05)
    return "Готово"


@timer_precise("s")
def slow_function():
    """Медленная функция — ждёт ~0.3 с"""
    time.sleep(0.3)
    return "Медленно"


def print_stats():
    """Выводит статистику всех замеров (задание 2)"""
    print("\n=== Статистика замеров ===")
    for m in measurements:
        print(f"  {m['function']:20s} → {m['elapsed_display']:.2f} {m['unit']}")
    if measurements:
        avg = sum(m["elapsed_sec"] for m in measurements) / len(measurements)
        total = sum(m["elapsed_sec"] for m in measurements)
        print(f"  {'Среднее':20s} → {avg*1000:.2f} мс")
        print(f"  {'Суммарно':20s} → {total*1000:.2f} мс")


if __name__ == "__main__":
    # Задание 1: perf_counter() точнее, чем time.time():
    # time.time() — системное время (может прыгнуть при синхронизации NTP),
    # perf_counter() — монотонный счётчик высокого разрешения, не сбрасывается.

    print("=== Запуск функций ===")
    fast_function()
    medium_function()
    slow_function()

    # Задание 2: выводим статистику
    print_stats()
