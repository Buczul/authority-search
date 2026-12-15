"""Przetwarzanie tekstu: tokenizacja i stop-słowa."""
import re

# Krótka lista polskich stop-słów (wystarczająca dla małego korpusu).
STOPWORDS = {
    "a", "aby", "ale", "albo", "bo", "by", "być", "czy", "dla", "do", "i", "ich",
    "jak", "jest", "jeśli", "już", "lub", "ma", "na", "nad", "nie", "niż", "np",
    "o", "od", "oraz", "po", "pod", "przez", "przy", "się", "są", "ta", "tak",
    "te", "tego", "też", "to", "tu", "tym", "w", "we", "z", "za", "ze", "że",
    "co", "czym", "jako", "który", "która", "które", "tylko", "każdy", "każda",
}

_TOKEN_RE = re.compile(r"[a-ząćęłńóśźż0-9]+", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    """Małe litery -> słowa -> bez stop-słów.

    Uwaga (etap 1): brak stemmingu, więc 'python' i 'pythona' to różne tokeny.
    """
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]
