
from enum import Enum, auto
from dataclasses import dataclass


class State(Enum):
    Q0 = auto()
    Q1 = auto()
    Q2 = auto()
    Q3 = auto()
    Q4 = auto()


@dataclass
class CommentResult:
    accepted: bool
    lexeme: str = ""
    end_position: int = 0
    error: str | None = None


class CommentAutomaton:

    def process(self, source: str, position: int) -> CommentResult:
        start = position
        state = State.Q0

        while position < len(source):
            char = source[position]

            if state == State.Q0:
                if char == '/':
                    state = State.Q1
                    position += 1
                else:
                    return CommentResult(
                        accepted=False,
                        end_position=start
                    )

            elif state == State.Q1:
                if char == '/':
                    state = State.Q2
                    position += 1

                elif char == '*':
                    state = State.Q3
                    position += 1

                else:
                    return CommentResult(
                        accepted=False,
                        end_position=start
                    )

            elif state == State.Q2:
                if char == '\n':
                    position += 1
                    break

                position += 1

            elif state == State.Q3:
                if char == '*':
                    if (
                        position + 1 < len(source)
                        and source[position + 1] == '/'
                    ):
                        position += 2
                        state = State.Q4
                        break

                position += 1

        if state == State.Q2:
            return CommentResult(
                accepted=True,
                lexeme=source[start:position],
                end_position=position
            )

        if state == State.Q4:
            return CommentResult(
                accepted=True,
                lexeme=source[start:position],
                end_position=position
            )

        if state == State.Q3:
            return CommentResult(
                accepted=False,
                end_position=start,
                error="Незакрытый многострочный комментарий"
            )

        return CommentResult(
            accepted=False,
            end_position=start
        )
