import unittest
from decimal import Decimal

from calculator import Calculator, Operation


class CalculatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.calculator = Calculator()

    def test_empty_calculator(self) -> None:
        self.assertEqual(self.calculator.history, ())
        self.assertEqual(self.calculator.income, Decimal("0.00"))
        self.assertEqual(self.calculator.expenses, Decimal("0.00"))
        self.assertEqual(self.calculator.balance, Decimal("0.00"))

    def test_totals_and_history(self) -> None:
        self.calculator.add("income", "1000", "Зарплата")
        self.calculator.add("expense", "250,50", "Продукты")
        self.calculator.add("expense", "49.50", "Проезд")

        self.assertEqual(self.calculator.income, Decimal("1000.00"))
        self.assertEqual(self.calculator.expenses, Decimal("300.00"))
        self.assertEqual(self.calculator.balance, Decimal("700.00"))
        self.assertEqual(
            self.calculator.history,
            (
                Operation("income", Decimal("1000.00"), "Зарплата"),
                Operation("expense", Decimal("250.50"), "Продукты"),
                Operation("expense", Decimal("49.50"), "Проезд"),
            ),
        )

    def test_adds_kopecks_exactly(self) -> None:
        self.calculator.add("income", "0.10", "Первый доход")
        self.calculator.add("income", "0,20", "Второй доход")
        self.assertEqual(self.calculator.income, Decimal("0.30"))

    def test_balance_can_be_negative(self) -> None:
        self.calculator.add("expense", "25.00", "Проезд")
        self.assertEqual(self.calculator.balance, Decimal("-25.00"))

    def test_rejects_invalid_amounts_without_changing_state(self) -> None:
        self.calculator.add("income", "100", "Зарплата")
        history = self.calculator.history
        for amount in ("", "abc", "0", "-1", "1.001", "NaN", "Infinity", "1e3", "1234567890123"):
            with self.subTest(amount=amount):
                with self.assertRaises(ValueError):
                    self.calculator.add("expense", amount, "Покупка")
                self.assertEqual(self.calculator.history, history)
                self.assertEqual(self.calculator.balance, Decimal("100.00"))

    def test_rejects_blank_description(self) -> None:
        with self.assertRaises(ValueError):
            self.calculator.add("expense", "12.00", "  ")
        self.assertEqual(self.calculator.history, ())
