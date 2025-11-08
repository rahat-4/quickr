import unittest
from automation.datatool.manager import manager
from datetime import datetime

class TestLogical(unittest.TestCase):

    def test_exact_positive(self):
        result = manager.execute('Logical.exact', [1, 1, 1])
        self.assertTrue(result)

    def test_exact_negative(self):
        result = manager.execute('Logical.exact', [1, 1, 2])
        self.assertFalse(result)

    def test_exact_empty(self):
        with self.assertRaises(ValueError):
            manager.execute('Logical.exact', [])

    def test_not_exact_positive(self):
        result = manager.execute('Logical.not_exact', [1, 2])
        self.assertTrue(result)

    def test_not_exact_negative(self):
        result = manager.execute('Logical.not_exact', [1, 1])
        self.assertFalse(result)

    def test_not_exact_invalid_length(self):
        with self.assertRaises(ValueError):
            manager.execute('Logical.not_exact', [1, 2, 3])

    def test_lt_positive(self):
        result = manager.execute('Logical.lt', [1, 2])
        self.assertTrue(result)

    def test_lt_negative(self):
        result = manager.execute('Logical.lt', [2, 1])
        self.assertFalse(result)

    def test_lt_invalid_length(self):
        with self.assertRaises(ValueError):
            manager.execute('Logical.lt', [1])

    def test_lte_positive(self):
        result = manager.execute('Logical.lte', [1, 1])
        self.assertTrue(result)

    def test_lte_negative(self):
        result = manager.execute('Logical.lte', [2, 1])
        self.assertFalse(result)

    def test_gt_positive(self):
        result = manager.execute('Logical.gt', [2, 1])
        self.assertTrue(result)

    def test_gt_negative(self):
        result = manager.execute('Logical.gt', [1, 2])
        self.assertFalse(result)

    def test_gte_positive(self):
        result = manager.execute('Logical.gte', [2, 2])
        self.assertTrue(result)

    def test_gte_negative(self):
        result = manager.execute('Logical.gte', [1, 2])
        self.assertFalse(result)

    def test_isnull_positive(self):
        result = manager.execute('Logical.isnull', None)
        print(result)
        self.assertTrue(result)

    def test_isnull_negative(self):
        result = manager.execute('Logical.isnull', [1])
        self.assertFalse(result)

    def test_is_notnull_positive(self):
        result = manager.execute('Logical.is_notnull', [1])
        self.assertTrue(result)

    def test_range_positive(self):
        result = manager.execute('Logical.range', [5, 1, 10])
        self.assertTrue(result)

    def test_range_negative(self):
        result = manager.execute('Logical.range', [15, 1, 10])
        self.assertFalse(result)

    def test_lengthEqual_positive(self):
        result = manager.execute('Logical.lengthEqual', ['test', 4])
        self.assertTrue(result)

    def test_lengthEqual_negative(self):
        result = manager.execute('Logical.lengthEqual', ['test', 5])
        self.assertFalse(result)

    def test_icontains_positive(self):
        result = manager.execute('Logical.icontains', ['Hello World', 'hello'])
        self.assertTrue(result)

    def test_icontains_negative(self):
        result = manager.execute('Logical.icontains', ['Hello World', 'worlds'])
        self.assertFalse(result)

    def test_contains_positive(self):
        result = manager.execute('Logical.contains', ['Hello World', 'World'])
        self.assertTrue(result)

    def test_contains_negative(self):
        result = manager.execute('Logical.contains', ['Hello World', 'worlds'])
        self.assertFalse(result)

    def test_startswith_positive(self):
        result = manager.execute('Logical.startswith', ['Hello World', 'Hello'])
        self.assertTrue(result)

    def test_startswith_negative(self):
        result = manager.execute('Logical.startswith', ['Hello World', 'World'])
        print(result)
        self.assertFalse(result)

    def test_endswith_positive(self):
        result = manager.execute('Logical.endswith', ['Hello World', 'World'])
        self.assertTrue(result)

    def test_endswith_negative(self):
        result = manager.execute('Logical.endswith', ['Hello World', 'Hello'])
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
