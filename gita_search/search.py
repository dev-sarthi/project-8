from collections import Counter
from dataclasses import dataclass
from math import hypot, log1p
import re
import unicodedata

MAX_QUERY = 300
LIMITS = range(1, 11)
STOP_WORDS = set("""
a an and are as at be by can could did do does for from had has have how i if in into is it its
me might my of on or our say says shall she should so than that the thee their them then there
these they this those thou thy to us was we were what when where which who why will with would you your
""".split())


@dataclass(frozen=True)
class Passage:
    section: int
    label: str
    text: str


@dataclass(frozen=True)
class Match:
    passage: Passage
    score: float


def tokens(text):
    folded = unicodedata.normalize("NFKD", text.casefold())
    plain = "".join(char for char in folded if not unicodedata.combining(char))
    return [word for word in re.findall(r"[^\W_]+", plain) if word not in STOP_WORDS]


def passages(section):
    words = list(re.finditer(r"\S+", section.text))
    start = 0
    while start < len(words):
        end = min(start + 85, len(words))
        text = section.text[words[start].start():words[end - 1].end()]
        yield Passage(section.number, section.label, text)
        if end == len(words):
            break
        start = end - 20


class PassageIndex:
    def __init__(self, document):
        self.document = document
        self.passages = [passage for section in document.sections for passage in passages(section)]
        counts = [Counter(tokens(passage.text)) for passage in self.passages]
        frequencies = Counter(word for count in counts for word in count)
        self.weights = {
            word: 1 + log1p(len(counts)) - log1p(frequency)
            for word, frequency in frequencies.items()
        }
        self.vectors = [self.vector(count) for count in counts]
        self.sections = {section.number for section in document.sections}

    def vector(self, counts):
        weighted = {word: count * self.weights[word]
                    for word, count in counts.items() if word in self.weights}
        length = hypot(*weighted.values())
        return {word: weight / length for word, weight in weighted.items()} if length else {}

    def search(self, question, *, limit=3, section=None):
        if not 1 <= len(question.strip()) <= MAX_QUERY:
            raise ValueError(f"Enter a query between 1 and {MAX_QUERY} characters.")
        if limit not in LIMITS:
            raise ValueError("Choose between 1 and 10 passages.")
        if section is not None and section not in self.sections:
            raise ValueError("Choose a chapter or page from this document.")
        query = self.vector(Counter(tokens(question)))
        if not query:
            return []
        matches = []
        for passage, vector in zip(self.passages, self.vectors, strict=True):
            if section is None or section == passage.section:
                score = sum(weight * vector.get(word, 0.0) for word, weight in query.items())
                if score > 0:
                    matches.append(Match(passage, score))
        return sorted(matches, key=lambda match: match.score, reverse=True)[:limit]
