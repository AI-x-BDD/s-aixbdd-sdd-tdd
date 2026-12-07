import re
from decimal import Decimal

_OPERATORS = "+-×÷"
_ERROR = "Error"
_TOKEN = re.compile(r"[\d.]+|[+\-×÷]")
_OPERATOR = re.compile(r"[+\-×÷]")


class Calculator:
    def __init__(self) -> None:
        self._display = "0"
        self._just_calculated = False

    @property
    def display(self) -> str:
        return self._display

    def press(self, button_id: str) -> None:
        if button_id == "C":
            self._clear()
        elif button_id == "=":
            self._calculate()
            self._just_calculated = True
        elif button_id in _OPERATORS:
            self._press_operator(button_id)
        elif button_id == ".":
            self._press_decimal_point()
        else:
            self._press_digit(button_id)

    def _clear(self) -> None:
        self._display = "0"
        self._just_calculated = False

    def _calculate(self) -> None:
        if self._display == _ERROR:
            return
        try:
            self._display = _format(_evaluate(_tokenize(self._display)))
        except ZeroDivisionError:
            self._display = _ERROR

    def _start_new_entry_if_needed(self) -> None:
        if self._display == _ERROR or self._just_calculated:
            self._clear()

    def _press_operator(self, operator: str) -> None:
        if self._display == _ERROR:
            self._clear()
        self._just_calculated = False
        if self._display[-1] in _OPERATORS:
            self._display = self._display[:-1] + operator
        else:
            self._display += operator

    def _press_decimal_point(self) -> None:
        self._start_new_entry_if_needed()
        if "." in _OPERATOR.split(self._display)[-1]:
            return
        if self._display[-1] in _OPERATORS:
            self._display += "0."
        else:
            self._display += "."

    def _press_digit(self, digit: str) -> None:
        self._start_new_entry_if_needed()
        if self._display == "0":
            self._display = digit
        else:
            self._display += digit


def _tokenize(expression: str) -> list[str]:
    tokens = _TOKEN.findall(expression)
    if tokens[0] == "-":
        tokens.insert(0, "0")
    return tokens


def _evaluate(tokens: list[str]) -> Decimal:
    terms = [Decimal(tokens[0])]
    for operator, number in zip(tokens[1::2], tokens[2::2]):
        value = Decimal(number)
        if operator == "×":
            terms[-1] *= value
        elif operator == "÷":
            if value == 0:
                raise ZeroDivisionError
            terms[-1] /= value
        elif operator == "-":
            terms.append(-value)
        else:
            terms.append(value)
    return sum(terms, Decimal(0))


def _format(value: Decimal) -> str:
    if value == value.to_integral_value():
        return format(value.normalize(), "f")
    rounded = value.quantize(Decimal(1).scaleb(value.adjusted() - 8))
    return format(rounded.normalize(), "f")
