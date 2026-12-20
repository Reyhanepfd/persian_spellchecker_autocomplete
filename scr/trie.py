
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from src.normalizer import normalize_text


@dataclass
class TrieNode:
    children: Dict[str, "TrieNode"] = field(default_factory=dict)
    is_end: bool = False
    frequency: int = 0


class Trie:

    def __init__(self):
        self.root = TrieNode()
        self.word_count = 0

    def insert(self, word: str, count: int = 1) -> None:
        """Insert a word into the Trie."""

        word = normalize_text(word)

        if not word:
            return

        if count <= 0:
            raise ValueError("Count must be positive.")

        node = self.root

        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()

            node = node.children[char]

        if not node.is_end:
            self.word_count += 1

        node.is_end = True
        node.frequency += count

    def _find_node(self, text: str) -> Optional[TrieNode]:
        """Find the node representing a prefix."""

        node = self.root

        for char in text:
            if char not in node.children:
                return None

            node = node.children[char]

        return node

    def search(self, word: str) -> bool:
        """Check whether a complete word exists."""

        word = normalize_text(word)

        if not word:
            return False

        node = self._find_node(word)

        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """Check whether a prefix exists."""

        prefix = normalize_text(prefix)

        if not prefix:
            return True

        return self._find_node(prefix) is not None

    def autocomplete(self, prefix: str, k: int = 5) -> List[str]:
        """
        Return the top-k words matching a prefix.

        Words are sorted by:
        1. Frequency (descending)
        2. Alphabetical order (ascending)
        """

        if k < 0:
            raise ValueError("k cannot be negative.")

        if k == 0:
            return []

        prefix = normalize_text(prefix)

        node = self._find_node(prefix)

        if node is None:
            return []

        results = []

        def collect(current_node, current_word):
            if current_node.is_end:
                results.append(
                    (current_word, current_node.frequency)
                )

            for char, child in current_node.children.items():
                collect(child, current_word + char)

        collect(node, prefix)

        results.sort(key=lambda item: (-item[1], item[0]))

        return [word for word, frequency in results[:k]]

    def get_frequency(self, word: str) -> int:
        """Return the frequency of a word."""

        word = normalize_text(word)

        node = self._find_node(word)

        if node is None or not node.is_end:
            return 0

        return node.frequency

    def __len__(self):
        return self.word_count
