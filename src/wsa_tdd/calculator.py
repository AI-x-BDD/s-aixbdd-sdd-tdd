from decimal import ROUND_HALF_UP, Decimal

MAX_DIGITS = 12


class Calculator:
    def __init__(self):
        self._clear()

    def _clear(self):
        self.display = "0"
        self._operand = None
        self._operator = None
        self._starting_new_number = False

    def press(self, button_id):
        if button_id == "C":
            self._clear()
        elif self.display == "Error":
            pass
        elif button_id in ("+", "-", "*", "/"):
            if self._operator is not None and not self._starting_new_number:
                self.display = self._calculate()
            self._operand = Decimal(self.display)
            self._operator = button_id
            self._starting_new_number = True
        elif button_id == "=":
            self.display = self._calculate()
        elif button_id == "." and "." in self.display:
            pass
        elif self.display == "0" or self._starting_new_number:
            self.display = "0." if button_id == "." else button_id
            self._starting_new_number = False
        elif button_id == "." or sum(c.isdigit() for c in self.display) < MAX_DIGITS:
            self.display += button_id

    def _calculate(self):
        operand = Decimal(self.display)
        if self._operator == "+":
            result = self._operand + operand
        elif self._operator == "-":
            result = self._operand - operand
        elif self._operator == "*":
            result = self._operand * operand
        elif operand == 0:
            return "Error"
        else:
            result = self._operand / operand
        integer_digits = len(str(int(abs(result))))
        if integer_digits > MAX_DIGITS:
            return "Error"
        decimal_places = MAX_DIGITS - integer_digits
        rounded = result.quantize(Decimal(1).scaleb(-decimal_places), ROUND_HALF_UP)
        if len(str(int(abs(rounded)))) > MAX_DIGITS:
            return "Error"
        return format(rounded.normalize(), "f")
