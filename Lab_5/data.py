import random


def generate_world_data():
    """Створює мінімальні необхідні пулли: 200 інгредієнтів і 50 зіллів."""
    try:
        adjectives = [
            "Вогняний", "Крижаний", "Тіньовий", "Сонячний", "Отруйний",
            "Місячний", "Гірський", "Болотний", "Золотий", "Примарний"
        ]
        forms = [
            "Корінь", "Лист", "Гриб", "Кристал", "Пил",
            "Мох", "Цвіт", "Слиз", "Попіл", "Нектар",
            "Шип", "Камінь", "Плід", "Стебло", "Сік",
            "Ядро", "Перо", "Луска", "Ікло", "Пилок"
        ]

        ingredients_pool = []
        for adjective in adjectives:
            for form in forms:
                ingredients_pool.append(adjective + " " + form)

        potion_types = ["Зілля", "Еліксир", "Відвар", "Настоянка", "Есенція"]
        potion_effects = [
            "Сили", "Здоров'я", "Мани", "Невидимості", "Швидкості",
            "Мудрості", "Захисту", "Удачі", "Вогню", "Ночі"
        ]

        all_ingredients = ingredients_pool.copy()
        random.shuffle(all_ingredients)

        recipes = {}
        index = 0
        for potion_type in potion_types:
            for effect in potion_effects:
                potion_name = potion_type + " " + effect
                if index < 5:
                    # Перші 5 рецептів гарантовано можна зварити на старті.
                    ingredient_one = ingredients_pool[index]
                    ingredient_two = ingredients_pool[(index + 1) % 5]
                else:
                    ingredient_one = all_ingredients[index % len(all_ingredients)]
                    ingredient_two = all_ingredients[(index + 7) % len(all_ingredients)]

                recipes[potion_name] = {
                    "ingredients": [ingredient_one, ingredient_two],
                    "price": random.randint(30, 90)
                }
                index += 1

        return ingredients_pool, recipes

    except Exception as error:
        print("Помилка створення світу:", error)
        return [], {}
