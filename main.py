
from pathlib import Path

from src.trie import Trie
from src.corpus import load_corpus
from src.normalizer import normalize_text
from src.spellchecker import spell_suggest
from src.bigram import BigramModel
from src.storage import load_user_data, save_user_data


DATA_FILE = Path("data/words.txt")
USER_DATA_FILE = Path("data/user_words.json")


def main():

    # Create Trie
    trie = Trie()

    print("Loading Persian dictionary...")

    try:
        stats = load_corpus(DATA_FILE, trie)

    except FileNotFoundError as error:
        print(error)
        return

    # Load previous learning data
    user_data = load_user_data(USER_DATA_FILE)

    # Restore learned word frequencies
    for word, count in user_data["word_frequencies"].items():
        trie.insert(word, count)

    # Create Bigram model
    bigram_model = BigramModel(
        user_data["bigrams"]
    )

    previous_word = None

    print("\nDictionary loaded successfully!")
    print("-" * 45)

    print(f"Loaded entries: {stats['loaded']}")
    print(f"Skipped entries: {stats['skipped']}")
    print(f"Unique words: {len(trie)}")

    print("-" * 45)

    while True:

        query = input(
            "\nEnter a Persian word or prefix (exit to quit): "
        )

        if query.strip().lower() == "exit":
            print("Program finished.")
            break

        query = normalize_text(query)

        if not query:
            print("Please enter a word or prefix.")
            continue

        try:
            k = int(input("Number of suggestions (K): "))

        except ValueError:
            print("Please enter a valid number.")
            continue

        if k <= 0:
            print("K must be greater than zero.")
            continue

        suggestions = []

        # 1. Contextual Bigram suggestions
        if previous_word:

            contextual = bigram_model.suggest(
                previous_word,
                query,
                k
            )

            for word in contextual:

                if word not in suggestions:
                    suggestions.append(word)

        # 2. Autocomplete suggestions
        autocomplete_results = trie.autocomplete(
            query,
            k
        )

        for word in autocomplete_results:

            if word not in suggestions:
                suggestions.append(word)

        # 3. Spelling suggestions
        if not suggestions:

            print("\nNo autocomplete results.")
            print("Checking spelling...")

            suggestions = spell_suggest(
                query,
                trie,
                max_distance=2,
                limit=k
            )

        if not suggestions:
            print("No suggestions found.")
            continue

        print("\nAvailable suggestions:")

        for index, word in enumerate(
            suggestions, start=1
        ):

            frequency = trie.get_frequency(word)

            print(
                f"{index}. {word} "
                f"| Frequency: {frequency}"
            )

        # Learn from user selection
        choice = input(
            "\nSelect a word number (0 to skip): "
        )

        try:
            choice = int(choice)

        except ValueError:
            print("Invalid selection.")
            continue

        if choice == 0:
            continue

        if choice < 1 or choice > len(suggestions):
            print("Invalid selection.")
            continue

        selected_word = suggestions[choice - 1]

        # Increase selected word frequency
        trie.insert(selected_word, 1)

        user_data["word_frequencies"][selected_word] = (
            user_data["word_frequencies"].get(
                selected_word, 0
            ) + 1
        )

        # Learn the relationship between consecutive selections
        if previous_word:

            bigram_model.add_transition(
                previous_word,
                selected_word
            )

        previous_word = selected_word

        # Save updated data
        user_data["bigrams"] = bigram_model.bigrams

        save_user_data(
            USER_DATA_FILE,
            user_data
        )

        print(f"\nLearned: {selected_word}")
        print("User data saved successfully!")


if __name__ == "__main__":
    main()
