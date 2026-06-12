from math import sqrt


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    clean = " ".join(text.split())
    if not clean:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(clean):
        chunks.append(clean[start : start + chunk_size])
        start += max(1, chunk_size - overlap)
    return chunks


def deterministic_embedding(text: str, dimensions: int = 32) -> list[float]:
    values = [0.0] * dimensions
    for index, char in enumerate(text):
        values[index % dimensions] += (ord(char) % 101) / 100.0
    length = sqrt(sum(value * value for value in values)) or 1.0
    return [value / length for value in values]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / ((sqrt(sum(x * x for x in a)) or 1.0) * (sqrt(sum(y * y for y in b)) or 1.0))
