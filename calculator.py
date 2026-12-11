import re
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal


OperationKind = Literal["income", "expense"]
AMOUNT_PATTERN = re.compile(r"[0-9]{1,12}(?:[.,][0-9]{1,2})?")
ZERO = Decimal("0.00")


@dataclass(frozen=True)
class Operation:
    kind: OperationKind
    amount: Decimal
    description: str


class Calculator:
    def __init__(self) -> None:
        self._operations: list[Operation] = []

    def add(self, kind: OperationKind, amount_text: str, description: str) -> None:
        if kind not in ("income", "expense"):
            raise ValueError("Выберите доход или расход.")

        amount_text = amount_text.strip()
        if AMOUNT_PATTERN.fullmatch(amount_text) is None:
            raise ValueError("Введите положительную сумму: до 12 цифр и до двух знаков после запятой.")

        amount = Decimal(amount_text.replace(",", "."))
        if amount <= ZERO:
            raise ValueError("Сумма должна быть больше нуля.")

        description = description.strip()
        if not description:
            raise ValueError("Введите описание операции.")

        self._operations.append(Operation(kind, amount, description))

    @property
    def history(self) -> tuple[Operation, ...]:
        return tuple(self._operations)

    @property
    def income(self) -> Decimal:
        return sum((item.amount for item in self._operations if item.kind == "income"), ZERO)

    @property
    def expenses(self) -> Decimal:
        return sum((item.amount for item in self._operations if item.kind == "expense"), ZERO)

    @property
    def balance(self) -> Decimal:
        return self.income + self.expenses


def read_input(prompt: str) -> str:
    while True:
        try:
            value = input(prompt)
            # Some terminals pass undecodable bytes through as surrogate characters.
            value.encode("utf-8")
        except UnicodeError:
            print("Не удалось прочитать строку. Введите её заново.")
        else:
            return value


def main() -> None:
    calculator = Calculator()
    kinds: dict[str, OperationKind] = {"1": "income", "2": "expense"}
    labels = {"income": "Доход", "expense": "Расход"}
    print("Калькулятор личных финансов")

    try:
        while True:
            print(f"\nТекущий баланс: {calculator.balance:.2f} руб.")
            print("\n1. Добавить доход\n2. Добавить расход\n3. История\n4. Итоги\n0. Выход")
            choice = read_input("Выберите действие: ").strip()
            if choice == "0":
                return
            if choice in kinds:
                amount = read_input("Сумма, руб.: ")
                description = read_input("Описание: ")
                try:
                    calculator.add(kinds[choice], amount, description)
                except ValueError as error:
                    print(error)
                else:
                    print("Операция добавлена.")
            elif choice == "3":
                if not calculator.history:
                    print("История пуста.")
                for item in calculator.history:
                    print(f"{labels[item.kind]}: {item.amount:.2f} руб. — {item.description}")
            elif choice == "4":
                print(f"Доходы: {calculator.income:.2f} руб.")
                print(f"Расходы: {calculator.expenses:.2f} руб.")
                print(f"Баланс: {calculator.balance:.2f} руб.")
            else:
                print("Выберите один из пунктов меню.")
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
