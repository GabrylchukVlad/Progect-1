class Inventory:
    """Клас з двома окремими інвентарями."""

    def __init__(self):
        self.ingredients = {}
        self.potions = {}

        self.INGREDIENT_SLOTS = 25
        self.INGREDIENT_STACK = 25
        self.POTION_SLOTS = 10
        self.POTION_STACK = 10

    def add_ingredient(self, name, amount=1):
        try:
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Назва інгредієнта не може бути порожньою.")
            if amount < 1 or amount > self.INGREDIENT_STACK:
                raise ValueError("Кількість інгредієнта має бути від 1 до 25.")

            if name in self.ingredients:
                if self.ingredients[name] + amount > self.INGREDIENT_STACK:
                    raise ValueError("Стак цього інгредієнта повністю заповнений.")
                self.ingredients[name] += amount
                return True

            if len(self.ingredients) >= self.INGREDIENT_SLOTS:
                raise ValueError("Інвентар інгредієнтів переповнений.")

            self.ingredients[name] = amount
            return True

        except (KeyError, TypeError, ValueError) as error:
            print("Помилка інвентарю інгредієнтів:", error)
            return False

    def remove_ingredient(self, name, amount=1):
        try:
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Назва інгредієнта не може бути порожньою.")
            if amount < 1:
                raise ValueError("Кількість для видалення має бути більше нуля.")
            if name not in self.ingredients:
                raise KeyError("Такого інгредієнта немає в інвентарі.")
            if self.ingredients[name] < amount:
                raise ValueError("Недостатньо інгредієнтів.")

            self.ingredients[name] -= amount
            if self.ingredients[name] == 0:
                del self.ingredients[name]
            return True

        except (KeyError, ValueError) as error:
            print("Помилка інвентарю інгредієнтів:", error)
            return False

    def add_potion(self, name, amount=1):
        try:
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Назва зілля не може бути порожньою.")
            if amount < 1 or amount > self.POTION_STACK:
                raise ValueError("Кількість зілля має бути від 1 до 10.")

            if name in self.potions:
                if self.potions[name] + amount > self.POTION_STACK:
                    raise ValueError("Стак цього зілля повністю заповнений.")
                self.potions[name] += amount
                return True

            if len(self.potions) >= self.POTION_SLOTS:
                raise ValueError("Інвентар зілля переповнений.")

            self.potions[name] = amount
            return True

        except (KeyError, TypeError, ValueError) as error:
            print("Помилка інвентарю зілля:", error)
            return False

    def show(self):
        try:
            print("\nІНГРЕДІЄНТИ:"
                  f" {len(self.ingredients)}/{self.INGREDIENT_SLOTS} слотів")
            if not self.ingredients:
                print("  Порожньо")
            else:
                for number, (name, amount) in enumerate(self.ingredients.items(), 1):
                    print(f"  {number}. {name}: {amount}/{self.INGREDIENT_STACK}")

            print("\nЗІЛЛЯ:"
                  f" {len(self.potions)}/{self.POTION_SLOTS} слотів")
            if not self.potions:
                print("  Порожньо")
            else:
                for number, (name, amount) in enumerate(self.potions.items(), 1):
                    print(f"  {number}. {name}: {amount}/{self.POTION_STACK}")

        except Exception as error:
            print("Не вдалося показати інвентар:", error)
