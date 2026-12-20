
from typing import List, Tuple

from src.normalizer import normalize_text


def levenshtein_distance(word1: str, word2: str) -> int:
    """
    Calculate Levenshtein edit distance using
    dynamic programming and memory optimization.
    """

    word1 = normalize_text(word1)
    word2 = normalize_text(word2)

    if len(word1) < len(word2):
        word1, word2 = word2, word1

    previous_row = list(range(len(word2) + 1))

    for i, char1 in enumerate(word1, start=1):

        current_row = [i]

        for j, char2 in enumerate(word2, start=1):

            insertion = current_row[j - 1] + 1

            deletion = previous_row[j] + 1

            substitution = (
                previous_row[j - 1]
                + (char1 != char2)
            )

            current_row.append(
                min(insertion, deletion, substitution)
            )

        previous_row = current_row

    return previous_row[-1]


def get_all_words(trie):
    """
    Extract all complete words and their frequencies
    from the Trie.
    """

    results = []

    def traverse(node, current_word):

        if node.is_end:
            results.append(
                (current_word, node.frequency)
            )

        for char, child in node.children.items():

            traverse(
                child,
                current_word + char
            )

    traverse(trie.root, "")

    return results


def spell_suggest(
    word: str,
    trie,
    max_distance: int = 2,
    limit: int = 5
) -> List[str]:
    """
    Find spelling suggestions using Levenshtein distance.

    Ranking:
    1. Smaller edit distance.
    2. Higher word frequency.
    3. Alphabetical order.
    """

    word = normalize_text(word)

    if not word:
        return []

    if max_distance < 0:
        raise ValueError("max_distance cannot be negative.")

    if limit < 0:
        raise ValueError("limit cannot be negative.")

    if limit == 0:
        return []

    candidates: List[Tuple[str, int, int]] = []

    all_words = get_all_words(trie)

    for candidate, frequency in all_words:

        # Length difference gives a lower bound
        # on the Levenshtein distance.
        if abs(len(word) - len(candidate)) > max_distance:
            continue

        distance = levenshtein_distance(
            word,
            candidate
        )

        if 0 < distance <= max_distance:

            candidates.append(
                (candidate, distance, frequency)
            )

    candidates.sort(
        key=lambda item: (
            item[1],
            -item[2],
            item[0]
        )
    )

    return [
        candidate
        for candidate, distance, frequency
        in candidates[:limit]
    ]
