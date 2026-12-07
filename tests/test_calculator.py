from wsa_tdd.calculator import Calculator


def press_all(calc, buttons):
    for button_id in buttons:
        calc.press(button_id)


def test_new_calculator_displays_zero():
    # Act
    calc = Calculator()

    # Assert
    assert calc.display == "0"


def test_pressing_a_digit_displays_it():
    # Arrange
    calc = Calculator()

    # Act
    calc.press("5")

    # Assert
    assert calc.display == "5"


def test_pressing_digits_in_sequence_builds_a_number():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "2"])

    # Assert
    assert calc.display == "12"


def test_equals_shows_sum_of_addition():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "+", "2", "="])

    # Assert
    assert calc.display == "3"


def test_equals_shows_difference_of_subtraction():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["9", "-", "4", "="])

    # Assert
    assert calc.display == "5"


def test_equals_shows_product_of_multiplication():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["3", "*", "4", "="])

    # Assert
    assert calc.display == "12"


def test_equals_shows_quotient_of_division():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["8", "/", "2", "="])

    # Assert
    assert calc.display == "4"


def test_chained_operations_are_evaluated_left_to_right():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", "+", "2", "*", "3", "="])

    # Assert
    assert calc.display == "9"


def test_repeated_decimal_point_is_ignored():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", ".", ".", "5"])

    # Assert
    assert calc.display == "1.5"


def test_whole_number_result_of_decimals_has_no_decimal_point():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1", ".", "5", "+", "1", ".", "5", "="])

    # Assert
    assert calc.display == "3"


def test_clear_resets_display_to_zero():
    # Arrange
    calc = Calculator()
    press_all(calc, ["1", "2", "+", "3"])

    # Act
    calc.press("C")

    # Assert
    assert calc.display == "0"


def test_division_by_zero_displays_error():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["5", "/", "0", "="])

    # Assert
    assert calc.display == "Error"


def test_decimal_point_first_shows_leading_zero():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, [".", "5"])

    # Assert
    assert calc.display == "0.5"


def test_error_ignores_buttons_other_than_clear():
    # Arrange
    calc = Calculator()
    press_all(calc, ["5", "/", "0", "="])

    # Act
    press_all(calc, ["+", "3", "="])

    # Assert
    assert calc.display == "Error"


def test_decimal_addition_has_no_floating_point_error():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["0", ".", "1", "+", "0", ".", "2", "="])

    # Assert
    assert calc.display == "0.3"


def test_digits_beyond_twelve_are_ignored():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["1"] * 13)

    # Assert
    assert calc.display == "111111111111"


def test_decimal_point_does_not_count_toward_digit_limit():
    # Arrange
    calc = Calculator()
    press_all(calc, ["1"] * 12)

    # Act
    calc.press(".")

    # Assert
    assert calc.display == "111111111111."


def test_result_with_too_many_decimals_is_rounded_to_twelve_digits():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["2", "/", "3", "="])

    # Assert
    assert calc.display == "0.66666666667"


def test_result_beyond_twelve_integer_digits_displays_error():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["9"] * 12 + ["+", "1", "="])

    # Assert
    assert calc.display == "Error"


def test_result_rounding_up_beyond_twelve_digits_displays_error():
    # Arrange
    calc = Calculator()

    # Act
    press_all(calc, ["9"] * 12 + ["+", "0", ".", "6", "="])

    # Assert
    assert calc.display == "Error"
