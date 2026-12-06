
from dataclasses import dataclass
from enum import Enum, auto


class EntryType(Enum):
    CMD = auto()
    VAR = auto()
    CONST = auto()
    CMD_PTR = auto()


@dataclass
class PostfixEntry:
    type: EntryType
    index: int
