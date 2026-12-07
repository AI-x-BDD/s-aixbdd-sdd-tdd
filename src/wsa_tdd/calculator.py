class Calculator:
    def __init__(self):
        self.display = "0"
        self._operand = None
        self._starting_new_number = False

    def press(self, button_id):
        if button_id == "+":
            self._operand = int(self.display)
            self._starting_new_number = True
        elif button_id == "=":
            self.display = str(self._operand + int(self.display))
        elif self.display == "0" or self._starting_new_number:
            self.display = button_id
            self._starting_new_number = False
        else:
            self.display += button_id
