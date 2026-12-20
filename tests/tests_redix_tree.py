
import unittest

from src.radix_tree import RadixTree


class TestRadixTree(unittest.TestCase):

    def setUp(self):
        self.tree = RadixTree()

        self.tree.insert("ساختمان", 120)
        self.tree.insert("ساختار", 85)
        self.tree.insert("ساخت", 100)
        self.tree.insert("ساختن", 65)
        self.tree.insert("سلام", 150)
        self.tree.insert("سلامتی", 40)

    def test_search(self):
        self.assertTrue(self.tree.search("ساختمان"))
        self.assertTrue(self.tree.search("ساخت"))
        self.assertFalse(self.tree.search("ساخ"))

    def test_starts_with(self):
        self.assertTrue(self.tree.starts_with("ساخ"))
        self.assertTrue(self.tree.starts_with("ساخت"))
        self.assertFalse(self.tree.starts_with("xyz"))

    def test_autocomplete(self):
        result = self.tree.autocomplete("ساخ", 3)

        self.assertEqual(
            result,
            ["ساختمان", "ساخت", "ساختار"]
        )

    def test_frequency(self):
        self.assertEqual(
            self.tree.get_frequency("ساختمان"),
            120
        )

    def test_duplicate_insert(self):
        self.tree.insert("ساختمان", 10)

        self.assertEqual(
            self.tree.get_frequency("ساختمان"),
            130
        )

        self.assertEqual(len(self.tree), 6)

    def test_empty_prefix(self):
        self.assertEqual(
            len(self.tree.autocomplete("", 3)),
            3
        )

    def test_zero_k(self):
        self.assertEqual(
            self.tree.autocomplete("ساخ", 0),
            []
        )


if __name__ == "__main__":
    unittest.main()
