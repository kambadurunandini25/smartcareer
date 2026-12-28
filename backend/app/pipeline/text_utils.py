"""Small text helpers shared by the cleaning and extraction modules."""
import html
import re


def norm(text: str) -> str:
    """Lower-case, treat '-' and '_' as spaces, collapse spaces.  'machine-learning' -> 'machine learning'."""
    return re.sub(r"\s+", " ", re.sub(r"[-_]+", " ", str(text).lower())).strip()


def clean_description(text: str) -> str:
    """Module 2: remove HTML, entities, URLs, emojis and symbols; return consistent lower-case text."""
    t = html.unescape(str(text))
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"https?://\S+|\S+@\S+", " ", t)
    t = re.sub(r"[^\w\s\.\+#/&,\-]", " ", t)      # emojis, *, bullets ... (keeps c++, ci/cd, node.js)
    t = re.sub(r"\s+", " ", t).strip().lower()
    return norm(t)


def had_html(text: str) -> bool:
    return bool(re.search(r"<[^>]+>|&\w+;", str(text)))


def had_symbols(text: str) -> bool:
    return bool(re.search(r"[^\w\s\.\+#/&,\-<>;:'()]", re.sub(r"<[^>]+>|&\w+;", "", str(text))))
