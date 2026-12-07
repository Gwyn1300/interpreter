
import unittest

from identifiers.identifier_table import (
    Identifier,
    IdentifierTable,
    DuplicateIdentifierError,
    UndefinedIdentifierError,
    ScopeError,
)


class TestIdentifierTable(unittest.TestCase):

    def setUp(self):
        self.table = IdentifierTable(capacity=5)

    def test_insert_and_lookup(self):
        self.table.insert(Identifier("x", "int"))

        result = self.table.lookup("x")

        self.assertEqual(result.name, "x")
        self.assertEqual(result.data_type, "int")

    def test_duplicate_identifier(self):
        self.table.insert(Identifier("x", "int"))

        with self.assertRaises(DuplicateIdentifierError):
            self.table.insert(Identifier("x", "float"))

    def test_undefined_identifier(self):
        with self.assertRaises(UndefinedIdentifierError):
            self.table.lookup("unknown")

    def test_collision(self):
        # Проверяем, что несколько записей
        # могут находиться в одной цепочке.
        self.table.insert(Identifier("a", "int"))
        self.table.insert(Identifier("f", "float"))

        self.assertEqual(self.table.lookup("a").name, "a")
        self.assertEqual(self.table.lookup("f").name, "f")

    def test_nested_scope(self):
        self.table.insert(
            Identifier("x", "int", value=10, initialized=True)
        )

        self.table.enter_scope()

        self.table.insert(
            Identifier("x", "float", value=2.5, initialized=True)
        )

        self.assertEqual(self.table.lookup("x").value, 2.5)

        self.table.exit_scope()

        self.assertEqual(self.table.lookup("x").value, 10)

    def test_scope_cleanup(self):
        self.table.enter_scope()
        self.table.insert(Identifier("y", "int"))

        self.table.exit_scope()

        with self.assertRaises(UndefinedIdentifierError):
            self.table.lookup("y")

    def test_assign(self):
        self.table.insert(
            Identifier("x", "int", value=10, initialized=True)
        )

        self.table.assign("x", 25)

        self.assertEqual(self.table.lookup("x").value, 25)

    def test_assign_constant(self):
        self.table.insert(
            Identifier(
                "MAX",
                "int",
                is_const=True,
                value=100,
                initialized=True,
            )
        )

        with self.assertRaises(ValueError):
            self.table.assign("MAX", 200)

    def test_exit_global_scope(self):
        with self.assertRaises(ScopeError):
            self.table.exit_scope()

    def test_get_by_index_after_scope_exit(self):
        self.table.enter_scope()
    
        identifier = Identifier("y", "int")
        self.table.insert(identifier)
    
        index = identifier.index
    
        self.table.exit_scope()
    
        result = self.table.get_by_index(index)
    
        self.assertIs(result, identifier)
        self.assertEqual(result.name, "y")

if __name__ == "__main__":
    unittest.main()
