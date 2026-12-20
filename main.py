
from pathlib import Path

from src.trie import Trie
from src.radix_tree import RadixTree
from src.corpus import load_corpus
from src.normalizer import normalize_text
from src.spellchecker import spell_suggest, levenshtein_distance
from src.bigram import BigramModel
from src.storage import load_user_data, save_user_data


DATA_FILE = Path("data/words.txt")
USER_DATA_FILE = Path("data/user_words.json")


def load_dictionary():

    trie = Trie()
    radix = RadixTree()

    stats = load_corpus(DATA_FILE, trie)
    load_corpus(DATA_FILE, radix)

    user_data = load_user_data(USER_DATA_FILE)

    for word, frequency in user_data["word_frequencies"].items():
        trie.insert(word, frequency)
        radix.insert(word, frequency)

    return trie, radix, user_data, stats


def get_suggestions(
    query,
    trie,
    radix,
    bigram,
    previous_word,
    k
):

    suggestions = []

    # Contextual suggestions
    if previous_word:

        contextual = bigram.suggest(
            previous_word,
            query,
            k
        )

        suggestions.extend(contextual)

    # Radix Tree autocomplete
    autocomplete = radix.autocomplete(query, k)

    for word in autocomplete:

        if word not in suggestions:
            suggestions.append(word)

    # Spelling correction
    if not suggestions:

        corrections = spell_suggest(
            query,
            trie,
            max_distance=2,
            limit=k
        )

        suggestions.extend(corrections)

    return suggestions[:k]


def main():

    print("=" * 50)
    print("       PERSIAN SPELL CHECKER & AUTOCOMPLETE")
    print("=" * 50)

    try:
        trie, radix, user_data, stats = load_dictionary()

    except FileNotFoundError as error:
        print(f"Error: {error}")
        return

    bigram = BigramModel(user_data["bigrams"])

    previous_word = user_data.get("last_word")

    print("\nDictionary loaded successfully!")
    print(f"Loaded entries: {stats['loaded']}")
    print(f"Unique words: {len(trie)}")

    print("\nChoose data structure:")
    print("1. Trie")
    print("2. Radix Tree")

    mode = input("Your choice (1 or 2): ").strip()

    if mode not in ("1", "2"):
        print("Invalid choice. Using Radix Tree.")
        mode = "2"

    selected_tree = trie if mode == "1" else radix

    while True:

        query = input(
            "\nEnter a Persian word or prefix (exit to quit): "
        )

        if query.strip().lower() == "exit":
            print("\nGoodbye!")
            break

        query = normalize_text(query)

        if not query:
            print("Please enter a valid word.")
            continue

        try:
            k = int(input("Number of suggestions (K): "))

            if k <= 0:
                print("K must be greater than zero.")
                continue

        except ValueError:
            print("Please enter a valid number.")
            continue

        suggestions = []

        # Bigram suggestions
        if previous_word:

            suggestions.extend(
                bigram.suggest(previous_word, query, k)
            )

        # Selected tree autocomplete
        autocomplete = selected_tree.autocomplete(query, k)

        for word in autocomplete:

            if word not in suggestions:
                suggestions.append(word)

        # Spelling correction
        if not suggestions:

            suggestions = spell_suggest(
                query,
                trie,
                max_distance=2,
                limit=k
            )

        suggestions = suggestions[:k]

        if not suggestions:
            print("No suggestions found.")
            continue

        print("\nSuggestions:")

        for index, word in enumerate(suggestions, 1):

            frequency = trie.get_frequency(word)

            distance = levenshtein_distance(query, word)

            print(
                f"{index}. {word} "
                f"| Frequency: {frequency} "
                f"| Distance: {distance}"
            )

        try:
            choice = int(
                input("\nSelect a suggestion (0 to skip): ")
            )

        except ValueError:
            print("Invalid selection.")
            continue

        if choice == 0:
            continue

        if choice < 1 or choice > len(suggestions):
            print("Invalid selection.")
            continue

        selected_word = suggestions[choice - 1]

        # Update frequencies in both trees
        trie.insert(selected_word, 1)
        radix.insert(selected_word, 1)

        user_data["word_frequencies"][selected_word] = (
            user_data["word_frequencies"].get(
                selected_word, 0
            ) + 1
        )

        # Learn word transitions
        if previous_word:

            bigram.add_transition(
                previous_word,
                selected_word
            )

        previous_word = selected_word

        user_data["bigrams"] = bigram.bigrams
        user_data["last_word"] = selected_word

        save_user_data(
            USER_DATA_FILE,
            user_data
        )

        print(f"\nSelected: {selected_word}")
        print("Learning data saved successfully!")


if __name__ == "__main__":
    main()

