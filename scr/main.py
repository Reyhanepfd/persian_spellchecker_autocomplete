
from pathlib import Path

from src.trie import Trie
from src.normalizer import normalize_text


DATA_FILE = Path("data/words.txt")


def load_dictionary(trie):
    """Load words and frequencies from the corpus."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dictionary file not found: {DATA_FILE}"
        )

    with DATA_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            parts = line.split("\t")

            if len(parts) != 2:
                continue

            word, frequency = parts

            try:
                trie.insert(word, int(frequency))
            except ValueError:
                print(f"Invalid dictionary entry: {line}")


def main():
    trie = Trie()

    load_dictionary(trie)

    print("=" * 45)
    print("Persian Spellchecker & Autocomplete")
    print("=" * 45)

    print(f"Dictionary words: {len(trie)}")

    while True:
        prefix = input(
            "\nEnter a Persian word or prefix (exit to quit): "
        )

        if prefix.strip().lower() == "exit":
            print("Goodbye!")
            break

        prefix = normalize_text(prefix)

        suggestions = trie.autocomplete(prefix, k=5)

        if suggestions:
            print("\nSuggestions:")

            for index, word in enumerate(suggestions, start=1):
                frequency = trie.get_frequency(word)

                print(
                    f"{index}. {word} "
                    f"(frequency: {frequency})"
                )
        else:
            print("No suggestions found.")


if __name__ == "__main__":
    main()
