from pathlib import Path

from src.normalizer import normalize_text


def load_corpus(file_path, trie):
    """
    Load Persian words and their frequencies into Trie.

    File format:
        word<TAB>frequency

    Returns loading statistics.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Corpus file not found: {file_path}"
        )

    stats = {
        "lines": 0,
        "loaded": 0,
        "skipped": 0,
    }

    with file_path.open("r", encoding="utf-8-sig") as file:

        for line_number, line in enumerate(file, start=1):

            stats["lines"] += 1
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("\t")

            if len(parts) != 2:
                stats["skipped"] += 1
                continue

            word, frequency = parts

            word = normalize_text(word)

            try:
                frequency = int(frequency)
            except ValueError:
                stats["skipped"] += 1
                continue

            if not word or frequency <= 0:
                stats["skipped"] += 1
                continue

            trie.insert(word, frequency)
            stats["loaded"] += 1

    return stats
