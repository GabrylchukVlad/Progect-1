from functools import wraps


def divide_by_two(func):
    """Декоратор: ділить числовий результат функції на 2."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if not isinstance(result, (int, float)) or isinstance(result, bool):
            raise TypeError(
                f"Функція {func.__name__} повернула не число: {result!r}"
            )
        return result / 2

    return wrapper