from typing import Dict, List, Tuple

from src.normalizer import normalize_text


class BigramModel:
    """
    A simple Bigram model for predicting
    the next word based on the previous word.
    """

    def init(self, bigrams=None):

        self.bigrams: Dict[str, Dict[str, int]] = (
            bigrams if isinstance(bigrams, dict) else {}
        )

    def add_transition(
        self,
        previous_word: str,
        next_word: str
    ) -> None:
        """
        Record a transition between two words.
        """

        previous_word = normalize_text(previous_word)
        next_word = normalize_text(next_word)

        if not previous_word or not next_word:
            return

        if previous_word not in self.bigrams:
            self.bigrams[previous_word] = {}

        current_count = self.bigrams[
            previous_word
        ].get(next_word, 0)

        self.bigrams[
            previous_word
        ][next_word] = current_count + 1

    def suggest(
        self,
        previous_word: str,
        prefix: str = "",
        limit: int = 5
    ) -> List[str]:
        """
        Suggest next words based on previous word.

        Optional prefix filters the suggestions.
        """

        if limit < 0:
            raise ValueError("limit cannot be negative.")

        if limit == 0:
            return []

        previous_word = normalize_text(previous_word)
        prefix = normalize_text(prefix)

        candidates = self.bigrams.get(
            previous_word, {}
        )

        results: List[Tuple[str, int]] = []

        for word, frequency in candidates.items():

            if not isinstance(frequency, int):
                continue

            if frequency <= 0:
                continue

            if word.startswith(prefix):
                results.append((word, frequency))

        results.sort(
            key=lambda item: (
                -item[1],
                item[0]
            )
        )

        return [
            word
            for word, frequency in results[:limit]
        ]
