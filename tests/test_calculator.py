from wsa_tdd.calculator import Calculator


def test_new_calculator_displays_zero():
    # Act
    calc = Calculator()

    # Assert
    assert calc.display == "0"
