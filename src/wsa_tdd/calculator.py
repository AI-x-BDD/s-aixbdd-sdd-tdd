class Calculator:
    def __init__(self):
        self.display = "0"

    def press(self, button_id):
        if self.display == "0":
            self.display = button_id
        else:
            self.display += button_id
