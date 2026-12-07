from wsa_tdd.calculator import Calculator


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
