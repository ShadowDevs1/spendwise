from decimal import Decimal

from django.test import SimpleTestCase

from apps.core.money import format_money, percent_down, quantize_money, to_decimal


class MoneyTests(SimpleTestCase):
    def test_no_float_error(self):
        self.assertEqual(Decimal("0.10") + Decimal("0.20"), Decimal("0.30"))

    def test_floats_are_rejected(self):
        with self.assertRaises(TypeError):
            to_decimal(0.1)

    def test_round_half_up(self):
        self.assertEqual(quantize_money("2.005"), Decimal("2.01"))
        self.assertEqual(quantize_money("2.004"), Decimal("2.00"))

    def test_currency_formats(self):
        cases = {
            "PKR": "Rs 12,500.00", "USD": "$12,500.00", "EUR": "€12,500.00",
            "GBP": "£12,500.00", "AED": "AED 12,500.00", "SAR": "SAR 12,500.00",
        }
        for code, expected in cases.items():
            self.assertEqual(format_money("12500", code), expected)

    def test_negative_format_puts_sign_first(self):
        self.assertEqual(format_money("-1250", "PKR"), "-Rs 1,250.00")

    def test_unsupported_currency(self):
        with self.assertRaises(ValueError):
            format_money("1", "JPY")

    def test_percent_rounds_down(self):
        self.assertEqual(percent_down("99.99", "100.00"), 99)   # never 100% early (T10)
        self.assertEqual(percent_down("100.00", "100.00"), 100)
        self.assertEqual(percent_down("124.00", "100.00"), 124)
        self.assertEqual(percent_down("10", "0"), 0)
