import unittest

from vm.virtual_machine import VirtualMachine
from poliz.entries import EntryType, PostfixEntry
from poliz.constants import ConstantTable
from identifiers.identifier_table import (
    Identifier,
    IdentifierTable,
)
from poliz.commands import Command
from unittest.mock import patch

class TestVirtualMachine(unittest.TestCase):

    def setUp(self):
        self.identifiers = IdentifierTable()
        self.identifiers.insert(Identifier("a", "int"))

        self.constants = ConstantTable()
        self.constants.add(42)

        self.vm = VirtualMachine(
            entries=[],
            identifier_table=self.identifiers,
            constant_table=self.constants,
        )

    def test_push_constant(self):
        entry = PostfixEntry(EntryType.CONST, 0)

        self.vm.push_elm(entry)

        self.assertEqual(self.vm.stack, [42])

    def test_push_variable_reference(self):
        entry = PostfixEntry(EntryType.VAR, 0)

        self.vm.push_elm(entry)

        self.assertIs(
            self.vm.stack[0],
            self.identifiers.get_by_index(0)
        )

    def test_push_command_pointer(self):
        entry = PostfixEntry(EntryType.CMD_PTR, 15)

        self.vm.push_elm(entry)

        self.assertEqual(self.vm.stack, [15])

    def test_push_and_pop_value(self):
        self.vm.push_val(10)
        self.vm.push_val(20)

        self.assertEqual(self.vm.pop_val(), 20)
        self.assertEqual(self.vm.pop_val(), 10)

    def test_pop_empty_stack(self):
        with self.assertRaises(RuntimeError):
            self.vm.pop_val()

    def test_set_variable(self):
        identifier = self.identifiers.get_by_index(0)

        self.vm.push_elm(
            PostfixEntry(EntryType.VAR, 0)
        )
        self.vm.push_val(42)

        self.vm.set_var_and_pop()

        self.assertEqual(identifier.value, 42)
        self.assertTrue(identifier.initialized)
        self.assertEqual(self.vm.stack, [])


    def test_set_constant_error(self):
        identifier = self.identifiers.get_by_index(0)
        identifier.is_const = True
        self.vm.initialized_constants.add(identifier.index)

        self.vm.push_elm(
            PostfixEntry(EntryType.VAR, 0)
        )
        self.vm.push_val(100)

        with self.assertRaises(RuntimeError):
            self.vm.set_var_and_pop()


    def test_set_without_variable_reference(self):
        self.vm.push_val(42)
        self.vm.push_val(10)

        with self.assertRaises(RuntimeError):
            self.vm.set_var_and_pop()

    def test_execute_set(self):
        identifier = self.identifiers.get_by_index(0)

        self.vm.push_elm(PostfixEntry(EntryType.VAR, 0))
        self.vm.push_val(42)

        self.vm.execute_set()

        self.assertEqual(identifier.value, 42)
        self.assertTrue(identifier.initialized)
        self.assertEqual(self.vm.stack, [])

    def test_execute_add(self):
        self.vm.push_val(10)
        self.vm.push_val(5)

        self.vm.execute_add()

        self.assertEqual(self.vm.stack, [15])


    def test_execute_add_negative(self):
        self.vm.push_val(-10)
        self.vm.push_val(5)

        self.vm.execute_add()

        self.assertEqual(self.vm.stack, [-5])

    def test_execute_sub(self):
        self.vm.push_val(10)
        self.vm.push_val(3)

        self.vm.execute_sub()

        self.assertEqual(self.vm.stack, [7])


    def test_execute_sub_negative(self):
        self.vm.push_val(3)
        self.vm.push_val(10)

        self.vm.execute_sub()

        self.assertEqual(self.vm.stack, [-7])

    def test_execute_mul(self):
        self.vm.push_val(6)
        self.vm.push_val(7)

        self.vm.execute_mul()

        self.assertEqual(self.vm.stack, [42])


    def test_execute_mul_negative(self):
        self.vm.push_val(-6)
        self.vm.push_val(7)

        self.vm.execute_mul()

        self.assertEqual(self.vm.stack, [-42])


    def test_execute_mul_zero(self):
        self.vm.push_val(10)
        self.vm.push_val(0)

        self.vm.execute_mul()

        self.assertEqual(self.vm.stack, [0])

    def test_execute_div(self):
        self.vm.push_val(20)
        self.vm.push_val(4)

        self.vm.execute_div()

        self.assertEqual(self.vm.stack, [5])


    def test_execute_div_fractional(self):
        self.vm.push_val(7)
        self.vm.push_val(2)

        self.vm.execute_div()

        self.assertEqual(self.vm.stack, [3.5])


    def test_execute_div_by_zero(self):
        self.vm.push_val(10)
        self.vm.push_val(0)

        with self.assertRaisesRegex(RuntimeError, "Деление на ноль"):
            self.vm.execute_div()

    def test_execute_and_true(self):
        self.vm.push_val(True)
        self.vm.push_val(True)

        self.vm.execute_and()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_and_false(self):
        self.vm.push_val(True)
        self.vm.push_val(False)

        self.vm.execute_and()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_and_both_false(self):
        self.vm.push_val(False)
        self.vm.push_val(False)

        self.vm.execute_and()

        self.assertEqual(self.vm.stack, [False])

    def test_execute_or_true(self):
        self.vm.push_val(True)
        self.vm.push_val(False)

        self.vm.execute_or()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_or_false(self):
        self.vm.push_val(False)
        self.vm.push_val(False)

        self.vm.execute_or()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_or_both_true(self):
        self.vm.push_val(True)
        self.vm.push_val(True)

        self.vm.execute_or()

        self.assertEqual(self.vm.stack, [True])

    def test_execute_not_true(self):
        self.vm.push_val(True)

        self.vm.execute_not()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_not_false(self):
        self.vm.push_val(False)

        self.vm.execute_not()

        self.assertEqual(self.vm.stack, [True])

    def test_execute_cmpe_equal(self):
        self.vm.push_val(10)
        self.vm.push_val(10)

        self.vm.execute_cmpe()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_cmpe_not_equal(self):
        self.vm.push_val(10)
        self.vm.push_val(5)

        self.vm.execute_cmpe()

        self.assertEqual(self.vm.stack, [False])

    def test_execute_cmpne_true(self):
        self.vm.push_val(10)
        self.vm.push_val(5)

        self.vm.execute_cmpne()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_cmpne_false(self):
        self.vm.push_val(10)
        self.vm.push_val(10)

        self.vm.execute_cmpne()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_cmpl_true(self):
        self.vm.push_val(3)
        self.vm.push_val(5)

        self.vm.execute_cmpl()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_cmpl_false(self):
        self.vm.push_val(7)
        self.vm.push_val(5)

        self.vm.execute_cmpl()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_cmple_true(self):
        self.vm.push_val(5)
        self.vm.push_val(5)

        self.vm.execute_cmple()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_cmple_false(self):
        self.vm.push_val(7)
        self.vm.push_val(5)

        self.vm.execute_cmple()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_cmpg_true(self):
        self.vm.push_val(10)
        self.vm.push_val(5)

        self.vm.execute_cmpg()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_cmpg_false(self):
        self.vm.push_val(3)
        self.vm.push_val(5)

        self.vm.execute_cmpg()

        self.assertEqual(self.vm.stack, [False])


    def test_execute_cmpge_true(self):
        self.vm.push_val(5)
        self.vm.push_val(5)

        self.vm.execute_cmpge()

        self.assertEqual(self.vm.stack, [True])


    def test_execute_cmpge_false(self):
        self.vm.push_val(3)
        self.vm.push_val(5)

        self.vm.execute_cmpge()

        self.assertEqual(self.vm.stack, [False])

    def test_execute_jmp(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JMP),
            PostfixEntry(EntryType.CMD_PTR, 5),
        ]

        self.vm.pos = 0
        self.vm.execute_jmp()

        self.assertEqual(self.vm.pos, 5)


    def test_execute_jmp_without_pointer(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JMP),
        ]

        self.vm.pos = 0

        with self.assertRaisesRegex(RuntimeError, "Отсутствует адрес перехода JMP"):
            self.vm.execute_jmp()


    def test_execute_jmp_invalid_pointer(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JMP),
            PostfixEntry(EntryType.CONST, 0),
        ]

        self.vm.pos = 0

        with self.assertRaisesRegex(RuntimeError, "После JMP ожидался адрес перехода"):
            self.vm.execute_jmp()

    def test_execute_jz_false(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
            PostfixEntry(EntryType.CMD_PTR, 5),
        ]

        self.vm.pos = 0
        self.vm.push_val(False)

        self.vm.execute_jz()

        self.assertEqual(self.vm.pos, 5)
        self.assertEqual(self.vm.stack, [])


    def test_execute_jz_true(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
            PostfixEntry(EntryType.CMD_PTR, 5),
        ]

        self.vm.pos = 0
        self.vm.push_val(True)

        self.vm.execute_jz()

        self.assertEqual(self.vm.pos, 2)
        self.assertEqual(self.vm.stack, [])


    def test_execute_jz_without_pointer(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
        ]

        self.vm.pos = 0
        self.vm.push_val(False)

        with self.assertRaisesRegex(RuntimeError, "Отсутствует адрес перехода JZ"):
            self.vm.execute_jz()


    def test_execute_jz_invalid_pointer(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
            PostfixEntry(EntryType.CONST, 0),
        ]

        self.vm.pos = 0
        self.vm.push_val(False)

        with self.assertRaisesRegex(RuntimeError, "После JZ ожидался адрес перехода"):
            self.vm.execute_jz()


    def test_execute_jz_invalid_condition(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
            PostfixEntry(EntryType.CMD_PTR, 5),
        ]

        self.vm.pos = 0
        self.vm.push_val(10)

        with self.assertRaisesRegex(RuntimeError, "Условие JZ должно иметь тип bool"):
            self.vm.execute_jz()


    def test_execute_arithmetic_program(self):
        identifier = Identifier("x", "int")
        self.identifiers.insert(identifier)

        const_10 = self.constants.add(10)
        const_5 = self.constants.add(5)

        self.vm.entries = [
            PostfixEntry(EntryType.VAR, identifier.index),
            PostfixEntry(EntryType.CONST, const_10),
            PostfixEntry(EntryType.CONST, const_5),
            PostfixEntry(EntryType.CMD, Command.ADD),
            PostfixEntry(EntryType.CMD, Command.SET),
        ]

        self.vm.execute()

        self.assertEqual(identifier.value, 15)
        self.assertTrue(identifier.initialized)
        self.assertEqual(self.vm.stack, [])

    def test_execute_write(self):
        self.vm.push_val(42)

        with patch("builtins.print") as mock_print:
            self.vm.execute_write()

        mock_print.assert_called_once_with(42)
        self.assertEqual(self.vm.stack, [])

    def test_execute_write_string(self):
        self.vm.push_val("Hello")

        with patch("builtins.print") as mock_print:
            self.vm.execute_write()

        mock_print.assert_called_once_with("Hello")
        self.assertEqual(self.vm.stack, [])

    def test_execute_write_empty_stack(self):
        with self.assertRaisesRegex(
            RuntimeError,
            "Стек виртуальной машины пуст"
        ):
            self.vm.execute_write()

    def test_execute_write_program(self):
        const_index = self.constants.add(42)

        self.vm.entries = [
            PostfixEntry(EntryType.CONST, const_index),
            PostfixEntry(EntryType.CMD, Command.WRITE),
        ]

        with patch("builtins.print") as mock_print:
            self.vm.execute()

        mock_print.assert_called_once_with(42)
        self.assertEqual(self.vm.stack, [])

    def test_execute_read_int(self):
        identifier = self.identifiers.get_by_index(0)

        self.vm.push_elm(PostfixEntry(EntryType.VAR, 0))

        with patch("builtins.input", return_value="123"):
            self.vm.execute_read()

        self.assertEqual(identifier.value, 123)
        self.assertTrue(identifier.initialized)
        self.assertEqual(self.vm.stack, [])


    def test_execute_read_float(self):
        identifier = Identifier("number", "float")
        self.identifiers.insert(identifier)

        self.vm.push_elm(
            PostfixEntry(EntryType.VAR, identifier.index)
        )

        with patch("builtins.input", return_value="3.14"):
            self.vm.execute_read()

        self.assertEqual(identifier.value, 3.14)
        self.assertTrue(identifier.initialized)


    def test_execute_read_bool(self):
        identifier = Identifier("flag", "bool")
        self.identifiers.insert(identifier)

        self.vm.push_elm(
            PostfixEntry(EntryType.VAR, identifier.index)
        )

        with patch("builtins.input", return_value="true"):
            self.vm.execute_read()

        self.assertIs(identifier.value, True)
        self.assertTrue(identifier.initialized)


    def test_execute_read_string(self):
        identifier = Identifier("name", "string")
        self.identifiers.insert(identifier)

        self.vm.push_elm(
            PostfixEntry(EntryType.VAR, identifier.index)
        )

        with patch("builtins.input", return_value="Alex"):
            self.vm.execute_read()

        self.assertEqual(identifier.value, "Alex")
        self.assertTrue(identifier.initialized)


    def test_execute_read_invalid_int(self):
        identifier = self.identifiers.get_by_index(0)

        self.vm.push_elm(PostfixEntry(EntryType.VAR, 0))

        with patch("builtins.input", return_value="abc"):
            with self.assertRaisesRegex(
                RuntimeError,
                "Введено некорректное значение"
            ):
                self.vm.execute_read()


    def test_execute_read_constant_error(self):
        identifier = self.identifiers.get_by_index(0)
        identifier.is_const = True

        self.vm.push_elm(PostfixEntry(EntryType.VAR, 0))

        with self.assertRaisesRegex(RuntimeError, "Нельзя изменить константу"):
            self.vm.execute_read()

    def test_execute_read_add_write_program(self):
        identifier = Identifier("x", "int")
        self.identifiers.insert(identifier)
    
        const_index = self.constants.add(10)
    
        self.vm.entries = [
            # READ x
            PostfixEntry(EntryType.VAR, identifier.index),
            PostfixEntry(EntryType.CMD, Command.READ),
    
            # x + 10
            PostfixEntry(EntryType.VAR, identifier.index),
            PostfixEntry(EntryType.CONST, const_index),
            PostfixEntry(EntryType.CMD, Command.ADD),
    
            # WRITE result
            PostfixEntry(EntryType.CMD, Command.WRITE),
        ]
    
        with patch("builtins.input", return_value="5"):
            with patch("builtins.print") as mock_print:
                self.vm.execute()
    
        mock_print.assert_called_once_with(15)
        self.assertEqual(identifier.value, 5)
        self.assertTrue(identifier.initialized)
        self.assertEqual(self.vm.stack, [])

    
    def test_step_push_constant(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CONST, 0),
        ]

        self.assertTrue(self.vm.step())

        self.assertEqual(self.vm.stack, [42])
        self.assertEqual(self.vm.pos, 1)


    def test_step_execute_command(self):
        const_10 = self.constants.add(10)
        const_5 = self.constants.add(5)

        self.vm.entries = [
            PostfixEntry(EntryType.CONST, const_10),
            PostfixEntry(EntryType.CONST, const_5),
            PostfixEntry(EntryType.CMD, Command.ADD),
        ]

        # Первый шаг: помещаем 10 в стек.
        self.assertTrue(self.vm.step())
        self.assertEqual(self.vm.stack, [10])
        self.assertEqual(self.vm.pos, 1)

        # Второй шаг: помещаем 5 в стек.
        self.assertTrue(self.vm.step())
        self.assertEqual(self.vm.stack, [10, 5])
        self.assertEqual(self.vm.pos, 2)

        # Третий шаг: выполняем сложение.
        self.assertTrue(self.vm.step())
        self.assertEqual(self.vm.stack, [15])
        self.assertEqual(self.vm.pos, 3)


    def test_step_finished(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CONST, 0),
        ]

        self.vm.step()

        self.assertFalse(self.vm.step())
        self.assertEqual(self.vm.pos, 1)
        self.assertEqual(self.vm.stack, [42])

    def test_step_jmp(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JMP),
            PostfixEntry(EntryType.CMD_PTR, 3),
            PostfixEntry(EntryType.CONST, 0),
        ]
    
        self.assertTrue(self.vm.step())
    
        self.assertEqual(self.vm.pos, 3)
        self.assertEqual(self.vm.stack, [])
    
    
    def test_step_jz_false(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
            PostfixEntry(EntryType.CMD_PTR, 3),
            PostfixEntry(EntryType.CONST, 0),
        ]
    
        self.vm.push_val(False)
    
        self.assertTrue(self.vm.step())
    
        self.assertEqual(self.vm.pos, 3)
        self.assertEqual(self.vm.stack, [])
    
    
    def test_step_jz_true(self):
        self.vm.entries = [
            PostfixEntry(EntryType.CMD, Command.JZ),
            PostfixEntry(EntryType.CMD_PTR, 3),
            PostfixEntry(EntryType.CONST, 0),
        ]
    
        self.vm.push_val(True)
    
        self.assertTrue(self.vm.step())
    
        self.assertEqual(self.vm.pos, 2)
        self.assertEqual(self.vm.stack, [])

if __name__ == "__main__":
    unittest.main()