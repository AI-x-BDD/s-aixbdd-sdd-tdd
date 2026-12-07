class Calculator:
    def __init__(self):
        self.display = "0"
        self._operand = None
        self._operator = None
        self._starting_new_number = False

    def press(self, button_id):
        if button_id in ("+", "-", "*", "/"):
            if self._operator is not None and not self._starting_new_number:
                self.display = self._calculate()
            self._operand = int(self.display)
            self._operator = button_id
            self._starting_new_number = True
        elif button_id == "=":
            self.display = self._calculate()
        elif button_id == "." and "." in self.display:
            pass
        elif self.display == "0" or self._starting_new_number:
            self.display = button_id
            self._starting_new_number = False
        else:
            self.display += button_id

    def _calculate(self):
        if self._operator == "+":
            return str(self._operand + int(self.display))
        if self._operator == "-":
            return str(self._operand - int(self.display))
        if self._operator == "*":
            return str(self._operand * int(self.display))
        quotient = self._operand / int(self.display)
        return str(int(quotient)) if quotient.is_integer() else str(quotient)
