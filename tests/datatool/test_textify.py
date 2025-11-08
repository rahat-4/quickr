import unittest
from automation.datatool.manager import manager
from typing import List, Union

class TestTextify(unittest.TestCase):

    def test_Capitalize_positive(self):
        result = manager.execute('Textify.Capitalize', 'hello')
        self.assertEqual(result, 'Hello')

    def test_Capitalize_negative(self):
        result = manager.execute('Textify.Capitalize', 'hello world')
        self.assertNotEqual(result, 'hello world')

    def test_CapitalizeAll_positive(self):
        result = manager.execute('Textify.CapitalizeAll', 'hello world')
        self.assertEqual(result, 'Hello World')

    def test_Uppercase_positive(self):
        result = manager.execute('Textify.Uppercase', 'hello')
        self.assertEqual(result, 'HELLO')

    def test_Lowercase_positive(self):
        result = manager.execute('Textify.Lowercase', 'HELLO')
        self.assertEqual(result, 'hello')

    def test_First_positive(self):
        result = manager.execute('Textify.First', ['hello', 3])
        self.assertEqual(result, 'hel')

    def test_Last_positive(self):
        result = manager.execute('Textify.Last', ['hello', 3])
        self.assertEqual(result, 'llo')

    def test_TruncateWords_positive(self):
        result = manager.execute('Textify.TruncateWords', ['hello world this is a test', 3])
        self.assertEqual(result, 'hello world this')

    def test_Trim_positive(self):
        result = manager.execute('Textify.Trim', '  hello  ')
        self.assertEqual(result, 'hello')

    def test_TrimLeft_positive(self):
        result = manager.execute('Textify.TrimLeft', '  hello')
        self.assertEqual(result, 'hello')

    def test_TrimRight_positive(self):
        result = manager.execute('Textify.TrimRight', 'hello  ')
        self.assertEqual(result, 'hello')

    def test_concat_positive(self):
        result = manager.execute('Textify.concat', ['Hello', ' ', 'World'])
        self.assertEqual(result, 'Hello World')

    def test_Chop_positive(self):
        result = manager.execute('Textify.Chop', 'hello')
        self.assertEqual(result, 'hell')

    def test_split_positive(self):
        result = manager.execute('Textify.split', ['hello world', ' '])
        self.assertEqual(result, ['hello', 'world'])

    def test_InputLength_positive(self):
        result = manager.execute('Textify.InputLength', 'hello')
        self.assertEqual(result, 5)

    def test_occurrences_positive(self):
        result = manager.execute('Textify.occurrences', ['hello world', 'o'])
        self.assertEqual(result, 2)

    def test_Reverse_positive(self):
        result = manager.execute('Textify.Reverse', 'hello')
        self.assertEqual(result, 'olleh')

if __name__ == '__main__':
    unittest.main()
