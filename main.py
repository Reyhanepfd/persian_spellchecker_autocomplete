
from pathlib import Path

from src.trie import Trie
from src.corpus import load_corpus
from src.normalizer import normalize_text
from src.spellchecker import spell_suggest


DATA_FILE = Path("data/words.txt")


def main():

    trie = Trie()

    print("Loading Persian dictionary...")

    try:
        stats = load_corpus(DATA_FILE, trie)

    except FileNotFoundError as error:
        print(error)
        return

    print("\nDictionary loaded successfully!")
    print("-" * 45)

    print(f"Total lines: {stats['lines']}")
    print(f"Loaded entries: {stats['loaded']}")
    print(f"Skipped entries: {stats['skipped']}")
    print(f"Unique words: {len(trie)}")

    print("-" * 45)

    while True:

        word = input(
            "\nEnter a Persian word or prefix (exit to quit): "
        )

        if word.strip().lower() == "exit":
            print("Program finished.")
            break

        word = normalize_text(word)

        try:
            k = int(input("Number of suggestions (K): "))
        except ValueError:
            print("Please enter a valid number.")
            continue

        if k <= 0:
            print("K must be greater than zero.")
            continue

        # First: autocomplete
        suggestions = trie.autocomplete(word, k)

        if suggestions:

            print("\nAutocomplete suggestions:")

            for index, candidate in enumerate(
                suggestions, start=1
            ):

                frequency = trie.get_frequency(candidate)

                print(
                    f"{index}. {candidate} "
                    f"| Frequency: {frequency}"
                )

        else:

            # Second: spelling correction
            print("\nNo autocomplete results.")
            print("Checking spelling...")

            corrections = spell_suggest(
                word,
                trie,
                max_distance=2,
                limit=k
            )

            if corrections:

                print("\nSpelling suggestions:")

                for index, candidate in enumerate(
                    corrections, start=1
                ):

                    distance = (
                        levenshtein_distance_for_display(
                            word, candidate
                        )
                    )

                    frequency = trie.get_frequency(candidate)

                    print(
                        f"{index}. {candidate} "
                        f"| Distance: {distance} "
                        f"| Frequency: {frequency}"
                    )

            else:
                print("No spelling suggestions found.")


def levenshtein_distance_for_display(word1, word2):
    from src.spellchecker import levenshtein_distance

    return levenshtein_distance(word1, word2)


if __name__ == "__main__":
    main()
