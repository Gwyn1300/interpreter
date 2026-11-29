
from dataclasses import dataclass


@dataclass
class OperatorResult:
    accepted: bool
    lexeme: str = ""
    end_position: int = 0


class OperatorAutomaton:

    OPERATORS = {
        "+", "-", "*", "/",
        ">", "<", ">=", "<=",
        "=", "==", "<>"
    }

    def process(self, source: str, position: int) -> OperatorResult:
        start = position

        # Сначала проверяем двухсимвольные операторы
        for length in (2, 1):
            end = position + length
            candidate = source[position:end]

            if candidate in self.OPERATORS:
                return OperatorResult(
                    accepted=True,
                    lexeme=candidate,
                    end_position=end
                )

        return OperatorResult(
            accepted=False,
            end_position=start
        )
