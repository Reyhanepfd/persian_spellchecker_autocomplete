
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from src.normalizer import normalize_text


@dataclass
class RadixNode:
    """A node in the compressed Radix Tree."""

    children: Dict[str, "RadixNode"] = field(default_factory=dict)
    is_end: bool = False
    frequency: int = 0


class RadixTree:
    """
    Compressed Trie (Radix Tree) for Persian autocomplete.

    Each edge can contain multiple characters.
    """

    def __init__(self):
        self.root = RadixNode()
        self.word_count = 0

    @staticmethod
    def _common_prefix_length(a: str, b: str) -> int:
        """Return the length of the common prefix."""

        length = 0

        for char_a, char_b in zip(a, b):

            if char_a != char_b:
                break

            length += 1

        return length

    def insert(self, word: str, count: int = 1) -> None:
        """Insert a word and its frequency."""

        word = normalize_text(word)

        if not word:
            return

        if count <= 0:
            raise ValueError("Count must be positive.")

        node = self.root
        remaining = word

        while remaining:

            matching_edge = None

            for edge in node.children:

                if edge[0] == remaining[0]:
                    matching_edge = edge
                    break

            # No matching edge: create a new edge.
            if matching_edge is None:

                node.children[remaining] = RadixNode(
                    is_end=True,
                    frequency=count
                )

                self.word_count += 1
                return

            child = node.children[matching_edge]

            common_length = self._common_prefix_length(
                matching_edge,
                remaining
            )

            # The entire existing edge matches.
            if common_length == len(matching_edge):

                node = child
                remaining = remaining[common_length:]

                if not remaining:

                    if not node.is_end:
                        self.word_count += 1

                    node.is_end = True
                    node.frequency += count
                    return

                continue

            # Split the existing edge.
            common = matching_edge[:common_length]

            old_suffix = matching_edge[common_length:]

            new_suffix = remaining[common_length:]

            intermediate = RadixNode()

            del node.children[matching_edge]

            node.children[common] = intermediate

            intermediate.children[old_suffix] = child

            # New word ends at the intermediate node.
            if not new_suffix:

                intermediate.is_end = True
                intermediate.frequency = count

            else:

                intermediate.children[new_suffix] = RadixNode(
                    is_end=True,
                    frequency=count
                )

            self.word_count += 1
            return

    def _locate_prefix(
        self,
        prefix: str
    ) -> Optional[Tuple[RadixNode, str]]:
        """
        Locate a prefix.

        The prefix is allowed to end in the middle of an edge.
        Returns the corresponding subtree and its full path.
        """

        node = self.root
        remaining = prefix
        current_word = ""

        if not remaining:
            return node, current_word

        while remaining:

            matching_edge = None

            for edge in node.children:

                if edge[0] == remaining[0]:
                    matching_edge = edge
                    break

            if matching_edge is None:
                return None

            common_length = self._common_prefix_length(
                matching_edge,
                remaining
            )

            if common_length == len(remaining):

                current_word += matching_edge

                return (
                    node.children[matching_edge],
                    current_word
                )

            if common_length != len(matching_edge):
                return None

            current_word += matching_edge
            remaining = remaining[common_length:]
            node = node.children[matching_edge]

        return node, current_word

    def search(self, word: str) -> bool:
        """Check whether a complete word exists."""

        word = normalize_text(word)

        if not word:
            return False

        result = self._locate_prefix(word)

        if result is None:
            return False

        node, full_word = result

        return full_word == word and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """Check whether any word starts with the prefix."""

        prefix = normalize_text(prefix)

        if not prefix:
            return True

        return self._locate_prefix(prefix) is not None

    def get_frequency(self, word: str) -> int:
        """Return the frequency of a complete word."""

        word = normalize_text(word)

        if not word:
            return 0

        result = self._locate_prefix(word)

        if result is None:
            return 0

        node, full_word = result

        if full_word != word or not node.is_end:
            return 0

        return node.frequency

    def autocomplete(
        self,
        prefix: str,
        k: int = 5
    ) -> List[str]:
        """
        Return top-k suggestions.

        Ranking:
        1. Higher frequency.
        2. Alphabetical order.
        """

        if k < 0:
            raise ValueError("k cannot be negative.")

        if k == 0:
            return []

        prefix = normalize_text(prefix)

        result = self._locate_prefix(prefix)

        if result is None:
            return []

        start_node, full_word = result

        candidates = []

        def traverse(node, current_word):

            if node.is_end:
                candidates.append(
                    (current_word, node.frequency)
                )

            for edge, child in node.children.items():

                traverse(
                    child,
                    current_word + edge
                )

        traverse(start_node, full_word)

        candidates.sort(
            key=lambda item: (
                -item[1],
                item[0]
            )
        )

        return [
            word
            for word, frequency in candidates[:k]
        ]

    def __len__(self) -> int:
        """Return the number of unique words."""

        return self.word_count

    def count_nodes(self) -> int:
        """Count all nodes in the tree."""

        def count(node):

            total = 1

            for child in node.children.values():
                total += count(child)

            return total

        return count(self.root)

    def count_edges(self) -> int:
        """Count all compressed edges."""

        def count(node):

            total = len(node.children)

            for child in node.children.values():
                total += count(child) - 1

            return total

        return count(self.root) - 1
