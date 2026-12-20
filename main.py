
from pathlib import Path

from src.trie import Trie
from src.corpus import load_corpus
from src.normalizer import normalize_text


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

        prefix = input(
            "\nEnter a Persian prefix (exit to quit): "
        )

        if prefix.strip().lower() == "exit":
            print("Program finished.")
            break

        prefix = normalize_text(prefix)

        try:
            k = int(input("Number of suggestions (K): "))
        except ValueError:
            print("Please enter a valid number.")
            continue

        if k <= 0:
            print("K must be greater than zero.")
            continue

        suggestions = trie.autocomplete(prefix, k)

        if not suggestions:
            print("No suggestions found.")
            continue

        print("\nTop suggestions:")

        for index, word in enumerate(suggestions, start=1):

            frequency = trie.get_frequency(word)

            print(
                f"{index}. {word} "
                f"| Frequency: {frequency}"
            )


if __name__ == "__main__":
    main()
