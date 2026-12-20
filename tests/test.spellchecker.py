
import unittest

from src.spellchecker import levenshtein_distance, spell_suggest
from src.trie import Trie


class TestSpellChecker(unittest.TestCase):

    def setUp(self):
        self.trie = Trie()

        self.trie.insert("کتاب", 100)
        self.trie.insert("کتابخانه", 80)
        self.trie.insert("سلام", 90)

    def test_same_word(self):
        self.assertEqual(
            levenshtein_distance("کتاب", "کتاب"),
            0
        )

    def test_one_edit(self):
        self.assertEqual(
            levenshtein_distance("کتاب", "کتابا"),
            1
        )

    def test_two_edits(self):
        self.assertEqual(
            levenshtein_distance("کتاب", "کتبا"),
            1
        )

    def test_spelling_suggestion(self):
        result = spell_suggest(
            "کتبا",
            self.trie,
            max_distance=2,
            limit=3
        )

        self.assertIn("کتاب", result)


if __name__ == "__main__":
    unittest.main()
