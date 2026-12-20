
import unittest

from src.trie import Trie


class TestTrie(unittest.TestCase):

    def setUp(self):
        self.trie = Trie()

        self.trie.insert("کتاب", 100)
        self.trie.insert("کتابخانه", 80)
        self.trie.insert("کتابدار", 50)

    def test_search(self):
        self.assertTrue(self.trie.search("کتاب"))
        self.assertFalse(self.trie.search("کتابخ"))

    def test_prefix(self):
        self.assertTrue(self.trie.starts_with("کتاب"))
        self.assertFalse(self.trie.starts_with("موز"))

    def test_frequency(self):
        self.assertEqual(
            self.trie.get_frequency("کتاب"),
            100
        )

    def test_insert_duplicate(self):
        self.trie.insert("کتاب", 20)

        self.assertEqual(
            self.trie.get_frequency("کتاب"),
            120
        )

    def test_autocomplete(self):
        result = self.trie.autocomplete("کتاب", 2)

        self.assertEqual(
            result,
            ["کتاب", "کتابخانه"]
        )

    def test_empty_prefix(self):
        self.assertEqual(
            len(self.trie.autocomplete("", 2)),
            2
        )


if __name__ == "__main__":
    unittest.main()
