import re
from decimal import Decimal

_TOKEN = re.compile(r"[\d.]+|[+\-×÷]")


class Calculator:
    def __init__(self) -> None:
        self._display = "0"
        self._just_calculated = False

    @property
    def display(self) -> str:
        return self._display

    def press(self, button_id: str) -> None:
        if button_id == "C":
            self._display = "0"
        elif button_id == "=":
            self._calculate()
            self._just_calculated = True
        else:
            if self._display == "Error" or (
                self._just_calculated and button_id not in "+-×÷"
            ):
                self._display = "0"
            self._just_calculated = False
            self._append(button_id)

    def _calculate(self) -> None:
        if self._display == "Error":
            return
        tokens = _TOKEN.findall(self._display)
        if tokens[0] == "-":
            tokens.insert(0, "0")
        try:
            self._display = _format(_evaluate(tokens))
        except ZeroDivisionError:
            self._display = "Error"

    def _append(self, button_id: str) -> None:
        if button_id in "+-×÷" and self._display[-1] in "+-×÷":
            self._display = self._display[:-1] + button_id
        elif button_id == "." and "." in re.split(r"[+\-×÷]", self._display)[-1]:
            return
        elif button_id == "." and self._display[-1] in "+-×÷":
            self._display += "0."
        elif self._display == "0" and button_id not in ".+-×÷":
            self._display = button_id
        else:
            self._display += button_id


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
        return str(value.quantize(Decimal(1)))
    rounded = value.quantize(Decimal(1).scaleb(value.adjusted() - 8))
    return format(rounded.normalize(), "f")
