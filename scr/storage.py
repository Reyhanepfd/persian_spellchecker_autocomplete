import json
from pathlib import Path

from src.normalizer import normalize_text


def load_user_data(file_path):
    """
    Load user learning data from a JSON file.
    """

    file_path = Path(file_path)

    default_data = {
        "word_frequencies": {},
        "bigrams": {}
    }

    if not file_path.exists():
        return default_data

    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

    except (json.JSONDecodeError, OSError):
        return default_data

    if not isinstance(data, dict):
        return default_data

    frequencies = data.get("word_frequencies", {})
    bigrams = data.get("bigrams", {})

    if not isinstance(frequencies, dict):
        frequencies = {}

    if not isinstance(bigrams, dict):
        bigrams = {}

    clean_frequencies = {}

    for word, count in frequencies.items():

        word = normalize_text(word)

        if isinstance(count, int) and not isinstance(count, bool) and count > 0 and word:
            clean_frequencies[word] = count

    clean_bigrams = {}

    for previous_word, next_words in bigrams.items():

        previous_word = normalize_text(previous_word)

        if not previous_word or not isinstance(next_words, dict):
            continue

        clean_bigrams[previous_word] = {}

        for next_word, count in next_words.items():

            next_word = normalize_text(next_word)

            if (
                next_word
                and isinstance(count, int)
                and not isinstance(count, bool)
                and count > 0
            ):
                clean_bigrams[previous_word][next_word] = count

    return {
        "word_frequencies": clean_frequencies,
        "bigrams": clean_bigrams
    }


def save_user_data(file_path, data):
    """
    Save user learning data to a JSON file.
    """

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with file_path.open("w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )
