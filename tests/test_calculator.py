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
