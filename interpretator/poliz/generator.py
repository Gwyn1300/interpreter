
from poliz.entries import EntryType, PostfixEntry
from poliz.commands import Command


class PolizGenerator:

    def __init__(self):
        self.entries: list[PostfixEntry] = []

    @property
    def position(self) -> int:
        """Возвращает индекс следующего элемента ПОЛИЗ."""
        return len(self.entries)

    def write_cmd(self, cmd: Command) -> None:
        """Добавляет команду."""
        self.entries.append(
            PostfixEntry(EntryType.CMD, cmd)
        )

    def write_var(self, index: int) -> None:
        """Добавляет ссылку на переменную."""
        self.entries.append(
            PostfixEntry(EntryType.VAR, index)
        )

    def write_const(self, index: int) -> None:
        """Добавляет ссылку на константу."""
        self.entries.append(
            PostfixEntry(EntryType.CONST, index)
        )

    def write_cmd_ptr(self, ptr: int) -> int:
        """Добавляет адрес перехода и возвращает его индекс."""
        index = self.position

        self.entries.append(
            PostfixEntry(EntryType.CMD_PTR, ptr)
        )

        return index

    def set_cmd_ptr(self, index: int, ptr: int) -> None:
        """Изменяет ранее записанный адрес перехода."""
        if not 0 <= index < self.position:
            raise IndexError("Некорректный индекс элемента ПОЛИЗ")

        entry = self.entries[index]

        if entry.type != EntryType.CMD_PTR:
            raise ValueError(
                "Указанный элемент не является адресом перехода"
            )

        entry.index = ptr

    def get_entries(self) -> list[PostfixEntry]:
        """Возвращает сформированный ПОЛИЗ."""
        return self.entries

    def dump(self, identifier_table, constant_table):
        for i, entry in enumerate(self.entries):
            if entry.type == EntryType.VAR:
                identifier = identifier_table.get_by_index(entry.index)
                print(f"{i}: переменная {identifier.name}")
    
            elif entry.type == EntryType.CONST:
                value = constant_table.get(entry.index)
                print(f"{i}: константа {value}")
    
            elif entry.type == EntryType.CMD:
                command = Command(entry.index)
                print(f"{i}: операция {command.name}")
    
            elif entry.type == EntryType.CMD_PTR:
                print(f"{i}: адрес перехода {entry.index}")