from wsa_tdd.calculator import Calculator


def test_new_calculator_shows_zero():
    calc = Calculator()
    assert calc.display == "0"


def test_press_digit_shows_digit_on_display():
    calc = Calculator()
    calc.press("7")
    assert calc.display == "7"


def test_press_multiple_digits_forms_number():
    calc = Calculator()
    calc.press("1")
    calc.press("2")
    assert calc.display == "12"


def test_addition():
    calc = Calculator()
    for button_id in ["2", "+", "3", "="]:
        calc.press(button_id)
    assert calc.display == "5"


def press_all(calc, button_ids):
    for button_id in button_ids:
        calc.press(button_id)


def test_subtraction():
    calc = Calculator()
    press_all(calc, ["9", "-", "4", "="])
    assert calc.display == "5"


def test_multiplication():
    calc = Calculator()
    press_all(calc, ["6", "×", "7", "="])
    assert calc.display == "42"


def test_division():
    calc = Calculator()
    press_all(calc, ["8", "÷", "2", "="])
    assert calc.display == "4"


def test_chained_addition():
    calc = Calculator()
    press_all(calc, ["2", "+", "3", "+", "4", "="])
    assert calc.display == "9"


def test_multiplication_before_addition():
    calc = Calculator()
    press_all(calc, ["2", "+", "3", "×", "4", "="])
    assert calc.display == "14"


def test_decimal_addition():
    calc = Calculator()
    press_all(calc, ["1", ".", "5", "+", "1", "="])
    assert calc.display == "2.5"


def test_clear_resets_display_to_zero():
    calc = Calculator()
    press_all(calc, ["1", "2", "+", "3", "C"])
    assert calc.display == "0"


def test_division_by_zero_shows_error():
    calc = Calculator()
    press_all(calc, ["5", "÷", "0", "="])
    assert calc.display == "Error"


def test_digit_after_equals_starts_new_calculation():
    calc = Calculator()
    press_all(calc, ["2", "+", "3", "=", "7"])
    assert calc.display == "7"


def test_mixed_operations_follow_precedence():
    calc = Calculator()
    press_all(calc, ["1", "0", "-", "2", "×", "3", "+", "8", "÷", "4", "="])
    assert calc.display == "6"


def test_whole_number_result_has_no_trailing_decimal():
    calc = Calculator()
    press_all(calc, ["1", ".", "5", "×", "2", "="])
    assert calc.display == "3"


def test_operator_after_equals_continues_from_result():
    calc = Calculator()
    press_all(calc, ["2", "+", "3", "=", "×", "4", "="])
    assert calc.display == "20"


def test_second_operator_replaces_first():
    calc = Calculator()
    press_all(calc, ["2", "+", "×", "3", "="])
    assert calc.display == "6"


def test_second_decimal_point_in_number_is_ignored():
    calc = Calculator()
    press_all(calc, ["1", ".", ".", "5"])
    assert calc.display == "1.5"


def test_decimal_point_first_keeps_leading_zero():
    calc = Calculator()
    press_all(calc, [".", "5"])
    assert calc.display == "0.5"


def test_leading_minus_gives_negative_result():
    calc = Calculator()
    press_all(calc, ["-", "5", "="])
    assert calc.display == "-5"


def test_negative_result_can_continue_calculation():
    calc = Calculator()
    press_all(calc, ["2", "-", "5", "=", "+", "1", "="])
    assert calc.display == "-2"


def test_operator_after_error_starts_from_zero():
    calc = Calculator()
    press_all(calc, ["5", "÷", "0", "=", "+", "1", "="])
    assert calc.display == "1"


def test_decimal_point_after_operator_adds_leading_zero():
    calc = Calculator()
    press_all(calc, ["1", "+", "."])
    assert calc.display == "1+0."


def test_equals_on_error_keeps_error():
    calc = Calculator()
    press_all(calc, ["5", "÷", "0", "=", "="])
    assert calc.display == "Error"


def test_result_is_rounded_to_nine_significant_digits():
    calc = Calculator()
    press_all(calc, ["2", "÷", "3", "="])
    assert calc.display == "0.666666667"


def test_tiny_result_is_shown_without_scientific_notation():
    calc = Calculator()
    press_all(calc, ["1", "÷", "1", "0", "0", "0", "0", "0", "0", "0", "="])
    assert calc.display == "0.0000001"


def test_huge_whole_number_result_is_displayed():
    calc = Calculator()
    press_all(calc, ["1"] + ["0"] * 15 + ["×", "1"] + ["0"] * 15 + ["="])
    assert calc.display == "1" + "0" * 30
