import unittest
from automation.datatool.manager import manager

class TestDataOperator(unittest.TestCase):

    def test_filter_elements_positive(self):
        result = manager.execute('DataOperator.filter_elements', [1, 2, 3, -1, -2, 'positive'])
        self.assertEqual(result, [1, 2, 3])

    def test_filter_elements_negative(self):
        result = manager.execute('DataOperator.filter_elements', [1, 2, 3, -1, -2, 'negative'])
        self.assertEqual(result, [-1, -2])

    def test_filter_elements_non_zero(self):
        result = manager.execute('DataOperator.filter_elements', [1, 0, -2, 'non_zero'])
        self.assertEqual(result, [1, -2])

    def test_pluck_valid(self):
        input_data = [{'name': 'Alice'}, {'name': 'Bob'}, {'name': 'Charlie'}, 'name']
        result = manager.execute('DataOperator.pluck', input_data)
        self.assertEqual(result, ['Alice', 'Bob', 'Charlie'])

    def test_withGroup_by_property(self):
        input_data = [{'name': 'Alice', 'age': 30}, {'name': 'Bob', 'age': 25}, {'name': 'Charlie', 'age': 30}, 'age']
        result = manager.execute('DataOperator.withGroup', input_data)
        expected = {30: [{'name': 'Alice', 'age': 30}, {'name': 'Charlie', 'age': 30}], 25: [{'name': 'Bob', 'age': 25}]}
        self.assertEqual(result, expected)

    def test_merge(self):
        input_data = [{'a': 1}, {'b': 2}, {'c': 3}]
        result = manager.execute('DataOperator.merge', input_data)
        expected = {'a': 1, 'b': 2, 'c': 3}
        self.assertEqual(result, expected)

    def test_pick_valid(self):
        input_data = [{'name': 'Alice', 'age': 30}, {'name': 'Bob', 'age': 25}, ['name']]
        result = manager.execute('DataOperator.pick', input_data)
        expected = [{'name': 'Alice'}, {'name': 'Bob'}]
        self.assertEqual(result, expected)

    def test_extend_dict(self):
        input_data = [{'a': 1}, {'b': 2}, {'c': 3}, {'d': 4}]
        result = manager.execute('DataOperator.extend', input_data + [{'e': 5}])
        expected = {'a': 1, 'b': 2, 'c': 3, 'd': 4, 'e': 5}
        self.assertEqual(result, expected)

    def test_get(self):
        input_data = [{'a': {'b': {'c': 1}}}, ['a', 'b', 'c']]
        result = manager.execute('DataOperator.get', input_data)
        self.assertEqual(result, 1)

    def test_getObject(self):
        input_data = [{'a': {'b': {'c': {'d': 2}}}}, ['a', 'b', 'c']]
        result = manager.execute('DataOperator.getObject', input_data)
        self.assertEqual(result, {'d': 2})

    def test_JSONparse(self):
        json_string = '{"name": "Alice", "age": 30}'
        result = manager.execute('DataOperator.JSONparse', json_string)  # Pass json_string directly
        expected_result = {"name": "Alice", "age": 30}
        self.assertEqual(result, expected_result)


    def test_JSONstringify(self):
        obj = {'name': 'Alice', 'age': 30}
        result = manager.execute('DataOperator.JSONstringify', obj)
        expected = '{"name": "Alice", "age": 30}'
        self.assertEqual(result, expected)

    def test_toPath(self):
        path_string = 'a.b.c'
        result = manager.execute('DataOperator.toPath', path_string)
        self.assertEqual(result, ['a', 'b', 'c'])

if __name__ == '__main__':
    unittest.main()
