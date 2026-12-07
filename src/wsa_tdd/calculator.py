from decimal import Decimal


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
            if self._just_calculated:
                self._display = "0"
                self._just_calculated = False
            self._append(button_id)

    def _calculate(self) -> None:
        if "÷" in self._display:
            left, right = self._display.split("÷")
            if int(right) == 0:
                self._display = "Error"
                return
            self._display = str(int(left) // int(right))
            return
        if "-" in self._display:
            left, right = self._display.split("-")
            self._display = str(int(left) - int(right))
            return
        self._display = str(
            sum(self._multiply(term) for term in self._display.split("+"))
        )

    def _multiply(self, term: str) -> Decimal:
        product = Decimal(1)
        for factor in term.split("×"):
            product *= Decimal(factor)
        return product

    def _append(self, button_id: str) -> None:
        if self._display == "0":
            self._display = button_id
        else:
            self._display += button_id
