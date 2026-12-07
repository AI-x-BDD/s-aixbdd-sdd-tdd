class Calculator:
    def __init__(self):
        self.display = "0"
        self._operand = None
        self._operator = None
        self._starting_new_number = False

    def press(self, button_id):
        if button_id in ("+", "-", "*", "/"):
            self._operand = int(self.display)
            self._operator = button_id
            self._starting_new_number = True
        elif button_id == "=":
            if self._operator == "+":
                self.display = str(self._operand + int(self.display))
            elif self._operator == "-":
                self.display = str(self._operand - int(self.display))
            elif self._operator == "*":
                self.display = str(self._operand * int(self.display))
            else:
                quotient = self._operand / int(self.display)
                self.display = str(int(quotient)) if quotient.is_integer() else str(quotient)
        elif self.display == "0" or self._starting_new_number:
            self.display = button_id
            self._starting_new_number = False
        else:
            self.display += button_id
