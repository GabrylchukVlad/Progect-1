def give_daily_ingredients(inventory, ingredients_pool, count=5):
    print("\nРанок: отримано 5 нових інгредієнтів.")
    starter_count = min(count, len(ingredients_pool))
    for index in range(starter_count):
        try:
            ingredient = ingredients_pool[index]
            if inventory.add_ingredient(ingredient):
                print("  +", ingredient)
        except (IndexError, ValueError) as error:
            print("Інгредієнт не вдалося покласти в інвентар:", error)


def has_recipe_ingredients(inventory, recipe):
    first = recipe["ingredients"][0]
    second = recipe["ingredients"][1]

    try:
        if first == second:
            return inventory.ingredients.get(first, 0) >= 2
        return (
            inventory.ingredients.get(first, 0) >= 1
            and inventory.ingredients.get(second, 0) >= 1
        )
    except (KeyError, TypeError):
        return False


def show_available_recipes(inventory, recipes):
    print("\nЗілля, які можна зварити:")
    craftable = []

    try:
        for potion_name, recipe in recipes.items():
            if has_recipe_ingredients(inventory, recipe):
                craftable.append((potion_name, recipe))

        if not craftable:
            print("  Немає достатньо інгредієнтів.")
            return []

        for number, (potion_name, recipe) in enumerate(craftable, 1):
            ingredients = " + ".join(recipe["ingredients"])
            print(
                f"  {number}. {potion_name} "
                f"(продається за {recipe['price']} зол.)"
                f" — потрібно: {ingredients}"
            )
        return craftable

    except Exception as error:
        print("Помилка перегляду рецептів:", error)
        return []


def brew_potion(inventory, recipes):
    craftable = show_available_recipes(inventory, recipes)
    if not craftable:
        return

    try:
        choice = int(input("Номер зілля (0 - назад): "))
        if choice == 0:
            return
        if choice < 1 or choice > len(craftable):
            raise IndexError("Такого номера зілля немає.")

        potion_name, recipe = craftable[choice - 1]

        if not inventory.add_potion(potion_name):
            print("Зілля не додано: звільніть місце в інвентарі.")
            return

        first = recipe["ingredients"][0]
        second = recipe["ingredients"][1]
        if first == second:
            removed = inventory.remove_ingredient(first, 2)
            if not removed:
                inventory.potions[potion_name] -= 1
                if inventory.potions[potion_name] == 0:
                    del inventory.potions[potion_name]
                return
        else:
            removed_first = inventory.remove_ingredient(first)
            removed_second = inventory.remove_ingredient(second)
            if not removed_first or not removed_second:
                if removed_first:
                    inventory.add_ingredient(first)
                if removed_second:
                    inventory.add_ingredient(second)
                inventory.potions[potion_name] -= 1
                if inventory.potions[potion_name] == 0:
                    del inventory.potions[potion_name]
                return

        print("Успіх! Зварено:", potion_name)

    except ValueError:
        print("Помилка: потрібно ввести ціле число.")
    except IndexError as error:
        print("Помилка вибору:", error)
    except Exception as error:
        print("Не вдалося зварити зілля:", error)


def sell_potions(inventory, recipes):
    try:
        if not inventory.potions:
            print("\nЗілля для продажу немає.")
            return 0

        total = 0
        print("\nПродаж зілля:")
        for potion_name, amount in list(inventory.potions.items()):
            recipe = recipes[potion_name]
            earned = amount * recipe["price"]
            total += earned
            print(f"  {potion_name}: {amount} шт. -> {earned} зол.")

        inventory.potions.clear()
        return total

    except KeyError as error:
        print("Не знайдено рецепт для продажу:", error)
        return 0
    except Exception as error:
        print("Помилка продажу:", error)
        return 0


def discard_one_ingredient(inventory):
    if not inventory.ingredients:
        print("Інвентар інгредієнтів порожній.")
        return

    names = list(inventory.ingredients.keys())
    for number, name in enumerate(names, 1):
        print(f"  {number}. {name}: {inventory.ingredients[name]} шт.")

    try:
        choice = int(input("Номер інгредієнта (0 - назад): "))
        if choice == 0:
            return
        if choice < 1 or choice > len(names):
            raise IndexError("Такого номера немає.")

        inventory.remove_ingredient(names[choice - 1])
        print("Один інгредієнт викинуто.")

    except ValueError:
        print("Помилка: введіть ціле число.")
    except IndexError as error:
        print("Помилка вибору:", error)


def check_ending(gold, day, target_gold=1000, max_days=15):
    try:
        if gold >= target_gold:
            print("\nПЕРЕМОГА!")
            print("На день", day, "ви заробили", gold, "золота.")
            print("Ви викупили Алхімічну Вежу і стали майстром гільдії.")
            return True

        if day >= max_days:
            print("\nПОРАЗКА!")
            print("Минуло", max_days, "днів.")
            print("Зібрано", gold, "із", target_gold, "золота.")
            print("Лавку за борги зачинили.")
            return True

        return False

    except (TypeError, ValueError) as error:
        print("Помилка перевірки кінцівки:", error)
        return True
