"""
Skill extraction from job descriptions (Module 3) using KEYWORD + PHRASE matching against the skill dictionary.
Single words ("java") and multi-word phrases ("spring boot", "machine learning") are matched on word boundaries,
and phrases tolerate extra spaces. New skills added to the dictionary are picked up automatically.
FUTURE: add a trained NER / transformer model on top (see app/ml/skill_extraction.py for the hybrid ML approach).
"""
import re
from app.pipeline.text_utils import norm


class DictionaryExtractor:
    def __init__(self, dictionary: dict[str, dict]):
        self.patterns: dict[str, re.Pattern] = {}
        for skill, info in dictionary.items():
            words = sorted({norm(a) for a in info["aliases"] + [skill]}, key=len, reverse=True)
            alt = "|".join(r"\s+".join(re.escape(w) for w in a.split(" ")) for a in words)
            self.patterns[skill] = re.compile(r"(?<![a-z0-9+#])(?:" + alt + r")(?![a-z0-9+#])")

    def extract(self, text: str) -> dict[str, int]:
        """Returns {skill: number of mentions} for a (cleaned, normalized) text."""
        t = norm(text)
        out = {}
        for skill, rx in self.patterns.items():
            n = len(rx.findall(t))
            if n:
                out[skill] = n
        return out

    def find_spans(self, text: str) -> list[dict]:
        low = text.lower().replace("-", " ").replace("_", " ")   # same length as the original, so spans line up
        spans = []
        for skill, rx in self.patterns.items():
            for m in rx.finditer(low):
                spans.append(dict(skill=skill, start=m.start(), end=m.end()))
        spans.sort(key=lambda s: (s["start"], -(s["end"] - s["start"])))
        out, pos = [], 0
        for s in spans:
            if s["start"] >= pos:
                out.append(s); pos = s["end"]
        return out
