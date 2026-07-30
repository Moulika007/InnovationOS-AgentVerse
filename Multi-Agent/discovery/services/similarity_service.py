"""Mathematical similarity functions for Discovery Agent."""

import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors and normalize to 0..1."""

    denominator = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        return 0.0
    raw = float(np.dot(a, b) / denominator)
    return round(max(0.0, min((raw + 1.0) / 2.0, 1.0)), 4)

