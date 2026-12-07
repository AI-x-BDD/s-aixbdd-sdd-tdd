class Calculator:
    def __init__(self) -> None:
        self._display = "0"

    @property
    def display(self) -> str:
        return self._display

    def press(self, button_id: str) -> None:
        if button_id == "=":
            self._calculate()
        else:
            self._append(button_id)

    def _calculate(self) -> None:
        if "÷" in self._display:
            left, right = self._display.split("÷")
            self._display = str(int(left) // int(right))
            return
        if "×" in self._display:
            left, right = self._display.split("×")
            self._display = str(int(left) * int(right))
            return
        if "-" in self._display:
            left, right = self._display.split("-")
            self._display = str(int(left) - int(right))
            return
        left, right = self._display.split("+")
        self._display = str(int(left) + int(right))

    def _append(self, button_id: str) -> None:
        if self._display == "0":
            self._display = button_id
        else:
            self._display += button_id
