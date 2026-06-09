"""
Лабораторная работа 19-20. Декораторы
Часть 4 — Творческий декоратор: @validate

1. Название: @validate
2. Что делает: проверяет типы и диапазоны аргументов перед вызовом функции.
   Если аргумент не соответствует ожидаемому типу — бросает TypeError.
   Если задан диапазон (min/max) — бросает ValueError.
3. Где пригодится: в любом public API, калькуляторе, веб-форме, обработке
   пользовательских данных — чтобы не делать if/isinstance внутри каждой функции.
"""

from functools import wraps


def validate(**rules):
    """
    Декоратор валидации аргументов.

    Каждое правило — словарь с ключами:
        type  : ожидаемый тип (или кортеж типов)
        min   : минимальное значение (включительно)
        max   : максимальное значение (включительно)
        allow_none: разрешить None (по умолчанию False)

    Пример:
        @validate(x={"type": int, "min": 0}, y={"type": int, "min": 0})
        def area(x, y): ...
    """
    def decorator(func):
        import inspect
        sig = inspect.signature(func)
        param_names = list(sig.parameters.keys())

        @wraps(func)
        def wrapper(*args, **kwargs):
            # Собираем все переданные аргументы в словарь имя→значение
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            all_args = dict(bound.arguments)

            for param, rule in rules.items():
                if param not in all_args:
                    continue  # аргумент не передан — пропускаем

                value = all_args[param]
                allow_none = rule.get("allow_none", False)

                # None разрешён явно
                if value is None and allow_none:
                    continue

                # Проверка типа
                expected_type = rule.get("type")
                if expected_type is not None and not isinstance(value, expected_type):
                    if isinstance(expected_type, tuple):
                        type_name = " | ".join(t.__name__ for t in expected_type)
                    else:
                        type_name = expected_type.__name__
                    raise TypeError(
                        f"Аргумент '{param}': ожидается {type_name}, "
                        f"получено {type(value).__name__} = {value!r}"
                    )

                # Проверка минимума
                if "min" in rule and value < rule["min"]:
                    raise ValueError(
                        f"Аргумент '{param}' = {value} меньше минимума {rule['min']}"
                    )

                # Проверка максимума
                if "max" in rule and value > rule["max"]:
                    raise ValueError(
                        f"Аргумент '{param}' = {value} больше максимума {rule['max']}"
                    )

            return func(*args, **kwargs)
        return wrapper
    return decorator


# --- Примеры использования ---

@validate(
    width={"type": (int, float), "min": 0},
    height={"type": (int, float), "min": 0},
)
def rectangle_area(width, height):
    """Площадь прямоугольника"""
    return width * height


@validate(
    n={"type": int, "min": 0, "max": 20},
)
def factorial(n):
    """Факториал (только для 0..20)"""
    if n <= 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


@validate(
    age={"type": int, "min": 0, "max": 150},
    name={"type": str},
)
def greet(name, age):
    """Приветствие пользователя"""
    return f"Привет, {name}! Тебе {age} лет."


if __name__ == "__main__":
    print("=== rectangle_area ===")
    print(rectangle_area(4, 5))      # 20 ✅
    print(rectangle_area(3.5, 2.0))  # 7.0 ✅

    print("\n=== rectangle_area с ошибкой ===")
    try:
        print(rectangle_area(-1, 5))     # ValueError: min=0
    except ValueError as e:
        print(f"ValueError: {e}")

    try:
        print(rectangle_area("4", 5))    # TypeError: ожидается число
    except TypeError as e:
        print(f"TypeError: {e}")

    print("\n=== factorial ===")
    print(factorial(10))    # 3628800 ✅
    try:
        factorial(25)       # ValueError: max=20
    except ValueError as e:
        print(f"ValueError: {e}")

    print("\n=== greet ===")
    print(greet("Алиса", 25))   # ✅
    try:
        greet("Боб", -5)        # ValueError: age min=0
    except ValueError as e:
        print(f"ValueError: {e}")
    try:
        greet(42, 25)           # TypeError: name должен быть str
    except TypeError as e:
        print(f"TypeError: {e}")
