
from poliz.entries import EntryType, PostfixEntry
from poliz.commands import Command


class PolizGenerator:

    def __init__(self):
        self.entries: list[PostfixEntry] = []

    @property
    def position(self) -> int:
        return len(self.entries)

    def write_cmd(
        self,
        cmd: Command,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        self.entries.append(
            PostfixEntry(EntryType.CMD, cmd, line, column)
        )

    def write_var(
        self,
        index: int,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        self.entries.append(
            PostfixEntry(EntryType.VAR, index, line, column)
        )

    def write_const(
        self,
        index: int,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        self.entries.append(
            PostfixEntry(EntryType.CONST, index, line, column)
        )

    def write_cmd_ptr(
        self,
        ptr: int,
        line: int | None = None,
        column: int | None = None,
    ) -> int:
        index = self.position

        self.entries.append(
            PostfixEntry(EntryType.CMD_PTR, ptr, line, column)
        )

        return index

    def set_cmd_ptr(self, index: int, ptr: int) -> None:
        if not 0 <= index < self.position:
            raise IndexError("Некорректный индекс элемента ПОЛИЗ")

        entry = self.entries[index]

        if entry.type != EntryType.CMD_PTR:
            raise ValueError(
                "Указанный элемент не является адресом перехода"
            )

        entry.index = ptr

    def get_entries(self) -> list[PostfixEntry]:
        return self.entries

    
    def dump(self, identifier_table, constant_table):
        lines = []
    
        for i, entry in enumerate(self.entries):
            if entry.type == EntryType.VAR:
                identifier = identifier_table.get_by_index(entry.index)
                text = f"{i}: переменная {identifier.name}"
    
            elif entry.type == EntryType.CONST:
                value = constant_table.get(entry.index)
                text = f"{i}: константа {value}"
    
            elif entry.type == EntryType.CMD:
                command = Command(entry.index)
                text = f"{i}: операция {command.name}"
    
            elif entry.type == EntryType.CMD_PTR:
                text = f"{i}: адрес перехода {entry.index}"
    
            else:
                text = f"{i}: неизвестный элемент"
    
            lines.append(text)
    
        return "\n".join(lines)
    
    