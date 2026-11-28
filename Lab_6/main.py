from decorators import divide_by_two


@divide_by_two
def add(a, b):
    """Повертає суму двох чисел."""
    return a + b


@divide_by_two
def rectangle_area(width, height):
    """Повертає площу прямокутника."""
    return width * height


if __name__ == "__main__":
    print("add(10, 6) =", add(10, 6))                          # (10 + 6) / 2 = 8.0
    print("add(3, 4) =", add(3, 4))                            # 7 / 2 = 3.5
    print("rectangle_area(4, 5) =", rectangle_area(4, 5))      # 20 / 2 = 10.0
    print("Ім'я функції збережено:", add.__name__)