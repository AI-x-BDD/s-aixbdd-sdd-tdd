from wsa_tdd.calculator import Calculator


def press_all(calc, button_ids):
    for button_id in button_ids:
        calc.press(button_id)


def test_new_calculator_shows_zero():
    # Act
    calc = Calculator()

    # Assert
    assert calc.display == "0"


def test_press_digit_shows_digit_on_display():
    # Arrange
    calc = Calculator()

    # Act
    calc.press("7")

    # Assert
    assert calc.display == "7"


def test_press_multiple_digits_forms_number():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "2"])

    # Assert
    assert calc.display == "12"


def test_addition():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "+", "3", "="])

    # Assert
    assert calc.display == "5"


def test_subtraction():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["9", "-", "4", "="])

    # Assert
    assert calc.display == "5"


def test_multiplication():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["6", "×", "7", "="])

    # Assert
    assert calc.display == "42"


def test_division():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["8", "÷", "2", "="])

    # Assert
    assert calc.display == "4"


def test_chained_addition():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "+", "3", "+", "4", "="])

    # Assert
    assert calc.display == "9"


def test_multiplication_before_addition():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "+", "3", "×", "4", "="])

    # Assert
    assert calc.display == "14"


def test_decimal_addition():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", ".", "5", "+", "1", "="])

    # Assert
    assert calc.display == "2.5"


def test_clear_resets_display_to_zero():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "2", "+", "3", "C"])

    # Assert
    assert calc.display == "0"


def test_division_by_zero_shows_error():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["5", "÷", "0", "="])

    # Assert
    assert calc.display == "Error"


def test_digit_after_equals_starts_new_calculation():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "+", "3", "=", "7"])

    # Assert
    assert calc.display == "7"


def test_mixed_operations_follow_precedence():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "0", "-", "2", "×", "3", "+", "8", "÷", "4", "="])

    # Assert
    assert calc.display == "6"


def test_whole_number_result_has_no_trailing_decimal():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", ".", "5", "×", "2", "="])

    # Assert
    assert calc.display == "3"


def test_operator_after_equals_continues_from_result():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "+", "3", "=", "×", "4", "="])

    # Assert
    assert calc.display == "20"


def test_second_operator_replaces_first():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "+", "×", "3", "="])

    # Assert
    assert calc.display == "6"


def test_second_decimal_point_in_number_is_ignored():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", ".", ".", "5"])

    # Assert
    assert calc.display == "1.5"


def test_decimal_point_first_keeps_leading_zero():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, [".", "5"])

    # Assert
    assert calc.display == "0.5"


def test_leading_minus_gives_negative_result():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["-", "5", "="])

    # Assert
    assert calc.display == "-5"


def test_negative_result_can_continue_calculation():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "-", "5", "=", "+", "1", "="])

    # Assert
    assert calc.display == "-2"


def test_operator_after_error_starts_from_zero():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["5", "÷", "0", "=", "+", "1", "="])

    # Assert
    assert calc.display == "1"


def test_decimal_point_after_operator_adds_leading_zero():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "+", "."])

    # Assert
    assert calc.display == "1+0."


def test_equals_on_error_keeps_error():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["5", "÷", "0", "=", "="])

    # Assert
    assert calc.display == "Error"


def test_result_is_rounded_to_nine_significant_digits():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "÷", "3", "="])

    # Assert
    assert calc.display == "0.666666667"


def test_tiny_result_is_shown_without_scientific_notation():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "÷", "1", "0", "0", "0", "0", "0", "0", "0", "="])

    # Assert
    assert calc.display == "0.0000001"


def test_huge_whole_number_result_is_displayed():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1"] + ["0"] * 15 + ["×", "1"] + ["0"] * 15 + ["="])

    # Assert
    assert calc.display == "1" + "0" * 30
