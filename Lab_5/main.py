if __package__:
    from .data import generate_world_data
    from .inventory import Inventory
    from .game_logic import (
        give_daily_ingredients,
        brew_potion,
        sell_potions,
        discard_one_ingredient,
        check_ending
    )
else:
    from data import generate_world_data
    from inventory import Inventory
    from game_logic import (
        give_daily_ingredients,
        brew_potion,
        sell_potions,
        discard_one_ingredient,
        check_ending
    )


def read_menu_choice():
    try:
        choice = int(input("Ваш вибір: "))
        if choice not in (0, 1, 2, 3, 4):
            raise ValueError("Невідома команда.")
        return choice
    except ValueError:
        print("Помилка: введіть число від 0 до 4.")
        return None


def main():
    try:
        ingredients_pool, recipes = generate_world_data()
        if not ingredients_pool or not recipes:
            raise RuntimeError("Не вдалося ініціалізувати ігрові дані.")

        inventory = Inventory()
        gold = 0
        day = 1
        target_gold = 1000
        max_days = 15

        print("=== RPG: ШЛЯХ АЛХІМІКА ===")
        print("Мета: заробити", target_gold, "золота за", max_days, "днів.")
        print("У світі:", len(ingredients_pool), "інгредієнтів.")
        print("Доступно рецептів:", len(recipes))

        while True:
            try:
                print("\n" + "=" * 42)
                print("ДЕНЬ", day, "із", max_days,
                      "| ЗОЛОТО:", gold, "із", target_gold)
                print("=" * 42)

                give_daily_ingredients(inventory, ingredients_pool)

                day_active = True
                while day_active:
                    print("\n1. Переглянути інвентар")
                    print("2. Зварити зілля")
                    print("3. Викинути інгредієнт")
                    print("4. Завершити день і продати зілля")
                    print("0. Вийти з гри")

                    choice = read_menu_choice()
                    if choice is None:
                        continue

                    try:
                        if choice == 1:
                            inventory.show()
                        elif choice == 2:
                            brew_potion(inventory, recipes)
                        elif choice == 3:
                            discard_one_ingredient(inventory)
                        elif choice == 4:
                            earned = sell_potions(inventory, recipes)
                            gold += earned
                            print("Баланс:", gold, "золота.")
                            day_active = False
                        elif choice == 0:
                            print("Гру завершено достроково.")
                            return
                    except Exception as error:
                        print("Помилка виконання дії:", error)

                if check_ending(gold, day, target_gold, max_days):
                    break
                day += 1

            except KeyboardInterrupt:
                print("\nГру перервано.")
                return

    except Exception as error:
        print("Критична помилка запуску гри:", error)


if __name__ == "__main__":
    main()