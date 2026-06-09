"""
Лабораторная работа 19-20. Декораторы
Часть 2.3 — Кэш с временем жизни (TTL — Time-To-Live)
"""

import time
from functools import wraps
from collections import OrderedDict


def cache_ttl(seconds: float, max_size: int = None):
    """
    Декоратор кэширования с временем жизни.

    Args:
        seconds:  сколько секунд хранить результат.
        max_size: максимальное число элементов в кэше (задание 2).
                  None — без ограничений.
    """
    def decorator(func):
        # ключ → (результат, время_создания)
        cache: OrderedDict = OrderedDict()

        @wraps(func)
        def wrapper(*args, **kwargs):
            key = (args, tuple(sorted(kwargs.items())))
            now = time.time()

            if key in cache:
                result, created_at = cache[key]
                age = now - created_at

                if age < seconds:
                    remaining = seconds - age
                    print(f"🔁 Кэш (свежий, осталось {remaining:.1f}с): "
                          f"{func.__name__}{args}")
                    return result
                else:
                    print(f"⏰ Кэш устарел ({age:.1f}с > {seconds}с): "
                          f"{func.__name__}{args}")
                    del cache[key]

            # Задание 2: ограничение размера
            if max_size is not None and len(cache) >= max_size:
                oldest = next(iter(cache))
                cache.pop(oldest)
                print(f"🗑️  Вытеснён старейший ключ: {oldest}")

            print(f"⚙️  Вычисляем: {func.__name__}{args}")
            result = func(*args, **kwargs)
            cache[key] = (result, now)
            return result

        wrapper.cache = cache

        return wrapper
    return decorator


# --- Примеры ---

@cache_ttl(seconds=5)
def get_time():
    """Возвращает текущее время (имитация запроса к серверу)"""
    return time.time()


@cache_ttl(seconds=3, max_size=2)
def heavy_query(query_id: int):
    """Имитирует тяжёлый запрос к БД"""
    time.sleep(0.05)
    return f"result_for_{query_id}"


if __name__ == "__main__":
    # --- Базовая проверка TTL ---
    print("=== get_time (TTL=5с) ===")
    t1 = get_time()
    print(f"  Значение: {t1:.2f}")

    t2 = get_time()       # из кэша — то же значение
    print(f"  Значение: {t2:.2f}  (одинаково? {t1 == t2})")

    print("  Ждём 3 секунды...")
    time.sleep(3)
    t3 = get_time()       # всё ещё из кэша (прошло только 3с < 5с)
    print(f"  Значение: {t3:.2f}  (одинаково? {t1 == t3})")

    print("  Ждём ещё 3 секунды (итого >5с)...")
    time.sleep(3)
    t4 = get_time()       # кэш устарел — вычисляем заново
    print(f"  Значение: {t4:.2f}  (изменилось? {t1 != t4})")

    # Задание 1: через 6 секунд результат изменился, потому что TTL=5с истёк.
    # Декоратор увидел, что now - created_at >= 5, удалил запись и пересчитал.
    print()

    # --- Проверка max_size ---
    print("=== heavy_query (TTL=3с, max_size=2) ===")
    heavy_query(1)   # вычисляем [1]
    heavy_query(2)   # вычисляем [2] — кэш полон
    heavy_query(3)   # вычисляем [3] — вытесняет [1]
    heavy_query(2)   # из кэша
    heavy_query(1)   # [1] был вытеснен — вычисляем снова

    # Задание 3 (творческое): TTL-кэш полезен, например:
    # • Кэширование курсов валют (обновляются раз в минуту)
    # • Кэширование профилей пользователей (сессионные данные)
    # • Кэширование ответов внешнего API (rate-limit дружественно)
    # • Кэширование результатов сложных SQL-запросов на дашборде
