import re
import string


def normalize_text(text: str) -> str:
    """Lowercase text, remove punctuation, and normalize whitespace."""
    if not text:
        return ""
    # Lowercase
    t = text.lower()
    # Remove punctuation
    t = t.translate(str.maketrans("", "", string.punctuation))
    # Normalize whitespace
    t = re.sub(r"\s+", " ", t).strip()
    return t


def simple_singular(word: str) -> str:
    """Return basic singular form of a English word for safe keyword matching."""
    w = word.lower().strip()
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("es") and len(w) > 3 and not w.endswith("sses"):
        return w[:-2]
    if w.endswith("s") and len(w) > 3 and not w.endswith("ss"):
        return w[:-1]
    return w
