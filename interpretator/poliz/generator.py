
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
        elements = []
    
        command_names = {
            Command.ADD: "add",
            Command.SUB: "sub",
            Command.MUL: "mul",
            Command.DIV: "div",
            Command.AND: "and",
            Command.OR: "or",
            Command.NOT: "not",
            Command.CMPE: "cmpe",
            Command.CMPL: "cmpl",
            Command.CMPLE: "cmple",
            Command.CMPG: "cmpg",
            Command.CMPGE: "cmpge",
            Command.SET: "set",
            Command.WRITE: "write",
            Command.READ: "read",
            Command.JMP: "jmp",
            Command.JZ: "jz",
        }
    
        for entry in self.entries:
            if entry.type == EntryType.VAR:
                identifier = identifier_table.get_by_index(entry.index)
                text = identifier.name
    
            elif entry.type == EntryType.CONST:
                value = constant_table.get(entry.index)
                text = str(value)
    
            elif entry.type == EntryType.CMD:
                command = Command(entry.index)
                text = command_names.get(command, command.name.lower())
    
            elif entry.type == EntryType.CMD_PTR:
                text = str(entry.index)
    
            else:
                text = "?"
    
            elements.append(text)
    
        return " ".join(elements)

    
    