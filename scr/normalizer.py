import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Normalize Persian and Arabic characters.

    Features:
    - Convert Arabic Yeh to Persian Yeh.
    - Convert Arabic Kaf to Persian Kaf.
    - Remove Arabic diacritics.
    - Remove Tatweel.
    - Normalize whitespace.
    - Preserve Persian ZWNJ (half-space).
    """

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    # Unicode normalization
    text = unicodedata.normalize("NFC", text)

    # Arabic to Persian character conversion
    replacements = {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Remove Arabic diacritics
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)

    # Remove Tatweel
    text = text.replace("\u0640", "")

    # Normalize spaces around half-space
    text = re.sub(r"\s*\u200c\s*", "\u200c", text)

    # Replace multiple ordinary spaces with one
    text = re.sub(r"\s+", " ", text)

    return text.strip()
